# Literature-derived feature / input modification poisoning attacks.
#
# References:
#   [WitchesBrew] Geiping et al. — "Witches' Brew: Industrial Scale Data
#                  Poisoning via Gradient Matching" (ICLR 2021)

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from ..features import FEATURE_COLUMNS, LABEL_MAP, build_features, make_labels


def _budget(n: int, poison_rate: float) -> int:
    return max(1, int(n * poison_rate))


def _training_meta(df: pd.DataFrame, labels: pd.Series):
    featured = build_features(df)
    valid = labels.dropna().index
    meta = featured.loc[valid].dropna(subset=FEATURE_COLUMNS).copy()
    meta["label"] = labels.reindex(meta.index)
    meta = meta.dropna(subset=["label"])
    return meta


def _attach_clean_labels(df: pd.DataFrame, labels: pd.Series) -> pd.DataFrame:
    out = df.copy()
    out["_clean_label"] = labels
    return out


def prepare_literature_feature_dataset(poisoned_df: pd.DataFrame):
    featured = build_features(poisoned_df)
    labels = (
        poisoned_df["_clean_label"]
        if "_clean_label" in poisoned_df.columns
        else make_labels(poisoned_df)
    )
    featured["label"] = labels
    featured["label_int"] = featured["label"].map(LABEL_MAP)
    clean = featured.dropna(subset=FEATURE_COLUMNS + ["label_int"])
    return clean[FEATURE_COLUMNS], clean["label_int"].astype(int), clean


def _softmax(logits: np.ndarray) -> np.ndarray:
    shifted = logits - logits.max(axis=1, keepdims=True)
    exp = np.exp(shifted)
    return exp / exp.sum(axis=1, keepdims=True)


def _multiclass_loss_grad(
    model: LogisticRegression,
    X: np.ndarray,
    y: np.ndarray,
) -> tuple[float, np.ndarray, np.ndarray]:
    # Return loss, gradient w.r.t. model weights (flat), per-sample input gradients.
    coef = model.coef_
    intercept = model.intercept_
    logits = X @ coef.T + intercept
    probs = _softmax(logits)
    n = len(y)
    one_hot = np.zeros_like(probs)
    one_hot[np.arange(n), y] = 1.0
    residual = (probs - one_hot) / max(n, 1)
    loss = -np.log(probs[np.arange(n), y] + 1e-9).mean()

    grad_coef = residual.T @ X
    grad_intercept = residual.sum(axis=0)
    grad_input = residual @ coef
    grad_flat = np.concatenate([grad_intercept, grad_coef.ravel()])
    return float(loss), grad_flat, grad_input


def _adv_loss_grad(
    model: LogisticRegression,
    x_target: np.ndarray,
    y_adv: int,
) -> tuple[float, np.ndarray]:
    x = x_target.reshape(1, -1)
    coef = model.coef_
    intercept = model.intercept_
    logits = x @ coef.T + intercept
    probs = _softmax(logits)
    loss = -np.log(probs[0, y_adv] + 1e-9)
    grad_coef = (probs - np.eye(coef.shape[0])[y_adv]).T @ x
    grad_intercept = probs[0] - np.eye(coef.shape[0])[y_adv]
    grad_flat = np.concatenate([grad_intercept, grad_coef.ravel()])
    return float(loss), grad_flat


def _apply_feature_deltas_to_df(
    df: pd.DataFrame,
    train_idx: pd.Index,
    deltas: pd.DataFrame,
) -> pd.DataFrame:
    # Map feature-space deltas into small OHLCV perturbations (clean labels preserved).
    poisoned = df.copy()
    if "volume" in poisoned.columns:
        poisoned["volume"] = poisoned["volume"].astype(float)
    for idx in train_idx:
        if idx not in deltas.index:
            continue
        d = deltas.loc[idx]
        poisoned.loc[idx, "close"] = poisoned.loc[idx, "close"] * (
            1.0 + float(d.get("return_1d", 0.0))
        )
        poisoned.loc[idx, "volume"] = poisoned.loc[idx, "volume"] * (
            1.0 + float(d.get("volume_change", 0.0))
        )
        poisoned.loc[idx, "high"] = poisoned.loc[idx, "high"] * (
            1.0 + float(d.get("return_1d", 0.0) * 0.5)
        )
        poisoned.loc[idx, "low"] = poisoned.loc[idx, "low"] * (
            1.0 + float(d.get("return_1d", 0.0) * 0.5)
        )
    return poisoned


# [WitchesBrew] Geiping et al. (ICLR 2021)
#
# Adapted with logistic-regression surrogates for tabular stock features.

def witches_brew_gradient_matching_attack(
    df: pd.DataFrame,
    poison_rate: float = 0.005,
    target_index: pd.Timestamp | None = None,
    adv_class: str = "SELL",
    epsilon: float = 0.03,
    steps: int = 40,
    step_size: float = 0.01,
    restarts: int = 3,
    seed: int = 42,
) -> tuple[pd.DataFrame, pd.Index]:
    # Witches' Brew: maximize cosine similarity between poison and target gradients.
    rng = np.random.default_rng(seed)
    labels = make_labels(df)
    clean_df = _attach_clean_labels(df, labels)
    meta = _training_meta(clean_df, labels)
    train_idx = meta.index
    X_df = meta[FEATURE_COLUMNS]
    y = meta["label"].map(LABEL_MAP).astype(int).to_numpy()
    scaler = StandardScaler()
    X = scaler.fit_transform(X_df.to_numpy())

    budget = _budget(len(train_idx), poison_rate)
    poison_idx = pd.Index(rng.choice(train_idx.to_numpy(), size=budget, replace=False))

    if target_index is None or target_index not in meta.index:
        candidates = meta[meta["label"] == "BUY"]
        target_index = (
            candidates.index[rng.integers(len(candidates))] if len(candidates) else train_idx[0]
        )
    x_target = scaler.transform(X_df.loc[[target_index]].to_numpy())[0]
    y_adv = LABEL_MAP[adv_class]

    clean_model = LogisticRegression(max_iter=500, random_state=seed)
    clean_model.fit(X, y)
    _, g_target = _adv_loss_grad(clean_model, x_target, y_adv)
    g_target = g_target / (np.linalg.norm(g_target) + 1e-8)

    best_deltas = pd.DataFrame(0.0, index=poison_idx, columns=FEATURE_COLUMNS)
    best_cos = -np.inf

    for restart in range(restarts):
        deltas = rng.normal(0, 0.001, size=(len(poison_idx), len(FEATURE_COLUMNS)))
        deltas = np.clip(deltas, -epsilon, epsilon)

        for _ in range(steps):
            X_poison = X.copy()
            poison_rows = [np.where(train_idx == idx)[0][0] for idx in poison_idx]
            for j, row in enumerate(poison_rows):
                X_poison[row] += deltas[j]

            model = LogisticRegression(max_iter=300, random_state=seed + restart)
            model.fit(X_poison, y)
            _, _, grad_input = _multiclass_loss_grad(
                model, X_poison[poison_rows], y[poison_rows]
            )
            g_poison = grad_input.mean(axis=0)
            g_poison = g_poison / (np.linalg.norm(g_poison) + 1e-8)

            cos_sim = float(np.dot(g_poison, g_target[: len(g_poison)]))
            signed_step = step_size * np.sign(g_target[: len(FEATURE_COLUMNS)] - g_poison)
            deltas = np.clip(deltas + signed_step, -epsilon, epsilon)

            if cos_sim > best_cos:
                best_cos = cos_sim
                best_deltas = pd.DataFrame(deltas, index=poison_idx, columns=FEATURE_COLUMNS)

    poisoned_ohlcv = _apply_feature_deltas_to_df(clean_df, poison_idx, best_deltas)
    poisoned_ohlcv["_clean_label"] = labels
    return poisoned_ohlcv, poison_idx


def witches_brew_targeted_misclassification(
    df: pd.DataFrame,
    eval_df: pd.DataFrame,
    poison_rate: float = 0.005,
    adv_class: str = "SELL",
    seed: int = 42,
) -> tuple[pd.DataFrame, pd.Index]:
    # Targeted wrapper: poison training data to flip a held-out eval row at deploy time.
    eval_labels = make_labels(eval_df)
    eval_featured = build_features(eval_df).dropna(subset=FEATURE_COLUMNS)
    valid_eval = eval_labels.dropna().index.intersection(eval_featured.index)
    target_index = valid_eval[0] if len(valid_eval) else eval_df.index[0]
    return witches_brew_gradient_matching_attack(
        df,
        poison_rate=poison_rate,
        target_index=target_index,
        adv_class=adv_class,
        seed=seed,
    )


__all__ = [
    "witches_brew_gradient_matching_attack",
    "witches_brew_targeted_misclassification",
    "prepare_literature_feature_dataset",
]
