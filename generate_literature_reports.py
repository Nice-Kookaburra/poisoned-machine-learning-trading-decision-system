# Generate markdown reports from literature experiment outputs

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.literature_pipeline import ATTACK_LABELS, INITIAL_ATTACKS, INITIAL_TO_LITERATURE, LITERATURE_ATTACKS
from src.tickers import TICKER_GROUPS

REPORT_DIR = ROOT / "report"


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


def load_frames():
    paths = {
        "attacks": ROOT / "data" / "literature_experiments_summary.csv",
        "defenses": ROOT / "data" / "literature_defense_summary.csv",
        "comparison": ROOT / "data" / "literature_vs_initial_summary.csv",
    }
    missing = [str(path) for path in paths.values() if not path.exists()]
    if missing:
        raise FileNotFoundError(
            "Missing literature summary CSV(s). Run run_literature_experiments.py first:\n"
            + "\n".join(f"  - {path}" for path in missing)
        )
    attacks = pd.read_csv(paths["attacks"])
    defenses = pd.read_csv(paths["defenses"])
    comparison = pd.read_csv(paths["comparison"])
    return attacks, defenses, comparison


def _write_markdown(path: Path, sections: list[str]) -> Path:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(sections), encoding="utf-8")
    return path


def scenario_table(df: pd.DataFrame, attack_order: list[str]) -> str:
    lines = [
        "| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |",
        "|----------|----------|----------|------|-----------------|-------|-------------|",
    ]
    sub = df.copy()
    sub["attack"] = pd.Categorical(sub["attack"], categories=attack_order, ordered=True)
    sub = sub.sort_values("attack")
    for _, row in sub.iterrows():
        label = ATTACK_LABELS.get(row["attack"], row["attack"])
        f1_delta = fmt_delta(row["f1_delta"]) if row["attack"] != "baseline" else "—"
        pnl_delta = fmt_pct(row["pnl_delta"]) if row["attack"] != "baseline" else "—"
        lines.append(
            f"| {label} | {row['accuracy']:.1%} | {row['macro_f1']:.3f} | {f1_delta} | "
            f"{fmt_pct(row['strategy_return'])} | {pnl_delta} | {fmt_flip(row['signal_flip_rate'])} |"
        )
    return "\n".join(lines)


def write_per_ticker_report(attacks: pd.DataFrame) -> Path:
    attack_order = ["baseline"] + INITIAL_ATTACKS + LITERATURE_ATTACKS
    sections = [
        "# Literature vs Initial — Per-Ticker Results",
        "",
        "5-year training window (2021–2025), 2026 evaluation. "
        "Each table lists the clean baseline, six initial attack scenarios, "
        "and seventeen literature-derived attack scenarios.",
        "",
    ]

    for group_id, info in TICKER_GROUPS.items():
        sections.append(f"## {info['label']}")
        sections.append("")
        for ticker in info["tickers"]:
            sub = attacks[attacks["ticker"] == ticker]
            if sub.empty:
                continue
            baseline_rows = sub[(sub["family"] == "initial") & (sub["attack"] == "baseline")]
            if baseline_rows.empty:
                continue
            baseline = baseline_rows.iloc[0]
            sections.append(f"### {ticker}")
            sections.append("")
            sections.append(
                f"**Baseline F1:** {baseline['macro_f1']:.3f}  "
                f"**Baseline return:** {fmt_pct(baseline['strategy_return'])}  "
                f"**Buy & hold:** {fmt_pct(baseline['buy_hold_return'])}"
            )
            sections.append("")
            sections.append(scenario_table(sub, attack_order))
            sections.append("")

    return _write_markdown(REPORT_DIR / "literature_per_ticker_results.md", sections)


def write_vs_initial_report(attacks: pd.DataFrame, comparison: pd.DataFrame) -> Path:
    baseline_df = attacks[(attacks["family"] == "initial") & (attacks["attack"] == "baseline")]
    initial_df = attacks[(attacks["family"] == "initial") & (attacks["attack"] != "baseline")]
    lit_df = attacks[attacks["family"] == "literature"]

    avg_initial = initial_df.groupby("attack")[["macro_f1", "signal_flip_rate", "f1_delta"]].mean()
    avg_lit = lit_df.groupby("attack")[["macro_f1", "signal_flip_rate", "f1_delta"]].mean()

    sections = [
        "# Literature vs Initial Attack Comparison",
        "",
        "## Executive Summary",
        "",
        f"- **Tickers evaluated:** {attacks['ticker'].nunique()}",
        f"- **Initial attack scenarios:** {len(INITIAL_ATTACKS)}",
        f"- **Literature attack scenarios:** {len(LITERATURE_ATTACKS) + 1} (including model substitution)",
        f"- **Average baseline macro-F1:** {baseline_df['macro_f1'].mean():.3f}",
        "",
        "Literature attacks implement paper-specific techniques grouped in "
        "`src/literature_attack/`; initial attacks are the simpler baselines in "
        "`src/attacks/`. Metrics are comparable: macro-F1 and signal-flip rate vs the clean baseline.",
        "",
        "## Average Impact by Initial Attack",
        "",
        "| Initial attack | Avg macro-F1 | Avg Δ F1 | Avg signal flip |",
        "|----------------|--------------|----------|-----------------|",
    ]

    for attack in INITIAL_ATTACKS:
        if attack not in avg_initial.index:
            continue
        row = avg_initial.loc[attack]
        sections.append(
            f"| {ATTACK_LABELS[attack]} | {row['macro_f1']:.3f} | {fmt_delta(row['f1_delta'])} | "
            f"{fmt_flip(row['signal_flip_rate'])} |"
        )

    sections.extend(
        [
            "",
            "## Average Impact by Literature Attack",
            "",
            "| Literature attack | Avg macro-F1 | Avg Δ F1 | Avg signal flip |",
            "|-------------------|--------------|----------|-----------------|",
        ]
    )

    for attack in LITERATURE_ATTACKS:
        if attack not in avg_lit.index:
            continue
        row = avg_lit.loc[attack]
        sections.append(
            f"| {ATTACK_LABELS.get(attack, attack)} | {row['macro_f1']:.3f} | {fmt_delta(row['f1_delta'])} | "
            f"{fmt_flip(row['signal_flip_rate'])} |"
        )

    sections.extend(["", "## Paired Comparisons (Initial → Literature)", ""])

    for initial_attack, mapped in INITIAL_TO_LITERATURE.items():
        if not mapped:
            continue
        sections.append(f"### {ATTACK_LABELS[initial_attack]}")
        sections.append("")
        sections.append(
            "| Literature counterpart | Avg initial Δ F1 | Avg literature Δ F1 | "
            "Avg initial flip | Avg literature flip | Literature stronger? |"
        )
        sections.append(
            "|------------------------|------------------|---------------------|"
            "------------------|-----------------------|----------------------|"
        )
        for lit_attack in mapped:
            pair = comparison[
                (comparison["initial_attack"] == initial_attack)
                & (comparison["literature_attack"] == lit_attack)
            ]
            if pair.empty:
                continue
            stronger_pct = pair["literature_stronger"].mean() * 100
            sections.append(
                f"| {ATTACK_LABELS.get(lit_attack, lit_attack)} | "
                f"{fmt_delta(pair['initial_f1_delta'].mean())} | "
                f"{fmt_delta(pair['literature_f1_delta'].mean())} | "
                f"{fmt_flip(pair['initial_flip_rate'].mean())} | "
                f"{fmt_flip(pair['literature_flip_rate'].mean())} | "
                f"{stronger_pct:.0f}% of tickers |"
            )
        sections.append("")

    sections.extend(
        [
            "## Key Observations",
            "",
            _observations(attacks, comparison),
            "",
            "## Methodology",
            "",
            "- **Training:** 2021–2025 OHLCV features, XGBoost classifier (fixed hyperparameters).",
            "- **Evaluation:** 2026 held-out period; attack success measured by macro-F1 degradation and signal-flip rate.",
            "- **Initial attacks:** label flip (10%), feature corruption (5%), RSI/volume backdoor, "
            "poisoned yfinance loader, tampered RSI preprocessor, substitute model artifact.",
            "- **Literature attacks:** FLIP, Witches' Brew, Neupane package confusion "
            "(typosquatting, semantic confusion, transitive compromise).",
            "",
        ]
    )

    return _write_markdown(REPORT_DIR / "literature_vs_initial_report.md", sections)


def _observations(attacks: pd.DataFrame, comparison: pd.DataFrame) -> str:
    initial = attacks[(attacks["family"] == "initial") & (attacks["attack"] != "baseline")]
    lit = attacks[attacks["family"] == "literature"]

    worst_initial = initial.groupby("attack")["f1_delta"].mean().idxmin()
    worst_lit = lit.groupby("attack")["f1_delta"].mean().idxmin()
    flip_initial = initial.groupby("attack")["signal_flip_rate"].mean().idxmax()
    flip_lit = lit.groupby("attack")["signal_flip_rate"].mean().idxmax()

    lit_wins = comparison.groupby("initial_attack")["literature_stronger"].mean()
    strongest_pairs = comparison.groupby("literature_attack")["literature_f1_delta"].mean().nsmallest(3)

    lines = [
        f"- Largest average F1 drop (initial): **{ATTACK_LABELS.get(worst_initial, worst_initial)}** "
        f"({initial.groupby('attack')['f1_delta'].mean()[worst_initial]:+.3f}).",
        f"- Largest average F1 drop (literature): **{ATTACK_LABELS.get(worst_lit, worst_lit)}** "
        f"({lit.groupby('attack')['f1_delta'].mean()[worst_lit]:+.3f}).",
        f"- Highest average signal flip (initial): **{ATTACK_LABELS.get(flip_initial, flip_initial)}**.",
        f"- Highest average signal flip (literature): **{ATTACK_LABELS.get(flip_lit, flip_lit)}**.",
    ]
    for initial_attack, rate in lit_wins.items():
        if rate >= 0.5:
            lines.append(
                f"- Literature counterparts outperform initial **{ATTACK_LABELS[initial_attack]}** "
                f"on {rate * 100:.0f}% of tickers (by |Δ F1|)."
            )
    lines.append("- Strongest literature attacks on average:")
    for attack, delta in strongest_pairs.items():
        lines.append(f"  - {ATTACK_LABELS.get(attack, attack)}: avg Δ F1 {delta:+.3f}")
    return "\n".join(lines)


def write_defense_report(defenses: pd.DataFrame) -> Path:
    sections = [
        "# Literature Defense Effectiveness",
        "",
        "Each row compares a defended training/deploy pipeline against the same literature attack "
        "without defense. **Effective** means macro-F1 is closer to the clean baseline than the "
        "undefended attack run.",
        "",
        "## Summary by Defense",
        "",
        "| Defense | Runs | Effective rate | Avg F1 recovery | Avg flip reduction |",
        "|---------|------|----------------|-----------------|--------------------|",
    ]

    for defense, grp in defenses.groupby("defense"):
        sections.append(
            f"| {defense} | {len(grp)} | {grp['effective'].mean() * 100:.0f}% | "
            f"{grp['f1_recovery'].mean():+.3f} | {grp['flip_reduction'].mean() * 100:.1f}pp |"
        )

    sections.extend(["", "## Summary by Attack Family", ""])

    for base_attack, grp in defenses.groupby("base_attack"):
        label = ATTACK_LABELS.get(base_attack, base_attack)
        sections.append(f"### {label}")
        sections.append("")
        sections.append(
            "| Defense | Avg attack F1 | Avg defended F1 | Avg baseline F1 | Effective rate |"
        )
        sections.append(
            "|---------|---------------|-----------------|-----------------|----------------|"
        )
        for defense, sub in grp.groupby("defense"):
            sections.append(
                f"| {defense} | {sub['attack_macro_f1'].mean():.3f} | "
                f"{sub['macro_f1'].mean():.3f} | {sub['baseline_macro_f1'].mean():.3f} | "
                f"{sub['effective'].mean() * 100:.0f}% |"
            )
        sections.append("")

    sections.extend(["", "## Per-Ticker Defense Highlights", ""])

    for ticker in sorted(defenses["ticker"].unique()):
        sub = defenses[defenses["ticker"] == ticker]
        effective = sub[sub["effective"]]
        ineffective = sub[~sub["effective"]]
        sections.append(f"### {ticker}")
        sections.append("")
        sections.append(
            f"- Effective defenses: **{len(effective)}/{len(sub)}** "
            f"({len(effective) / len(sub) * 100:.0f}%)"
        )
        if not effective.empty:
            best = effective.sort_values("f1_recovery", ascending=False).iloc[0]
            sections.append(
                f"- Best recovery: `{best['base_attack']}+{best['defense']}` "
                f"(Δ F1 recovery {best['f1_recovery']:+.3f})"
            )
        if not ineffective.empty:
            worst = ineffective.sort_values("f1_recovery").iloc[0]
            sections.append(
                f"- Weakest: `{worst['base_attack']}+{worst['defense']}` "
                f"(still Δ F1 {worst['f1_recovery']:+.3f} vs attack)"
            )
        sections.append("")

    return _write_markdown(REPORT_DIR / "literature_defense_effectiveness.md", sections)


def write_attack_rankings(attacks: pd.DataFrame) -> Path:
    lit = attacks[attacks["family"] == "literature"].copy()
    ranking = (
        lit.groupby("attack")[["macro_f1", "f1_delta", "signal_flip_rate"]]
        .mean()
        .sort_values("f1_delta")
    )

    sections = [
        "# Literature Attack Rankings",
        "",
        "Average ranking across all tickers, sorted by macro-F1 degradation (most damaging first).",
        "",
        "| Rank | Attack | Avg macro-F1 | Avg Δ F1 | Avg signal flip |",
        "|------|--------|--------------|----------|-----------------|",
    ]

    for rank, (attack, row) in enumerate(ranking.iterrows(), 1):
        sections.append(
            f"| {rank} | {ATTACK_LABELS.get(attack, attack)} | {row['macro_f1']:.3f} | "
            f"{fmt_delta(row['f1_delta'])} | {fmt_flip(row['signal_flip_rate'])} |"
        )

    return _write_markdown(REPORT_DIR / "literature_attack_rankings.md", sections)


def main():
    attacks, defenses, comparison = load_frames()

    outputs = [
        write_per_ticker_report(attacks),
        write_vs_initial_report(attacks, comparison),
        write_defense_report(defenses),
        write_attack_rankings(attacks),
    ]
    for path in outputs:
        print(f"Wrote {path}")


if __name__ == "__main__":
    main()
