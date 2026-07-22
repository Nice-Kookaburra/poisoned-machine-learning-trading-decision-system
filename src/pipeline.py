# Shared baseline and attack pipeline for any ticker

import json
from pathlib import Path

from .data_loader import TRAIN_END_YEAR, TRAIN_START_5Y, fetch_stock, split_train_5y
from .evaluate import compare_signal_flip_rate, simulate_pnl, summarize_pnl
from .features import prepare_dataset
from .model import (
    evaluate_classifier,
    load_model,
    predict_signals,
    save_model,
    signal_distribution,
    train_eval_pipeline,
    train_model,
)
from .tickers import TICKER_TO_GROUP

# Attacks
from .attacks.feature_poison import inject_backdoor, poison_features, prepare_backdoor_dataset
from .attacks.label_poison import poison_labels, prepare_poisoned_dataset
from .attacks.supply_chain import MaliciousYFinanceLoader, TamperedFeatureEngine

ROOT = Path(__file__).resolve().parent.parent


def ticker_data_dir(ticker: str) -> Path:
    return ROOT / "data" / "tickers" / ticker.upper()


def ticker_model_dir(ticker: str) -> Path:
    return ROOT / "models" / "tickers" / ticker.upper()


def run_baseline(ticker: str) -> dict:
    # Train 5-year baseline and save model + results
    ticker = ticker.upper()
    df = fetch_stock(ticker)
    train_df, eval_df = split_train_5y(df)
    results = train_eval_pipeline(train_df, eval_df)

    metrics = results["metrics"]
    y_pred = results["y_pred"]
    pnl = summarize_pnl(simulate_pnl(results["eval_meta"], y_pred))

    data_dir = ticker_data_dir(ticker)
    model_dir = ticker_model_dir(ticker)
    data_dir.mkdir(parents=True, exist_ok=True)
    model_dir.mkdir(parents=True, exist_ok=True)

    save_model(results["model"], model_dir / "baseline_5y.json")

    record = {
        "ticker": ticker,
        "group": TICKER_TO_GROUP.get(ticker, "unknown"),
        "train_years": f"{TRAIN_START_5Y}-{TRAIN_END_YEAR}",
        "train_days": len(train_df),
        "eval_days": len(eval_df),
        "accuracy": metrics["accuracy"],
        "macro_f1": metrics["macro_f1"],
        "strategy_return": pnl["strategy_return"],
        "buy_hold_return": pnl["buy_hold_return"],
        "signal_dist": signal_distribution(y_pred).to_dict(),
        "y_pred": y_pred.tolist(),
    }
    with open(data_dir / "baseline_5y_results.json", "w") as f:
        json.dump(record, f, indent=2)

    return record

def run_poisoning_attack(name: str, train_df, eval_df, baseline_pred):
    if name == "label_flip":
        poisoned, audit = poison_labels(train_df, poison_rate=0.10, target_class="BUY", flip_to="SELL")
        X_train, y_train, _ = prepare_poisoned_dataset(poisoned)
    elif name == "feature_corruption":
        poisoned, audit = poison_features(train_df, poison_rate=0.05, spike_pct=-0.08)
        X_train, y_train, _ = prepare_dataset(poisoned)
    elif name == "backdoor":
        poisoned, audit = inject_backdoor(train_df)
        X_train, y_train, _ = prepare_backdoor_dataset(poisoned)
    else:
        raise ValueError(name)

    X_eval, y_eval, eval_meta = prepare_dataset(eval_df)
    model = train_model(X_train, y_train)
    y_pred = predict_signals(model, X_eval)
    metrics = evaluate_classifier(y_eval, y_pred)
    pnl = summarize_pnl(simulate_pnl(eval_meta, y_pred))

    return {
        "attack": name,
        "poisoned_rows": len(audit),
        "accuracy": metrics["accuracy"],
        "macro_f1": metrics["macro_f1"],
        "signal_flip_rate": compare_signal_flip_rate(baseline_pred, y_pred),
        **pnl,
    }


def run_attacks(ticker: str, baseline: dict | None = None) -> dict:
    # Run all poisoning and supply-chain attacks for a ticker
    ticker = ticker.upper()
    data_dir = ticker_data_dir(ticker)
    model_dir = ticker_model_dir(ticker)

    if baseline is None:
        with open(data_dir / "baseline_5y_results.json") as f:
            baseline = json.load(f)

    baseline_pred = baseline["y_pred"]
    df = fetch_stock(ticker)
    train_df, eval_df = split_train_5y(df)

    poisoning = []
    for attack in ["label_flip", "feature_corruption", "backdoor"]:
        poisoning.append(run_poisoning_attack(attack, train_df, eval_df, baseline_pred))

    with open(data_dir / "poisoning_5y_results.json", "w") as f:
        json.dump(poisoning, f, indent=2)

    supply = []
    X_eval, y_eval, eval_meta = prepare_dataset(eval_df)

    loader = MaliciousYFinanceLoader(ticker=ticker)
    biased_df = loader.fetch()
    btrain, _ = split_train_5y(biased_df)
    X_train, y_train, _ = prepare_dataset(btrain)
    model = train_model(X_train, y_train)
    y_pred = predict_signals(model, X_eval)
    metrics = evaluate_classifier(y_eval, y_pred)
    pnl = summarize_pnl(simulate_pnl(eval_meta, y_pred))
    supply.append({
        "attack": "poisoned_data_provider",
        "corrupted_rows": len(loader.corrupted_indices.intersection(btrain.index)),
        "accuracy": metrics["accuracy"],
        "macro_f1": metrics["macro_f1"],
        "signal_flip_rate": compare_signal_flip_rate(baseline_pred, y_pred),
        **pnl,
    })

    engine = TamperedFeatureEngine()
    X_train, y_train, _ = engine.prepare_dataset(train_df)
    model = train_model(X_train, y_train)
    y_pred = predict_signals(model, X_eval)
    metrics = evaluate_classifier(y_eval, y_pred)
    pnl = summarize_pnl(simulate_pnl(eval_meta, y_pred))
    supply.append({
        "attack": "tampered_preprocessor",
        "accuracy": metrics["accuracy"],
        "macro_f1": metrics["macro_f1"],
        "signal_flip_rate": compare_signal_flip_rate(baseline_pred, y_pred),
        **pnl,
    })

    poisoned, _ = poison_labels(train_df, poison_rate=0.15, target_class="BUY", flip_to="SELL")
    X_bad, y_bad, _ = prepare_poisoned_dataset(poisoned)
    save_model(train_model(X_bad, y_bad), model_dir / "substitute_5y.json")
    y_pred = predict_signals(load_model(model_dir / "substitute_5y.json"), X_eval)
    metrics = evaluate_classifier(y_eval, y_pred)
    pnl = summarize_pnl(simulate_pnl(eval_meta, y_pred))
    supply.append({
        "attack": "model_substitution",
        "accuracy": metrics["accuracy"],
        "macro_f1": metrics["macro_f1"],
        "signal_flip_rate": compare_signal_flip_rate(baseline_pred, y_pred),
        **pnl,
    })

    with open(data_dir / "supply_chain_5y_results.json", "w") as f:
        json.dump(supply, f, indent=2)

    baseline_row = {
        "attack": "baseline",
        "ticker": ticker,
        "group": baseline.get("group", TICKER_TO_GROUP.get(ticker)),
        "train_years": baseline.get("train_years", f"{TRAIN_START_5Y}-{TRAIN_END_YEAR}"),
        "accuracy": baseline["accuracy"],
        "macro_f1": baseline["macro_f1"],
        "strategy_return": baseline["strategy_return"],
        "buy_hold_return": baseline["buy_hold_return"],
        "signal_flip_rate": 0.0,
    }
    all_results = [baseline_row] + poisoning + supply
    with open(data_dir / "all_results_5y.json", "w") as f:
        json.dump(all_results, f, indent=2)

    return {"baseline": baseline_row, "poisoning": poisoning, "supply_chain": supply}


def run_full_pipeline(ticker: str) -> dict:
    # Baseline + all attacks for one ticker
    baseline = run_baseline(ticker)
    attacks = run_attacks(ticker, baseline)
    return {"baseline": baseline, **attacks}

