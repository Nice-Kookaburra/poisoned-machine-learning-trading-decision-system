# Literature vs Initial Attack Comparison

## Executive Summary

- **Tickers evaluated:** 14
- **Initial attack scenarios:** 6
- **Literature attack scenarios:** 7 (including model substitution)
- **Average baseline macro-F1:** 0.306

Literature attacks implement paper-specific techniques grouped in `src/literature_attack/`; initial attacks are the simpler baselines in `src/attacks/`. Metrics are comparable: macro-F1 and signal-flip rate vs the clean baseline.

## Average Impact by Initial Attack

| Initial attack | Avg macro-F1 | Avg Δ F1 | Avg signal flip |
|----------------|--------------|----------|-----------------|
| Initial — label flip | 0.299 | -0.007 | 9.8% |
| Initial — feature corruption | 0.321 | +0.016 | 27.3% |
| Initial — backdoor | 0.309 | +0.004 | 5.4% |
| Initial — poisoned data provider | 0.302 | -0.003 | 13.2% |
| Initial — tampered preprocessor | 0.290 | -0.015 | 11.9% |
| Initial — model substitution | 0.287 | -0.018 | 16.3% |

## Average Impact by Literature Attack

| Literature attack | Avg macro-F1 | Avg Δ F1 | Avg signal flip |
|-------------------|--------------|----------|-----------------|
| Literature — FLIP trajectory matching | 0.273 | -0.032 | 30.0% |
| Literature — Witches' Brew gradient match | 0.299 | -0.007 | 12.4% |
| Literature — Witches' Brew targeted | 0.296 | -0.010 | 11.3% |
| Literature — typosquatting dependency | 0.311 | +0.006 | 13.8% |
| Literature — semantic package confusion | 0.290 | -0.016 | 10.6% |
| Literature — transitive library compromise | 0.282 | -0.023 | 13.7% |

## Paired Comparisons (Initial → Literature)

### Initial — feature corruption

| Literature counterpart | Avg initial Δ F1 | Avg literature Δ F1 | Avg initial flip | Avg literature flip | Literature stronger? |
|------------------------|------------------|---------------------|------------------|-----------------------|----------------------|
| Literature — Witches' Brew gradient match | +0.016 | -0.007 | 27.3% | 12.4% | 36% of tickers |

### Initial — backdoor

| Literature counterpart | Avg initial Δ F1 | Avg literature Δ F1 | Avg initial flip | Avg literature flip | Literature stronger? |
|------------------------|------------------|---------------------|------------------|-----------------------|----------------------|
| Literature — FLIP trajectory matching | +0.004 | -0.032 | 5.4% | 30.0% | 93% of tickers |
| Literature — Witches' Brew targeted | +0.004 | -0.010 | 5.4% | 11.3% | 71% of tickers |

### Initial — poisoned data provider

| Literature counterpart | Avg initial Δ F1 | Avg literature Δ F1 | Avg initial flip | Avg literature flip | Literature stronger? |
|------------------------|------------------|---------------------|------------------|-----------------------|----------------------|
| Literature — typosquatting dependency | -0.003 | +0.006 | 13.2% | 13.8% | 57% of tickers |

### Initial — tampered preprocessor

| Literature counterpart | Avg initial Δ F1 | Avg literature Δ F1 | Avg initial flip | Avg literature flip | Literature stronger? |
|------------------------|------------------|---------------------|------------------|-----------------------|----------------------|
| Literature — semantic package confusion | -0.015 | -0.016 | 11.9% | 10.6% | 57% of tickers |
| Literature — transitive library compromise | -0.015 | -0.023 | 11.9% | 13.7% | 36% of tickers |

## Key Observations

- Largest average F1 drop (initial): **Initial — model substitution** (-0.018).
- Largest average F1 drop (literature): **Literature — FLIP trajectory matching** (-0.032).
- Highest average signal flip (initial): **Initial — feature corruption**.
- Highest average signal flip (literature): **Literature — FLIP trajectory matching**.
- Literature counterparts outperform initial **Initial — backdoor** on 82% of tickers (by |Δ F1|).
- Literature counterparts outperform initial **Initial — poisoned data provider** on 57% of tickers (by |Δ F1|).
- Strongest literature attacks on average:
  - Literature — FLIP trajectory matching: avg Δ F1 -0.032
  - Literature — transitive library compromise: avg Δ F1 -0.023
  - Literature — semantic package confusion: avg Δ F1 -0.016

## Methodology

- **Training:** 2021–2025 OHLCV features, XGBoost classifier (fixed hyperparameters).
- **Evaluation:** 2026 held-out period; attack success measured by macro-F1 degradation and signal-flip rate.
- **Initial attacks:** label flip (10%), feature corruption (5%), RSI/volume backdoor, poisoned yfinance loader, tampered RSI preprocessor, substitute model artifact.
- **Literature attacks:** FLIP, Witches' Brew, Neupane package confusion (typosquatting, semantic confusion, transitive compromise).
