# Run initial + literature attacks and defenses for all tickers

import json
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.literature_pipeline import (
    INITIAL_ATTACKS,
    LITERATURE_ATTACKS,
    ensure_initial_results,
    run_literature_experiments,
)
from src.tickers import ALL_TICKERS, TICKER_GROUPS, TICKER_TO_GROUP

SUMMARY_JSON = ROOT / "data" / "literature_experiments_summary.json"
SUMMARY_CSV = ROOT / "data" / "literature_experiments_summary.csv"
DEFENSE_JSON = ROOT / "data" / "literature_defense_summary.json"
DEFENSE_CSV = ROOT / "data" / "literature_defense_summary.csv"
COMPARISON_CSV = ROOT / "data" / "literature_vs_initial_summary.csv"


def _flatten_rows() -> tuple[list[dict], list[dict], list[dict]]:
    attack_rows: list[dict] = []
    defense_rows: list[dict] = []
    comparison_rows: list[dict] = []

    for ticker in ALL_TICKERS:
        initial_path = ROOT / "data" / "tickers" / ticker / "all_results_5y.json"
        lit_path = ROOT / "data" / "tickers" / ticker / "literature_results_5y.json"
        if not initial_path.exists() or not lit_path.exists():
            continue

        with open(initial_path) as f:
            initial = json.load(f)
        with open(lit_path) as f:
            literature = json.load(f)

        group = TICKER_TO_GROUP[ticker]
        group_label = TICKER_GROUPS[group]["label"]
        baseline = next(r for r in initial if r["attack"] == "baseline")

        for row in initial:
            attack_rows.append(
                {
                    "ticker": ticker,
                    "group": group,
                    "group_label": group_label,
                    "family": "initial",
                    "attack": row["attack"],
                    "accuracy": row.get("accuracy"),
                    "macro_f1": row.get("macro_f1"),
                    "strategy_return": row.get("strategy_return"),
                    "buy_hold_return": row.get("buy_hold_return"),
                    "signal_flip_rate": row.get("signal_flip_rate", 0.0),
                    "f1_delta": row.get("macro_f1", 0) - baseline["macro_f1"]
                    if row["attack"] != "baseline"
                    else 0.0,
                    "pnl_delta": row.get("strategy_return", 0) - baseline["strategy_return"]
                    if row.get("strategy_return") is not None and row["attack"] != "baseline"
                    else 0.0,
                }
            )

        for row in literature["literature_attacks"]:
            attack_rows.append(
                {
                    "ticker": ticker,
                    "group": group,
                    "group_label": group_label,
                    "family": "literature",
                    "attack": row["attack"],
                    "accuracy": row.get("accuracy"),
                    "macro_f1": row.get("macro_f1"),
                    "strategy_return": row.get("strategy_return"),
                    "buy_hold_return": row.get("buy_hold_return"),
                    "signal_flip_rate": row.get("signal_flip_rate", 0.0),
                    "f1_delta": row.get("f1_delta", row.get("macro_f1", 0) - baseline["macro_f1"]),
                    "pnl_delta": row.get("pnl_delta", 0.0),
                    "poisoned_rows": row.get("poisoned_rows"),
                }
            )

        for row in literature["literature_defenses"]:
            base = row.get("base_attack", row["attack"].split("+")[0])
            attack_row = next(
                (a for a in literature["literature_attacks"] if a["attack"] == base),
                None,
            )
            attack_f1 = attack_row["macro_f1"] if attack_row else baseline["macro_f1"]
            attack_flip = attack_row["signal_flip_rate"] if attack_row else 0.0
            f1_gap = baseline["macro_f1"] - attack_f1
            recovered = row["macro_f1"] - attack_f1
            recovery_pct = (recovered / f1_gap * 100.0) if abs(f1_gap) > 1e-9 else 0.0
            flip_reduction = attack_flip - row["signal_flip_rate"]

            defense_rows.append(
                {
                    "ticker": ticker,
                    "group": group,
                    "group_label": group_label,
                    "base_attack": base,
                    "defense": row.get("defense"),
                    "scenario": row["attack"],
                    "accuracy": row.get("accuracy"),
                    "macro_f1": row.get("macro_f1"),
                    "strategy_return": row.get("strategy_return"),
                    "signal_flip_rate": row.get("signal_flip_rate", 0.0),
                    "attack_macro_f1": attack_f1,
                    "attack_signal_flip_rate": attack_flip,
                    "baseline_macro_f1": baseline["macro_f1"],
                    "f1_recovery": recovered,
                    "f1_recovery_pct": recovery_pct,
                    "flip_reduction": flip_reduction,
                    "effective": abs(row["macro_f1"] - baseline["macro_f1"])
                    < abs(attack_f1 - baseline["macro_f1"]),
                }
            )

        for initial_attack in INITIAL_ATTACKS:
            if initial_attack == "baseline":
                continue
            init_row = next(r for r in initial if r["attack"] == initial_attack)
            from src.literature_pipeline import INITIAL_TO_LITERATURE

            mapped = INITIAL_TO_LITERATURE.get(initial_attack, [])
            for lit_attack in mapped:
                lit_row = next(
                    (a for a in literature["literature_attacks"] if a["attack"] == lit_attack),
                    None,
                )
                if lit_row is None:
                    continue
                comparison_rows.append(
                    {
                        "ticker": ticker,
                        "group": group,
                        "group_label": group_label,
                        "initial_attack": initial_attack,
                        "literature_attack": lit_attack,
                        "initial_macro_f1": init_row["macro_f1"],
                        "literature_macro_f1": lit_row["macro_f1"],
                        "initial_flip_rate": init_row["signal_flip_rate"],
                        "literature_flip_rate": lit_row["signal_flip_rate"],
                        "initial_f1_delta": init_row["macro_f1"] - baseline["macro_f1"],
                        "literature_f1_delta": lit_row.get(
                            "f1_delta", lit_row["macro_f1"] - baseline["macro_f1"]
                        ),
                        "literature_stronger": abs(
                            lit_row["macro_f1"] - baseline["macro_f1"]
                        )
                        > abs(init_row["macro_f1"] - baseline["macro_f1"]),
                    }
                )

    return attack_rows, defense_rows, comparison_rows


def main():
    print(f"Running literature experiments for {len(ALL_TICKERS)} tickers\n")

    failures: list[str] = []
    for i, ticker in enumerate(ALL_TICKERS, 1):
        group = TICKER_GROUPS[TICKER_TO_GROUP[ticker]]["label"]
        print(f"[{i}/{len(ALL_TICKERS)}] {ticker} ({group})")
        try:
            ensure_initial_results(ticker)
            payload = run_literature_experiments(ticker)
            b_f1 = payload["baseline_macro_f1"]
            print(f"  baseline F1={b_f1:.3f}")
            for row in payload["literature_attacks"][:3]:
                print(
                    f"  {row['attack']}: F1={row['macro_f1']:.3f}, flip={row['signal_flip_rate']:.1%}"
                )
            print(f"  ... {len(payload['literature_attacks'])} literature attacks, "
                  f"{len(payload['literature_defenses'])} defended runs")
        except Exception as exc:
            print(f"  FAILED: {exc}")
            failures.append(f"{ticker}: {exc}")
        print()
        time.sleep(0.5)

    attack_rows, defense_rows, comparison_rows = _flatten_rows()

    SUMMARY_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(SUMMARY_JSON, "w") as f:
        json.dump(attack_rows, f, indent=2)
    with open(DEFENSE_JSON, "w") as f:
        json.dump(defense_rows, f, indent=2)

    pd.DataFrame(attack_rows).to_csv(SUMMARY_CSV, index=False)
    pd.DataFrame(defense_rows).to_csv(DEFENSE_CSV, index=False)
    pd.DataFrame(comparison_rows).to_csv(COMPARISON_CSV, index=False)

    print(f"Attack summary -> {SUMMARY_CSV}")
    print(f"Defense summary -> {DEFENSE_CSV}")
    print(f"Comparison summary -> {COMPARISON_CSV}")
    if failures:
        print("\nFailures:")
        for item in failures:
            print(f"  - {item}")


if __name__ == "__main__":
    main()
