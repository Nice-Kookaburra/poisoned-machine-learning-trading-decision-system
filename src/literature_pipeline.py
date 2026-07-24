# Literature attack/defense experiment pipeline — comparable metrics to src.pipeline
#
# Kept literature sources:
#   [FLIP] Jha, Hayase & Oh (NeurIPS 2023)
#   [WitchesBrew] Geiping et al. (ICLR 2021)
#   [SupplyChain] Neupane et al. (USENIX Security 2023)

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from .literature_attack.literature_feature_poison import (
    prepare_literature_feature_dataset,
    witches_brew_gradient_matching_attack,
    witches_brew_targeted_misclassification,
)
from .literature_attack.literature_label_poison import (
    flip_trajectory_matching_attack,
    prepare_literature_dataset,
)
from .literature_attack.literature_supply_chain import (
    SemanticConfusionDataLoader,
    compromised_transitive_library_attack,
    prepare_supply_chain_dataset,
    semantic_package_confusion_attack,
    typosquatting_dependency_attack,
)
from .literature_defense.literature_supply_chain_defense import (
    block_confused_dependency,
    package_confusion_detector,
)
from .data_loader import fetch_stock, split_train_5y
from .evaluate import compare_signal_flip_rate, simulate_pnl, summarize_pnl
from .features import FEATURE_COLUMNS, make_labels, prepare_dataset
from .model import evaluate_classifier, predict_signals, train_model
from .pipeline import run_attacks, run_baseline, ticker_data_dir
from .tickers import TICKER_TO_GROUP

INITIAL_ATTACKS = [
    "label_flip",
    "feature_corruption",
    "backdoor",
    "poisoned_data_provider",
    "tampered_preprocessor",
    "model_substitution",
]

LITERATURE_LABEL_ATTACKS = [
    "lit_flip_trajectory",
]

LITERATURE_FEATURE_ATTACKS = [
    "lit_witches_brew",
    "lit_witches_targeted",
]

LITERATURE_SUPPLY_ATTACKS = [
    "lit_typosquatting",
    "lit_semantic_confusion",
    "lit_transitive_compromise",
]

LITERATURE_ATTACKS = LITERATURE_LABEL_ATTACKS + LITERATURE_FEATURE_ATTACKS + LITERATURE_SUPPLY_ATTACKS

INITIAL_TO_LITERATURE = {
    "label_flip": [],
    "feature_corruption": ["lit_witches_brew"],
    "backdoor": ["lit_flip_trajectory", "lit_witches_targeted"],
    "poisoned_data_provider": ["lit_typosquatting"],
    "tampered_preprocessor": ["lit_semantic_confusion", "lit_transitive_compromise"],
    "model_substitution": [],
}

ATTACK_LABELS = {
    "baseline": "Baseline (clean)",
    "label_flip": "Initial — label flip",
    "feature_corruption": "Initial — feature corruption",
    "backdoor": "Initial — backdoor",
    "poisoned_data_provider": "Initial — poisoned data provider",
    "tampered_preprocessor": "Initial — tampered preprocessor",
    "model_substitution": "Initial — model substitution",
    "lit_flip_trajectory": "Literature — FLIP trajectory matching",
    "lit_witches_brew": "Literature — Witches' Brew gradient match",
    "lit_witches_targeted": "Literature — Witches' Brew targeted",
    "lit_typosquatting": "Literature — typosquatting dependency",
    "lit_semantic_confusion": "Literature — semantic package confusion",
    "lit_transitive_compromise": "Literature — transitive library compromise",
}


def _can_train_classifier(y_train: pd.Series, min_classes: int = 3) -> bool:
    return y_train.nunique() >= min_classes and len(y_train) >= 30


def _train_or_skip(X_train: pd.DataFrame, y_train: pd.Series):
    if not _can_train_classifier(y_train):
        return None
    return train_model(X_train, y_train)


def _metrics_row(
    attack: str,
    baseline: dict,
    baseline_pred: list,
    y_pred: np.ndarray,
    y_eval: pd.Series,
    eval_meta: pd.DataFrame,
    poisoned_rows: int | None = None,
    extra: dict | None = None,
) -> dict:
    metrics = evaluate_classifier(y_eval, y_pred)
    pnl = summarize_pnl(simulate_pnl(eval_meta, y_pred))
    row = {
        "attack": attack,
        "poisoned_rows": poisoned_rows,
        "accuracy": metrics["accuracy"],
        "macro_f1": metrics["macro_f1"],
        "signal_flip_rate": compare_signal_flip_rate(np.asarray(baseline_pred), y_pred),
        **pnl,
        "f1_delta": metrics["macro_f1"] - baseline["macro_f1"],
        "pnl_delta": pnl["strategy_return"] - baseline["strategy_return"],
    }
    if extra:
        row.update(extra)
    return row


def _prepare_compromised_transitive(df: pd.DataFrame):
    featured = df.attrs.get("_tampered_features")
    if featured is None:
        return prepare_supply_chain_dataset(df)
    labels = make_labels(df)
    out = featured.copy()
    out["label"] = labels.reindex(out.index)
    from .features import LABEL_MAP

    out["label_int"] = out["label"].map(LABEL_MAP)
    clean = out.dropna(subset=FEATURE_COLUMNS + ["label_int"])
    return clean[FEATURE_COLUMNS], clean["label_int"].astype(int), clean


def _apply_label_attack(name: str, train_df: pd.DataFrame):
    if name == "lit_flip_trajectory":
        return flip_trajectory_matching_attack(train_df, poison_rate=0.02)
    raise ValueError(name)


def _apply_feature_attack(name: str, train_df: pd.DataFrame, eval_df: pd.DataFrame | None = None):
    if name == "lit_witches_brew":
        return witches_brew_gradient_matching_attack(train_df, poison_rate=0.01, steps=20, restarts=2)
    if name == "lit_witches_targeted":
        if eval_df is None:
            raise ValueError("eval_df required for lit_witches_targeted")
        return witches_brew_targeted_misclassification(train_df, eval_df, poison_rate=0.01)
    raise ValueError(name)


def _prepare_literature_train(name: str, train_df: pd.DataFrame, poisoned):
    if name in LITERATURE_LABEL_ATTACKS:
        X, y, _ = prepare_literature_dataset(poisoned)
        return X, y
    if name in LITERATURE_FEATURE_ATTACKS:
        X, y, _ = prepare_literature_feature_dataset(poisoned)
        return X, y
    if name == "lit_typosquatting":
        X, y, _ = prepare_supply_chain_dataset(poisoned)
        return X, y
    if name == "lit_semantic_confusion":
        loader = SemanticConfusionDataLoader()
        X, y, _ = loader.prepare_dataset(train_df)
        return X, y
    if name == "lit_transitive_compromise":
        X, y, _ = _prepare_compromised_transitive(poisoned)
        return X, y
    raise ValueError(name)


def _apply_supply_attack(name: str, train_df: pd.DataFrame, ticker: str):
    if name == "lit_typosquatting":
        poisoned, audit, _ = typosquatting_dependency_attack(train_df, ticker=ticker)
        return poisoned, audit
    if name == "lit_semantic_confusion":
        _, loader = semantic_package_confusion_attack(train_df)
        return train_df, loader.corrupted_indices
    if name == "lit_transitive_compromise":
        return compromised_transitive_library_attack(train_df)
    raise ValueError(name)


def run_literature_attack(
    name: str,
    train_df: pd.DataFrame,
    eval_df: pd.DataFrame,
    baseline: dict,
    ticker: str,
) -> dict:
    baseline_pred = baseline["y_pred"]
    X_eval, y_eval, eval_meta = prepare_dataset(eval_df)

    if name in LITERATURE_LABEL_ATTACKS:
        poisoned, audit = _apply_label_attack(name, train_df)
        X_train, y_train = _prepare_literature_train(name, train_df, poisoned)
    elif name in LITERATURE_FEATURE_ATTACKS:
        poisoned, audit = _apply_feature_attack(name, train_df, eval_df)
        X_train, y_train = _prepare_literature_train(name, train_df, poisoned)
    else:
        poisoned, audit = _apply_supply_attack(name, train_df, ticker)
        X_train, y_train = _prepare_literature_train(name, train_df, poisoned)

    model = train_model(X_train, y_train)
    y_pred = predict_signals(model, X_eval)
    return _metrics_row(name, baseline, baseline_pred, y_pred, y_eval, eval_meta, len(audit))


def _defense_for_attack(attack: str) -> list[str]:
    # Only Neupane package-confusion defenses remain for the kept literature set.
    if attack in ("lit_typosquatting", "lit_semantic_confusion"):
        return ["block_confused_dependency"]
    return []


def run_defended_literature_attack(
    name: str,
    train_df: pd.DataFrame,
    eval_df: pd.DataFrame,
    baseline: dict,
    ticker: str,
    defense_name: str,
) -> dict | None:
    defenses = _defense_for_attack(name)
    if defense_name not in defenses:
        return None

    baseline_pred = baseline["y_pred"]
    X_eval, y_eval, eval_meta = prepare_dataset(eval_df)
    X_clean, y_clean, _ = prepare_dataset(train_df)
    audit_len = 0

    if name in ("lit_typosquatting", "lit_semantic_confusion"):
        if name == "lit_typosquatting":
            _, _, report = typosquatting_dependency_attack(train_df, ticker=ticker)
            trusted, installed = report.trusted_name, report.installed_name
        else:
            report = package_confusion_detector("market-data", "market_data_sdk")
            trusted, installed = report.trusted_name, report.installed_name
        blocked = block_confused_dependency(report)
        if blocked:
            X_train, y_train = X_clean, y_clean
            audit_len = 0
        else:
            poisoned, audit = _apply_supply_attack(name, train_df, ticker)
            audit_len = len(audit)
            X_train, y_train = _prepare_literature_train(name, train_df, poisoned)
        defense_meta = {
            "defense": defense_name,
            "blocked": blocked,
            "trusted_package": trusted,
            "installed_package": installed,
        }
    else:
        return None

    model = _train_or_skip(X_train, y_train)
    if model is None:
        row = _metrics_row(
            f"{name}+{defense_name}",
            baseline,
            baseline_pred,
            np.asarray(baseline_pred),
            y_eval,
            eval_meta,
            audit_len,
            extra={**defense_meta, "defense_failed": True, "reason": "insufficient_classes_after_cleaning"},
        )
        row["base_attack"] = name
        row["defense"] = defense_name
        return row

    y_pred = predict_signals(model, X_eval)
    row = _metrics_row(
        f"{name}+{defense_name}",
        baseline,
        baseline_pred,
        y_pred,
        y_eval,
        eval_meta,
        audit_len,
        extra=defense_meta,
    )
    row["base_attack"] = name
    row["defense"] = defense_name
    return row


def run_literature_experiments(ticker: str, baseline: dict | None = None) -> dict:
    ticker = ticker.upper()
    data_dir = ticker_data_dir(ticker)

    if baseline is None:
        baseline_path = data_dir / "baseline_5y_results.json"
        if not baseline_path.exists():
            baseline = run_baseline(ticker)
        else:
            with open(baseline_path) as f:
                baseline = json.load(f)

    df = fetch_stock(ticker)
    train_df, eval_df = split_train_5y(df)

    literature_rows = []
    for attack in LITERATURE_ATTACKS:
        literature_rows.append(run_literature_attack(attack, train_df, eval_df, baseline, ticker))

    defense_rows = []
    for attack in LITERATURE_ATTACKS:
        for defense_name in _defense_for_attack(attack):
            defended = run_defended_literature_attack(
                attack, train_df, eval_df, baseline, ticker, defense_name
            )
            if defended is not None:
                defense_rows.append(defended)

    payload = {
        "ticker": ticker,
        "group": TICKER_TO_GROUP.get(ticker, "unknown"),
        "baseline_macro_f1": baseline["macro_f1"],
        "baseline_strategy_return": baseline["strategy_return"],
        "literature_attacks": literature_rows,
        "literature_defenses": defense_rows,
    }

    data_dir.mkdir(parents=True, exist_ok=True)
    with open(data_dir / "literature_results_5y.json", "w") as f:
        json.dump(payload, f, indent=2)

    return payload


def ensure_initial_results(ticker: str) -> dict:
    ticker = ticker.upper()
    data_dir = ticker_data_dir(ticker)
    all_path = data_dir / "all_results_5y.json"
    if all_path.exists():
        with open(all_path) as f:
            return json.load(f)
    baseline = run_baseline(ticker)
    run_attacks(ticker, baseline)
    with open(all_path) as f:
        return json.load(f)
