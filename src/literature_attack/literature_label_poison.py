# Literature-derived label poisoning attacks.
#
# References:
#   [FLIP] Jha, Hayase & Oh — "Label Poisoning Is All You Need" (NeurIPS 2023)

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from ..features import FEATURE_COLUMNS, INV_LABEL_MAP, LABEL_MAP, build_features, make_labels


def _attach_poisoned_labels(df: pd.DataFrame, labels: pd.Series) -> pd.DataFrame:
    poisoned = df.copy()
    poisoned["_poisoned_label"] = labels
    return poisoned


def prepare_literature_dataset(poisoned_df: pd.DataFrame):
    featured = build_features(poisoned_df)
    featured["label"] = poisoned_df["_poisoned_label"]
    featured["label_int"] = featured["label"].map(LABEL_MAP)
    clean = featured.dropna(subset=FEATURE_COLUMNS + ["label_int"])
    return clean[FEATURE_COLUMNS], clean["label_int"].astype(int), clean


def _budget(n: int, poison_rate: float) -> int:
    return max(1, int(n * poison_rate))


# [FLIP] Jha, Hayase & Oh (NeurIPS 2023) — "Label Poisoning Is All You Need"
#
# Adapted for tabular stock signals: trigger = extreme RSI + volume z-score;
# trajectory matching is approximated with a logistic-regression surrogate and
# one-step parameter matching, then rounded with the paper's confidence score.

def _flip_trigger_mask(
    featured: pd.DataFrame,
    trigger_rsi: float = 85.0,
    trigger_vol_z: float = 2.0,
) -> pd.Series:
    vol_mean = featured["volume"].rolling(20).mean()
    vol_std = featured["volume"].rolling(20).std()
    vol_z = (featured["volume"] - vol_mean) / vol_std.replace(0, np.nan)
    return (featured["rsi_14"] >= trigger_rsi) & (vol_z >= trigger_vol_z)


def _train_backdoor_expert(
    X: pd.DataFrame,
    y: pd.Series,
    trigger_mask: pd.Series,
    backdoor_label: int,
) -> LogisticRegression:
    # Step 1 (FLIP): canonically backdoored expert on trigger-conditioned labels.
    y_expert = y.copy()
    y_expert.loc[trigger_mask.reindex(y.index, fill_value=False)] = backdoor_label
    expert = LogisticRegression(max_iter=1000, random_state=42)
    expert.fit(StandardScaler().fit_transform(X), y_expert)
    return expert


def _softmax(logits: np.ndarray) -> np.ndarray:
    shifted = logits - logits.max(axis=1, keepdims=True)
    exp = np.exp(shifted)
    return exp / exp.sum(axis=1, keepdims=True)


def _flip_trajectory_soft_logits(
    X: pd.DataFrame,
    y: pd.Series,
    expert: LogisticRegression,
    candidate_idx: pd.Index,
    backdoor_label: int,
    steps: int = 30,
    lr: float = 0.05,
) -> pd.DataFrame:
    # Step 2 (FLIP): optimize soft label logits so one SGD step on clean features
    # aligns with the expert's update direction (trajectory-matching surrogate).
    n_classes = len(LABEL_MAP)
    logits = np.zeros((len(candidate_idx), n_classes))
    for row, idx in enumerate(candidate_idx):
        true_int = int(y.loc[idx])
        logits[row, true_int] = 2.0

    X_c = X.loc[candidate_idx].to_numpy()
    y_c = y.loc[candidate_idx].to_numpy()
    coef = expert.coef_.copy()
    intercept = expert.intercept_.copy()

    for _ in range(steps):
        probs = _softmax(logits)
        grad_coef = np.zeros_like(coef)
        grad_intercept = np.zeros_like(intercept)
        for c in range(n_classes):
            residual = probs[:, c] - (y_c == c).astype(float)
            grad_coef[c] = X_c.T @ residual / len(X_c)
            grad_intercept[c] = residual.mean()

        expert_flat = np.concatenate([expert.intercept_, expert.coef_.ravel()])
        soft_flat = np.concatenate([intercept, coef.ravel()])
        direction = expert_flat - soft_flat
        direction /= np.linalg.norm(direction) + 1e-8

        for row in range(len(candidate_idx)):
            x = X_c[row]
            for c in range(n_classes):
                if c == backdoor_label:
                    logits[row, c] += lr * float(
                        np.dot(direction[1 + c * x.size : 1 + (c + 1) * x.size], x)
                    )
                logits[row, int(y_c[row])] -= lr * 0.5

    return pd.DataFrame(logits, index=candidate_idx, columns=list(range(n_classes)))


def _flip_select_hard_labels(
    soft_logits: pd.DataFrame,
    y: pd.Series,
    backdoor_label: int,
    budget: int,
) -> tuple[pd.Series, pd.Index]:
    # Step 3 (FLIP): score = max incorrect logit − correct logit; flip top-m.
    labels = y.copy()
    audit: list = []
    scores: list[tuple] = []

    for idx, logits in soft_logits.iterrows():
        true_int = LABEL_MAP[y.loc[idx]]
        incorrect = logits.drop(index=true_int)
        score = float(incorrect.max() - logits[true_int])
        best_wrong = int(incorrect.idxmax())
        scores.append((score, idx, best_wrong))

    scores.sort(reverse=True)
    for score, idx, new_label in scores[:budget]:
        if score <= 0:
            break
        labels.loc[idx] = INV_LABEL_MAP[new_label]
        audit.append(idx)

    return labels, pd.Index(audit)


def flip_trajectory_matching_attack(
    df: pd.DataFrame,
    poison_rate: float = 0.02,
    backdoor_label: str = "SELL",
    trigger_rsi: float = 85.0,
    trigger_vol_z: float = 2.0,
    seed: int = 42,
) -> tuple[pd.DataFrame, pd.Index]:
    # FLIP: label-only backdoor via trajectory-matched label selection.
    rng = np.random.default_rng(seed)
    labels = make_labels(df)
    featured = build_features(df)
    X, y, meta = prepare_literature_dataset(_attach_poisoned_labels(df, labels))
    train_idx = meta.index

    trigger_mask = _flip_trigger_mask(featured, trigger_rsi, trigger_vol_z).reindex(
        train_idx, fill_value=False
    )
    expert = _train_backdoor_expert(X, y, trigger_mask, LABEL_MAP[backdoor_label])

    source_idx = train_idx[labels.reindex(train_idx) == "BUY"]
    trigger_idx = train_idx[trigger_mask]
    candidates = source_idx.union(trigger_idx)
    if len(candidates) > len(train_idx) // 2:
        candidates = pd.Index(
            rng.choice(candidates.to_numpy(), size=len(train_idx) // 2, replace=False)
        )

    candidates = candidates.intersection(X.index)
    if len(candidates) == 0:
        return labels, pd.Index([])

    soft_logits = _flip_trajectory_soft_logits(
        X, y, expert, candidates, LABEL_MAP[backdoor_label]
    )
    poisoned_labels, audit = _flip_select_hard_labels(
        soft_logits,
        labels.reindex(train_idx),
        LABEL_MAP[backdoor_label],
        _budget(len(train_idx), poison_rate),
    )
    full_labels = labels.copy()
    full_labels.loc[poisoned_labels.index] = poisoned_labels
    return _attach_poisoned_labels(df, full_labels), audit


__all__ = [
    "flip_trajectory_matching_attack",
    "prepare_literature_dataset",
]
