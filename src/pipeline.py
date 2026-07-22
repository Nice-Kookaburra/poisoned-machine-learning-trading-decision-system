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


