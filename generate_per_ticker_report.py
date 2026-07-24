# Generate per-ticker results tables from multi_ticker_summary.csv 

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.tickers import TICKER_GROUPS

REPORT_DIR = ROOT / "report"

ATTACK_LABELS = {
    "baseline": "Baseline (clean)",
    "label_flip": "Label flip",
    "feature_corruption": "Feature corruption",
    "backdoor": "Backdoor",
    "poisoned_data_provider": "Poisoned data provider",
    "tampered_preprocessor": "Tampered preprocessor",
    "model_substitution": "Model substitution",
}


def fmt_pct(value: float) -> str:
    return f"{value * 100:+.1f}%"


def fmt_flip(value: float) -> str:
    if value == 0:
        return "—"
    return f"{value * 100:.1f}%"


def fmt_delta(value: float) -> str:
    if abs(value) < 1e-9:
        return "—"
    return f"{value:+.3f}"


def ticker_table(df: pd.DataFrame) -> str:
    lines = [
        "| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |",
        "|----------|----------|----------|------|-----------------|-------|-------------|",
    ]
    for _, row in df.iterrows():
        attack = ATTACK_LABELS.get(row["attack"], row["attack"])
        f1_delta = fmt_delta(row["f1_delta"]) if row["attack"] != "baseline" else "—"
        pnl_delta = fmt_pct(row["pnl_delta"]) if row["attack"] != "baseline" else "—"
        lines.append(
            f"| {attack} | {row['accuracy']:.1%} | {row['macro_f1']:.3f} | {f1_delta} | "
            f"{fmt_pct(row['strategy_return'])} | {pnl_delta} | {fmt_flip(row['signal_flip_rate'])} |"
        )
    return "\n".join(lines)


def main():
    summary_path = ROOT / "data" / "multi_ticker_summary.csv"
    if not summary_path.exists():
        raise FileNotFoundError(
            f"Missing {summary_path}. Run the multi-ticker experiment pipeline first."
        )

    summary = pd.read_csv(summary_path)
    attack_order = list(ATTACK_LABELS.keys())
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    sections = [
        "# Per-Ticker Analysis Results",
        "",
        "5-year training window (2021–2025), 2026 evaluation. "
        "Each table shows baseline performance and all six attack scenarios.",
        "",
    ]

    for group_id, info in TICKER_GROUPS.items():
        sections.append(f"## {info['label']}")
        sections.append("")

        for ticker in info["tickers"]:
            sub = summary[summary["ticker"] == ticker].copy()
            if sub.empty:
                continue
            sub["attack"] = pd.Categorical(sub["attack"], categories=attack_order, ordered=True)
            sub = sub.sort_values("attack")

            baseline_rows = sub[sub["attack"] == "baseline"]
            if baseline_rows.empty:
                continue
            baseline = baseline_rows.iloc[0]
            sections.append(f"### {ticker}")
            sections.append("")
            sections.append(
                f"**Group:** {info['label']}  "
                f"**Baseline F1:** {baseline['macro_f1']:.3f}  "
                f"**Baseline return:** {fmt_pct(baseline['strategy_return'])}  "
                f"**Buy & hold:** {fmt_pct(baseline['buy_hold_return'])}"
            )
            sections.append("")
            sections.append(ticker_table(sub))
            sections.append("")

    output = REPORT_DIR / "per_ticker_results.md"
    output.write_text("\n".join(sections), encoding="utf-8")
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
