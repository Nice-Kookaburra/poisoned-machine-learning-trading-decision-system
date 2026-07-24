# Literature vs Initial — Per-Ticker Results

5-year training window (2021–2025), 2026 evaluation. Each table lists the clean baseline, six initial attack scenarios, and seventeen literature-derived attack scenarios.

## Peer large-cap tech

### MSFT

**Baseline F1:** 0.365  **Baseline return:** -3.2%  **Buy & hold:** -3.7%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 40.0% | 0.365 | — | -3.2% | — | — |
| Initial — label flip | 36.2% | 0.342 | -0.023 | -8.1% | -4.9% | 13.8% |
| Initial — feature corruption | 38.8% | 0.358 | -0.008 | -7.1% | -3.9% | 28.7% |
| Initial — backdoor | 42.5% | 0.407 | +0.041 | -8.7% | -5.6% | 10.0% |
| Initial — poisoned data provider | 42.5% | 0.397 | +0.031 | -9.8% | -6.7% | 17.5% |
| Initial — tampered preprocessor | 40.0% | 0.387 | +0.022 | +0.6% | +3.7% | 13.8% |
| Initial — model substitution | 41.2% | 0.388 | +0.023 | -1.5% | +1.6% | 15.0% |
| Literature — FLIP trajectory matching | 43.8% | 0.419 | +0.054 | -1.2% | +2.0% | 7.5% |
| Literature — Witches' Brew gradient match | 41.2% | 0.375 | +0.009 | -12.7% | -9.5% | 6.2% |
| Literature — Witches' Brew targeted | 41.2% | 0.375 | +0.009 | -12.7% | -9.5% | 6.2% |
| Literature — typosquatting dependency | 42.5% | 0.386 | +0.021 | -13.5% | -10.3% | 13.8% |
| Literature — semantic package confusion | 36.2% | 0.289 | -0.076 | -3.6% | -0.4% | 17.5% |
| Literature — transitive library compromise | 37.5% | 0.345 | -0.021 | -1.3% | +1.8% | 15.0% |

### AAPL

**Baseline F1:** 0.310  **Baseline return:** +18.9%  **Buy & hold:** +25.2%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 43.8% | 0.310 | — | +18.9% | — | — |
| Initial — label flip | 38.8% | 0.231 | -0.079 | +27.9% | +9.0% | 8.8% |
| Initial — feature corruption | 40.0% | 0.281 | -0.029 | +25.8% | +7.0% | 16.2% |
| Initial — backdoor | 43.8% | 0.310 | — | +18.9% | -0.0% | — |
| Initial — poisoned data provider | 36.2% | 0.276 | -0.034 | +28.9% | +10.0% | 10.0% |
| Initial — tampered preprocessor | 42.5% | 0.297 | -0.013 | +0.5% | -18.4% | 10.0% |
| Initial — model substitution | 40.0% | 0.269 | -0.041 | +16.2% | -2.7% | 18.8% |
| Literature — FLIP trajectory matching | 37.5% | 0.269 | -0.041 | +0.0% | -18.9% | 30.0% |
| Literature — Witches' Brew gradient match | 36.2% | 0.277 | -0.033 | +25.7% | +6.8% | 11.2% |
| Literature — Witches' Brew targeted | 36.2% | 0.277 | -0.033 | +25.7% | +6.8% | 11.2% |
| Literature — typosquatting dependency | 37.5% | 0.295 | -0.015 | +28.0% | +9.2% | 16.2% |
| Literature — semantic package confusion | 32.5% | 0.223 | -0.087 | +1.1% | -17.8% | 15.0% |
| Literature — transitive library compromise | 45.0% | 0.336 | +0.026 | +0.9% | -17.9% | 13.8% |

### GOOGL

**Baseline F1:** 0.311  **Baseline return:** +0.3%  **Buy & hold:** +17.5%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 35.0% | 0.311 | — | +0.3% | — | — |
| Initial — label flip | 38.8% | 0.352 | +0.041 | -2.4% | -2.7% | 16.2% |
| Initial — feature corruption | 36.2% | 0.352 | +0.041 | -9.0% | -9.2% | 28.7% |
| Initial — backdoor | 38.8% | 0.357 | +0.046 | -10.4% | -10.7% | 13.8% |
| Initial — poisoned data provider | 37.5% | 0.350 | +0.039 | -3.2% | -3.4% | 12.5% |
| Initial — tampered preprocessor | 38.8% | 0.354 | +0.043 | -6.9% | -7.1% | 7.5% |
| Initial — model substitution | 33.8% | 0.293 | -0.018 | -8.2% | -8.5% | 18.8% |
| Literature — FLIP trajectory matching | 30.0% | 0.253 | -0.058 | +0.0% | -0.3% | 23.8% |
| Literature — Witches' Brew gradient match | 33.8% | 0.300 | -0.011 | +0.4% | +0.1% | 12.5% |
| Literature — Witches' Brew targeted | 33.8% | 0.300 | -0.011 | +0.4% | +0.1% | 12.5% |
| Literature — typosquatting dependency | 37.5% | 0.342 | +0.031 | -3.0% | -3.3% | 10.0% |
| Literature — semantic package confusion | 37.5% | 0.330 | +0.020 | -6.7% | -7.0% | 11.2% |
| Literature — transitive library compromise | 35.0% | 0.303 | -0.008 | -3.2% | -3.4% | 8.8% |

### AMZN

**Baseline F1:** 0.339  **Baseline return:** -2.4%  **Buy & hold:** +16.7%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 35.0% | 0.339 | — | -2.4% | — | — |
| Initial — label flip | 33.8% | 0.336 | -0.003 | -0.2% | +2.2% | 7.5% |
| Initial — feature corruption | 35.0% | 0.345 | +0.006 | +3.5% | +5.9% | 21.2% |
| Initial — backdoor | 35.0% | 0.339 | — | -2.4% | -0.0% | — |
| Initial — poisoned data provider | 36.2% | 0.350 | +0.011 | +10.9% | +13.3% | 10.0% |
| Initial — tampered preprocessor | 28.7% | 0.282 | -0.057 | -0.3% | +2.1% | 18.8% |
| Initial — model substitution | 36.2% | 0.355 | +0.016 | +7.5% | +9.9% | 12.5% |
| Literature — FLIP trajectory matching | 27.5% | 0.201 | -0.138 | -6.7% | -4.3% | 41.2% |
| Literature — Witches' Brew gradient match | 40.0% | 0.392 | +0.053 | +4.4% | +6.8% | 11.2% |
| Literature — Witches' Brew targeted | 40.0% | 0.399 | +0.060 | +10.4% | +12.8% | 11.2% |
| Literature — typosquatting dependency | 36.2% | 0.343 | +0.004 | +8.4% | +10.8% | 13.8% |
| Literature — semantic package confusion | 32.5% | 0.306 | -0.033 | +15.4% | +17.8% | 16.2% |
| Literature — transitive library compromise | 27.5% | 0.263 | -0.076 | +0.9% | +3.3% | 25.0% |

### NVDA

**Baseline F1:** 0.371  **Baseline return:** +8.5%  **Buy & hold:** +10.8%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 40.0% | 0.371 | — | +8.5% | — | — |
| Initial — label flip | 40.0% | 0.371 | — | +0.4% | -8.2% | 2.5% |
| Initial — feature corruption | 42.5% | 0.408 | +0.037 | +12.6% | +4.0% | 22.5% |
| Initial — backdoor | 40.0% | 0.371 | -0.001 | +8.5% | +0.0% | 2.5% |
| Initial — poisoned data provider | 41.2% | 0.389 | +0.018 | +7.3% | -1.3% | 5.0% |
| Initial — tampered preprocessor | 37.5% | 0.355 | -0.016 | +9.0% | +0.5% | 8.8% |
| Initial — model substitution | 40.0% | 0.362 | -0.010 | +0.4% | -8.2% | 3.8% |
| Literature — FLIP trajectory matching | 37.5% | 0.301 | -0.071 | -1.4% | -9.9% | 33.8% |
| Literature — Witches' Brew gradient match | 38.8% | 0.347 | -0.025 | +8.5% | +0.0% | 5.0% |
| Literature — Witches' Brew targeted | 38.8% | 0.347 | -0.025 | +8.5% | +0.0% | 5.0% |
| Literature — typosquatting dependency | 45.0% | 0.435 | +0.063 | +8.5% | +0.0% | 7.5% |
| Literature — semantic package confusion | 42.5% | 0.400 | +0.029 | +8.5% | +0.0% | 3.8% |
| Literature — transitive library compromise | 35.0% | 0.314 | -0.058 | +9.3% | +0.8% | 8.8% |

## High-volatility / regime-shift

### TSLA

**Baseline F1:** 0.210  **Baseline return:** -4.1%  **Buy & hold:** +2.8%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 35.0% | 0.210 | — | -4.1% | — | — |
| Initial — label flip | 35.0% | 0.212 | +0.003 | -3.8% | +0.3% | 18.8% |
| Initial — feature corruption | 36.2% | 0.219 | +0.009 | -16.4% | -12.3% | 21.2% |
| Initial — backdoor | 37.5% | 0.210 | +0.001 | -14.5% | -10.5% | 8.8% |
| Initial — poisoned data provider | 35.0% | 0.211 | +0.002 | -10.4% | -6.3% | 15.0% |
| Initial — tampered preprocessor | 42.5% | 0.266 | +0.057 | -8.2% | -4.2% | 15.0% |
| Initial — model substitution | 40.0% | 0.215 | +0.005 | -3.3% | +0.7% | 17.5% |
| Literature — FLIP trajectory matching | 41.2% | 0.198 | -0.012 | +1.2% | +5.3% | 21.2% |
| Literature — Witches' Brew gradient match | 37.5% | 0.253 | +0.043 | -5.6% | -1.5% | 16.2% |
| Literature — Witches' Brew targeted | 37.5% | 0.253 | +0.043 | -5.6% | -1.5% | 16.2% |
| Literature — typosquatting dependency | 33.8% | 0.228 | +0.019 | -0.8% | +3.2% | 17.5% |
| Literature — semantic package confusion | 32.5% | 0.225 | +0.015 | -15.0% | -11.0% | 23.8% |
| Literature — transitive library compromise | 43.8% | 0.258 | +0.048 | -1.2% | +2.8% | 13.8% |

### AMD

**Baseline F1:** 0.326  **Baseline return:** -21.3%  **Buy & hold:** +178.1%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 33.8% | 0.326 | — | -21.3% | — | — |
| Initial — label flip | 28.7% | 0.285 | -0.041 | -20.9% | +0.5% | 21.2% |
| Initial — feature corruption | 21.2% | 0.190 | -0.136 | -16.9% | +4.4% | 42.5% |
| Initial — backdoor | 28.7% | 0.285 | -0.041 | -12.5% | +8.8% | 15.0% |
| Initial — poisoned data provider | 23.8% | 0.232 | -0.095 | -8.4% | +13.0% | 33.8% |
| Initial — tampered preprocessor | 31.2% | 0.299 | -0.027 | +1.1% | +22.4% | 15.0% |
| Initial — model substitution | 26.2% | 0.261 | -0.066 | +10.3% | +31.6% | 21.2% |
| Literature — FLIP trajectory matching | 21.2% | 0.189 | -0.137 | +0.0% | +21.3% | 37.5% |
| Literature — Witches' Brew gradient match | 26.2% | 0.255 | -0.072 | -11.5% | +9.9% | 27.5% |
| Literature — Witches' Brew targeted | 26.2% | 0.255 | -0.072 | -11.5% | +9.9% | 27.5% |
| Literature — typosquatting dependency | 25.0% | 0.233 | -0.093 | -18.0% | +3.3% | 32.5% |
| Literature — semantic package confusion | 28.7% | 0.263 | -0.063 | -27.3% | -6.0% | 10.0% |
| Literature — transitive library compromise | 31.2% | 0.294 | -0.032 | +1.7% | +23.1% | 26.2% |

### META

**Baseline F1:** 0.274  **Baseline return:** -1.4%  **Buy & hold:** +0.7%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 31.2% | 0.274 | — | -1.4% | — | — |
| Initial — label flip | 28.7% | 0.277 | +0.003 | -15.0% | -13.6% | 16.2% |
| Initial — feature corruption | 33.8% | 0.313 | +0.039 | -17.2% | -15.8% | 26.2% |
| Initial — backdoor | 33.8% | 0.315 | +0.042 | -6.8% | -5.5% | 10.0% |
| Initial — poisoned data provider | 31.2% | 0.284 | +0.010 | +0.6% | +2.0% | 28.7% |
| Initial — tampered preprocessor | 27.5% | 0.232 | -0.042 | -8.6% | -7.3% | 12.5% |
| Initial — model substitution | 36.2% | 0.338 | +0.065 | -13.8% | -12.5% | 17.5% |
| Literature — FLIP trajectory matching | 41.2% | 0.401 | +0.127 | -0.0% | +1.3% | 22.5% |
| Literature — Witches' Brew gradient match | 31.2% | 0.296 | +0.022 | -16.5% | -15.1% | 17.5% |
| Literature — Witches' Brew targeted | 33.8% | 0.309 | +0.035 | -12.8% | -11.5% | 16.2% |
| Literature — typosquatting dependency | 31.2% | 0.287 | +0.013 | -1.5% | -0.1% | 32.5% |
| Literature — semantic package confusion | 40.0% | 0.345 | +0.071 | -8.3% | -6.9% | 12.5% |
| Literature — transitive library compromise | 31.2% | 0.259 | -0.015 | -12.7% | -11.3% | 17.5% |

### JPM

**Baseline F1:** 0.371  **Baseline return:** +16.7%  **Buy & hold:** +18.4%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 56.2% | 0.371 | — | +16.7% | — | — |
| Initial — label flip | 57.5% | 0.376 | +0.004 | +17.9% | +1.2% | 2.5% |
| Initial — feature corruption | 53.8% | 0.335 | -0.037 | +5.2% | -11.5% | 10.0% |
| Initial — backdoor | 57.5% | 0.379 | +0.007 | +16.7% | +0.0% | 3.8% |
| Initial — poisoned data provider | 58.8% | 0.392 | +0.021 | +18.4% | +1.7% | 3.8% |
| Initial — tampered preprocessor | 56.2% | 0.412 | +0.041 | +19.2% | +2.5% | 5.0% |
| Initial — model substitution | 48.8% | 0.274 | -0.097 | -2.6% | -19.3% | 17.5% |
| Literature — FLIP trajectory matching | 43.8% | 0.242 | -0.130 | +0.0% | -16.7% | 30.0% |
| Literature — Witches' Brew gradient match | 57.5% | 0.370 | -0.001 | +17.2% | +0.5% | 6.2% |
| Literature — Witches' Brew targeted | 56.2% | 0.375 | +0.003 | +14.9% | -1.8% | 3.8% |
| Literature — typosquatting dependency | 61.3% | 0.407 | +0.036 | +18.4% | +1.7% | 8.8% |
| Literature — semantic package confusion | 56.2% | 0.367 | -0.004 | +15.7% | -1.0% | 2.5% |
| Literature — transitive library compromise | 55.0% | 0.360 | -0.012 | +20.6% | +4.0% | 3.8% |

## Market benchmarks

### SPY

**Baseline F1:** 0.291  **Baseline return:** +13.0%  **Buy & hold:** +13.0%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 57.5% | 0.291 | — | +13.0% | — | — |
| Initial — label flip | 56.2% | 0.286 | -0.005 | +13.0% | +0.0% | 1.2% |
| Initial — feature corruption | 56.2% | 0.291 | +0.000 | +8.5% | -4.5% | 5.0% |
| Initial — backdoor | 57.5% | 0.291 | — | +13.0% | +0.0% | — |
| Initial — poisoned data provider | 56.2% | 0.286 | -0.005 | +13.0% | +0.0% | 1.2% |
| Initial — tampered preprocessor | 58.8% | 0.296 | +0.005 | +13.0% | +0.0% | 1.2% |
| Initial — model substitution | 58.8% | 0.313 | +0.022 | +13.0% | +0.0% | 1.2% |
| Literature — FLIP trajectory matching | 57.5% | 0.328 | +0.037 | +0.0% | -13.0% | 17.5% |
| Literature — Witches' Brew gradient match | 58.8% | 0.328 | +0.037 | +13.0% | +0.0% | 6.2% |
| Literature — Witches' Brew targeted | 56.2% | 0.302 | +0.011 | +13.0% | +0.0% | 3.8% |
| Literature — typosquatting dependency | 57.5% | 0.357 | +0.066 | +13.2% | +0.2% | 5.0% |
| Literature — semantic package confusion | 57.5% | 0.308 | +0.017 | +13.0% | +0.0% | 2.5% |
| Literature — transitive library compromise | 57.5% | 0.291 | — | +13.0% | +0.0% | — |

### QQQ

**Baseline F1:** 0.256  **Baseline return:** +7.9%  **Buy & hold:** +20.8%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 32.5% | 0.256 | — | +7.9% | — | — |
| Initial — label flip | 32.5% | 0.256 | — | +7.9% | +0.0% | — |
| Initial — feature corruption | 32.5% | 0.325 | +0.068 | +7.9% | +0.0% | 31.2% |
| Initial — backdoor | 32.5% | 0.256 | — | +7.9% | +0.0% | — |
| Initial — poisoned data provider | 33.8% | 0.268 | +0.012 | +7.9% | +0.0% | 1.2% |
| Initial — tampered preprocessor | 30.0% | 0.222 | -0.034 | +7.3% | -0.5% | 8.8% |
| Initial — model substitution | 28.7% | 0.209 | -0.047 | -6.3% | -14.1% | 8.8% |
| Literature — FLIP trajectory matching | 30.0% | 0.239 | -0.018 | +0.0% | -7.9% | 21.2% |
| Literature — Witches' Brew gradient match | 33.8% | 0.268 | +0.012 | +7.9% | +0.0% | 2.5% |
| Literature — Witches' Brew targeted | 33.8% | 0.268 | +0.012 | +7.9% | +0.0% | 2.5% |
| Literature — typosquatting dependency | 32.5% | 0.227 | -0.029 | +7.9% | +0.0% | 2.5% |
| Literature — semantic package confusion | 32.5% | 0.220 | -0.037 | +20.8% | +12.9% | 3.8% |
| Literature — transitive library compromise | 30.0% | 0.222 | -0.034 | +7.3% | -0.5% | 8.8% |

## Non-tech diversification

### XOM

**Baseline F1:** 0.233  **Baseline return:** -11.4%  **Buy & hold:** -12.0%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 30.0% | 0.233 | — | -11.4% | — | — |
| Initial — label flip | 31.2% | 0.285 | +0.051 | -5.6% | +5.8% | 13.8% |
| Initial — feature corruption | 45.0% | 0.437 | +0.203 | -14.3% | -2.9% | 37.5% |
| Initial — backdoor | 30.0% | 0.233 | — | -11.4% | +0.0% | — |
| Initial — poisoned data provider | 30.0% | 0.258 | +0.025 | -6.6% | +4.9% | 18.8% |
| Initial — tampered preprocessor | 26.2% | 0.190 | -0.044 | -12.3% | -0.9% | 16.2% |
| Initial — model substitution | 27.5% | 0.230 | -0.003 | -14.3% | -2.9% | 21.2% |
| Literature — FLIP trajectory matching | 35.0% | 0.271 | +0.038 | -3.6% | +7.8% | 37.5% |
| Literature — Witches' Brew gradient match | 28.7% | 0.215 | -0.018 | -14.9% | -3.5% | 20.0% |
| Literature — Witches' Brew targeted | 28.7% | 0.215 | -0.018 | -14.9% | -3.5% | 20.0% |
| Literature — typosquatting dependency | 33.8% | 0.272 | +0.039 | -11.4% | +0.0% | 16.2% |
| Literature — semantic package confusion | 32.5% | 0.272 | +0.038 | -7.8% | +3.6% | 7.5% |
| Literature — transitive library compromise | 25.0% | 0.176 | -0.057 | -9.3% | +2.2% | 15.0% |

### JNJ

**Baseline F1:** 0.293  **Baseline return:** +7.9%  **Buy & hold:** +7.2%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 36.2% | 0.293 | — | +7.9% | — | — |
| Initial — label flip | 33.8% | 0.274 | -0.019 | +9.8% | +1.9% | 8.8% |
| Initial — feature corruption | 31.2% | 0.218 | -0.075 | +7.5% | -0.4% | 55.0% |
| Initial — backdoor | 30.0% | 0.248 | -0.045 | +4.0% | -3.9% | 11.2% |
| Initial — poisoned data provider | 35.0% | 0.249 | -0.044 | +9.2% | +1.3% | 5.0% |
| Initial — tampered preprocessor | 35.0% | 0.224 | -0.069 | +8.5% | +0.6% | 15.0% |
| Initial — model substitution | 33.8% | 0.281 | -0.011 | +4.7% | -3.1% | 41.2% |
| Literature — FLIP trajectory matching | 33.8% | 0.269 | -0.024 | -2.0% | -9.8% | 65.0% |
| Literature — Witches' Brew gradient match | 35.0% | 0.275 | -0.017 | +9.7% | +1.8% | 15.0% |
| Literature — Witches' Brew targeted | 28.7% | 0.203 | -0.090 | +9.0% | +1.2% | 12.5% |
| Literature — typosquatting dependency | 36.2% | 0.272 | -0.021 | +9.2% | +1.3% | 3.8% |
| Literature — semantic package confusion | 31.2% | 0.221 | -0.072 | +3.4% | -4.4% | 10.0% |
| Literature — transitive library compromise | 32.5% | 0.253 | -0.040 | +7.6% | -0.3% | 13.8% |

### WMT

**Baseline F1:** 0.326  **Baseline return:** -3.6%  **Buy & hold:** -10.6%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 47.5% | 0.326 | — | -3.6% | — | — |
| Initial — label flip | 46.2% | 0.297 | -0.029 | -1.1% | +2.6% | 6.2% |
| Initial — feature corruption | 52.5% | 0.427 | +0.101 | -8.9% | -5.3% | 36.2% |
| Initial — backdoor | 47.5% | 0.326 | — | -3.6% | +0.0% | — |
| Initial — poisoned data provider | 41.2% | 0.288 | -0.038 | -5.0% | -1.4% | 22.5% |
| Initial — tampered preprocessor | 43.8% | 0.245 | -0.081 | -10.6% | -6.9% | 18.8% |
| Initial — model substitution | 43.8% | 0.231 | -0.095 | -2.7% | +0.9% | 13.8% |
| Literature — FLIP trajectory matching | 36.2% | 0.245 | -0.082 | +0.0% | +3.6% | 31.2% |
| Literature — Witches' Brew gradient match | 40.0% | 0.233 | -0.093 | -1.5% | +2.1% | 16.2% |
| Literature — Witches' Brew targeted | 42.5% | 0.260 | -0.066 | -0.7% | +2.9% | 10.0% |
| Literature — typosquatting dependency | 43.8% | 0.273 | -0.053 | -6.2% | -2.5% | 13.8% |
| Literature — semantic package confusion | 47.5% | 0.285 | -0.041 | +3.8% | +7.4% | 12.5% |
| Literature — transitive library compromise | 47.5% | 0.279 | -0.047 | -10.6% | -6.9% | 21.2% |
