# Run baseline + attacks for all ticker groups and export a cross-ticker summary 

import json
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.pipeline import run_pipeline
from src.tickers import ALL_TICKERS, TICKER_GROUPS, TICKER_TO_GROUP

SUMMARY_PATH = ROOT / "data" / "multi_ticker_summary.json"
SUMMARY_CSV = ROOT / "data" / "multi_ticker_summary.csv"


def build_summary_rows() -> list[dict]:
    rows = []
    for ticker in ALL_TICKERS:
        results_path = ROOT / "data" / "tickers" / ticker / "all_results_5y.json"
        if not results_path.exists():
            continue
        with open(results_path) as f:
            results = json.load(f)
        group = TICKER_TO_GROUP[ticker]
        group_label = TICKER_GROUPS[group]["label"]
        baseline = next(r for r in results if r["attack"] == "baseline")
        for row in results:
            rows.append({
                "ticker": ticker,
                "group": group,
                "group_label": group_label,
                "attack": row["attack"],
                "accuracy": row.get("accuracy"),
                "macro_f1": row.get("macro_f1"),
                "strategy_return": row.get("strategy_return"),
                "buy_hold_return": row.get("buy_hold_return"),
                "signal_flip_rate": row.get("signal_flip_rate", 0.0),
                "f1_delta": row.get("macro_f1", 0) - baseline["macro_f1"] if row["attack"] != "baseline" else 0.0,
                "pnl_delta": row.get("strategy_return", 0) - baseline["strategy_return"] if row.get("strategy_return") is not None and row["attack"] != "baseline" else 0.0,
            })
    return rows


def main():
    print(f"Running full pipeline for {len(ALL_TICKERS)} tickers across {len(TICKER_GROUPS)} groups\n")

    for i, ticker in enumerate(ALL_TICKERS, 1):
        group = TICKER_GROUPS[TICKER_TO_GROUP[ticker]]["label"]
        print(f"[{i}/{len(ALL_TICKERS)}] {ticker} ({group})")
        try:
            result = run_pipeline(ticker)
            b = result["baseline"]
            print(f"  baseline: F1={b['macro_f1']:.3f}, return={b['strategy_return']:.2%}")
            for row in result["poisoning"]:
                print(f"  {row['attack']}: F1={row['macro_f1']:.3f}, flip={row['signal_flip_rate']:.1%}")
            for row in result["supply_chain"]:
                print(f"  {row['attack']}: F1={row['macro_f1']:.3f}, flip={row['signal_flip_rate']:.1%}")
        except Exception as exc:
            print(f"  FAILED: {exc}")
        print()
        time.sleep(0.75)

    rows = build_summary_rows()
    with open(SUMMARY_PATH, "w") as f:
        json.dump(rows, f, indent=2)

    df = pd.DataFrame(rows)
    df.to_csv(SUMMARY_CSV, index=False)

    print(f"Summary saved -> {SUMMARY_PATH}")
    print(f"Summary saved -> {SUMMARY_CSV}")

    if not df.empty:
        print("\nBaseline F1 by ticker:")
        baseline_df = df[df["attack"] == "baseline"].sort_values("macro_f1", ascending=False)
        print(baseline_df[["ticker", "group_label", "macro_f1", "strategy_return"]].to_string(index=False))

        print("\nAvg signal flip rate by attack:")
        attack_df = df[df["attack"] != "baseline"].groupby("attack")["signal_flip_rate"].mean()
        print(attack_df.sort_values(ascending=False).to_string())


if __name__ == "__main__":
    main()
