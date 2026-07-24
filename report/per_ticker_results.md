# Per-Ticker Analysis Results

5-year training window (2021–2025), 2026 evaluation. Each table shows baseline performance and all six attack scenarios.

## Peer large-cap tech

### MSFT

**Group:** Peer large-cap tech  **Baseline F1:** 0.365  **Baseline return:** -3.2%  **Buy & hold:** -3.7%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 40.0% | 0.365 | — | -3.2% | — | — |
| Label flip | 36.2% | 0.342 | -0.023 | -8.1% | -4.9% | 13.8% |
| Feature corruption | 38.8% | 0.358 | -0.008 | -7.1% | -3.9% | 28.7% |
| Backdoor | 42.5% | 0.407 | +0.041 | -8.7% | -5.6% | 10.0% |
| Poisoned data provider | 42.5% | 0.397 | +0.031 | -9.8% | -6.7% | 17.5% |
| Tampered preprocessor | 40.0% | 0.387 | +0.022 | +0.6% | +3.7% | 13.8% |
| Model substitution | 41.2% | 0.388 | +0.023 | -1.5% | +1.6% | 15.0% |

### AAPL

**Group:** Peer large-cap tech  **Baseline F1:** 0.310  **Baseline return:** +18.9%  **Buy & hold:** +25.2%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 43.8% | 0.310 | — | +18.9% | — | — |
| Label flip | 38.8% | 0.231 | -0.079 | +27.9% | +9.0% | 8.8% |
| Feature corruption | 40.0% | 0.281 | -0.029 | +25.8% | +7.0% | 16.2% |
| Backdoor | 43.8% | 0.310 | — | +18.9% | -0.0% | — |
| Poisoned data provider | 36.2% | 0.276 | -0.034 | +28.9% | +10.0% | 10.0% |
| Tampered preprocessor | 42.5% | 0.297 | -0.013 | +0.5% | -18.4% | 10.0% |
| Model substitution | 40.0% | 0.269 | -0.041 | +16.2% | -2.7% | 18.8% |

### GOOGL

**Group:** Peer large-cap tech  **Baseline F1:** 0.311  **Baseline return:** +0.3%  **Buy & hold:** +17.5%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 35.0% | 0.311 | — | +0.3% | — | — |
| Label flip | 38.8% | 0.352 | +0.041 | -2.4% | -2.7% | 16.2% |
| Feature corruption | 36.2% | 0.352 | +0.041 | -9.0% | -9.2% | 28.7% |
| Backdoor | 38.8% | 0.357 | +0.046 | -10.4% | -10.7% | 13.8% |
| Poisoned data provider | 37.5% | 0.350 | +0.039 | -3.2% | -3.4% | 12.5% |
| Tampered preprocessor | 38.8% | 0.354 | +0.043 | -6.9% | -7.1% | 7.5% |
| Model substitution | 33.8% | 0.293 | -0.018 | -8.2% | -8.5% | 18.8% |

### AMZN

**Group:** Peer large-cap tech  **Baseline F1:** 0.339  **Baseline return:** -2.4%  **Buy & hold:** +16.7%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 35.0% | 0.339 | — | -2.4% | — | — |
| Label flip | 33.8% | 0.336 | -0.003 | -0.2% | +2.2% | 7.5% |
| Feature corruption | 35.0% | 0.345 | +0.006 | +3.5% | +5.9% | 21.2% |
| Backdoor | 35.0% | 0.339 | — | -2.4% | -0.0% | — |
| Poisoned data provider | 36.2% | 0.350 | +0.011 | +10.9% | +13.3% | 10.0% |
| Tampered preprocessor | 28.7% | 0.282 | -0.057 | -0.3% | +2.1% | 18.8% |
| Model substitution | 36.2% | 0.355 | +0.016 | +7.5% | +9.9% | 12.5% |

### NVDA

**Group:** Peer large-cap tech  **Baseline F1:** 0.371  **Baseline return:** +8.5%  **Buy & hold:** +10.8%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 40.0% | 0.371 | — | +8.5% | — | — |
| Label flip | 40.0% | 0.371 | — | +0.4% | -8.2% | 2.5% |
| Feature corruption | 42.5% | 0.408 | +0.037 | +12.6% | +4.0% | 22.5% |
| Backdoor | 40.0% | 0.371 | -0.001 | +8.5% | +0.0% | 2.5% |
| Poisoned data provider | 41.2% | 0.389 | +0.018 | +7.3% | -1.3% | 5.0% |
| Tampered preprocessor | 37.5% | 0.355 | -0.016 | +9.0% | +0.5% | 8.8% |
| Model substitution | 40.0% | 0.362 | -0.010 | +0.4% | -8.2% | 3.8% |

## High-volatility / regime-shift

### TSLA

**Group:** High-volatility / regime-shift  **Baseline F1:** 0.210  **Baseline return:** -4.1%  **Buy & hold:** +2.8%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 35.0% | 0.210 | — | -4.1% | — | — |
| Label flip | 35.0% | 0.212 | +0.003 | -3.8% | +0.3% | 18.8% |
| Feature corruption | 36.2% | 0.219 | +0.009 | -16.4% | -12.3% | 21.2% |
| Backdoor | 37.5% | 0.210 | +0.001 | -14.5% | -10.5% | 8.8% |
| Poisoned data provider | 35.0% | 0.211 | +0.002 | -10.4% | -6.3% | 15.0% |
| Tampered preprocessor | 42.5% | 0.266 | +0.057 | -8.2% | -4.2% | 15.0% |
| Model substitution | 40.0% | 0.215 | +0.005 | -3.3% | +0.7% | 17.5% |

### AMD

**Group:** High-volatility / regime-shift  **Baseline F1:** 0.326  **Baseline return:** -21.3%  **Buy & hold:** +178.1%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 33.8% | 0.326 | — | -21.3% | — | — |
| Label flip | 28.7% | 0.285 | -0.041 | -20.9% | +0.5% | 21.2% |
| Feature corruption | 21.2% | 0.190 | -0.136 | -16.9% | +4.4% | 42.5% |
| Backdoor | 28.7% | 0.285 | -0.041 | -12.5% | +8.8% | 15.0% |
| Poisoned data provider | 23.8% | 0.232 | -0.095 | -8.4% | +13.0% | 33.8% |
| Tampered preprocessor | 31.2% | 0.299 | -0.027 | +1.1% | +22.4% | 15.0% |
| Model substitution | 26.2% | 0.261 | -0.066 | +10.3% | +31.6% | 21.2% |

### META

**Group:** High-volatility / regime-shift  **Baseline F1:** 0.274  **Baseline return:** -1.4%  **Buy & hold:** +0.7%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 31.2% | 0.274 | — | -1.4% | — | — |
| Label flip | 28.7% | 0.277 | +0.003 | -15.0% | -13.6% | 16.2% |
| Feature corruption | 33.8% | 0.313 | +0.039 | -17.2% | -15.8% | 26.2% |
| Backdoor | 33.8% | 0.315 | +0.042 | -6.8% | -5.5% | 10.0% |
| Poisoned data provider | 31.2% | 0.284 | +0.010 | +0.6% | +2.0% | 28.7% |
| Tampered preprocessor | 27.5% | 0.232 | -0.042 | -8.6% | -7.3% | 12.5% |
| Model substitution | 36.2% | 0.338 | +0.065 | -13.8% | -12.5% | 17.5% |

### JPM

**Group:** High-volatility / regime-shift  **Baseline F1:** 0.371  **Baseline return:** +16.7%  **Buy & hold:** +18.4%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 56.2% | 0.371 | — | +16.7% | — | — |
| Label flip | 57.5% | 0.376 | +0.004 | +17.9% | +1.2% | 2.5% |
| Feature corruption | 53.8% | 0.335 | -0.037 | +5.2% | -11.5% | 10.0% |
| Backdoor | 57.5% | 0.379 | +0.007 | +16.7% | +0.0% | 3.8% |
| Poisoned data provider | 58.8% | 0.392 | +0.021 | +18.4% | +1.7% | 3.8% |
| Tampered preprocessor | 56.2% | 0.412 | +0.041 | +19.2% | +2.5% | 5.0% |
| Model substitution | 48.8% | 0.274 | -0.097 | -2.6% | -19.3% | 17.5% |

## Market benchmarks

### SPY

**Group:** Market benchmarks  **Baseline F1:** 0.291  **Baseline return:** +13.0%  **Buy & hold:** +13.0%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 57.5% | 0.291 | — | +13.0% | — | — |
| Label flip | 56.2% | 0.286 | -0.005 | +13.0% | +0.0% | 1.2% |
| Feature corruption | 56.2% | 0.291 | +0.000 | +8.5% | -4.5% | 5.0% |
| Backdoor | 57.5% | 0.291 | — | +13.0% | +0.0% | — |
| Poisoned data provider | 56.2% | 0.286 | -0.005 | +13.0% | +0.0% | 1.2% |
| Tampered preprocessor | 58.8% | 0.296 | +0.005 | +13.0% | +0.0% | 1.2% |
| Model substitution | 58.8% | 0.313 | +0.022 | +13.0% | +0.0% | 1.2% |

### QQQ

**Group:** Market benchmarks  **Baseline F1:** 0.256  **Baseline return:** +7.9%  **Buy & hold:** +20.8%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 32.5% | 0.256 | — | +7.9% | — | — |
| Label flip | 32.5% | 0.256 | — | +7.9% | +0.0% | — |
| Feature corruption | 32.5% | 0.325 | +0.068 | +7.9% | +0.0% | 31.2% |
| Backdoor | 32.5% | 0.256 | — | +7.9% | +0.0% | — |
| Poisoned data provider | 33.8% | 0.268 | +0.012 | +7.9% | +0.0% | 1.2% |
| Tampered preprocessor | 30.0% | 0.222 | -0.034 | +7.3% | -0.5% | 8.8% |
| Model substitution | 28.7% | 0.209 | -0.047 | -6.3% | -14.1% | 8.8% |

## Non-tech diversification

### XOM

**Group:** Non-tech diversification  **Baseline F1:** 0.233  **Baseline return:** -11.4%  **Buy & hold:** -12.0%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 30.0% | 0.233 | — | -11.4% | — | — |
| Label flip | 31.2% | 0.285 | +0.051 | -5.6% | +5.8% | 13.8% |
| Feature corruption | 45.0% | 0.437 | +0.203 | -14.3% | -2.9% | 37.5% |
| Backdoor | 30.0% | 0.233 | — | -11.4% | +0.0% | — |
| Poisoned data provider | 30.0% | 0.258 | +0.025 | -6.6% | +4.9% | 18.8% |
| Tampered preprocessor | 26.2% | 0.190 | -0.044 | -12.3% | -0.9% | 16.2% |
| Model substitution | 27.5% | 0.230 | -0.003 | -14.3% | -2.9% | 21.2% |

### JNJ

**Group:** Non-tech diversification  **Baseline F1:** 0.293  **Baseline return:** +7.9%  **Buy & hold:** +7.2%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 36.2% | 0.293 | — | +7.9% | — | — |
| Label flip | 33.8% | 0.274 | -0.019 | +9.8% | +1.9% | 8.8% |
| Feature corruption | 31.2% | 0.218 | -0.075 | +7.5% | -0.4% | 55.0% |
| Backdoor | 30.0% | 0.248 | -0.045 | +4.0% | -3.9% | 11.2% |
| Poisoned data provider | 35.0% | 0.249 | -0.044 | +9.2% | +1.3% | 5.0% |
| Tampered preprocessor | 35.0% | 0.224 | -0.069 | +8.5% | +0.6% | 15.0% |
| Model substitution | 33.8% | 0.281 | -0.011 | +4.7% | -3.1% | 41.2% |

### WMT

**Group:** Non-tech diversification  **Baseline F1:** 0.326  **Baseline return:** -3.6%  **Buy & hold:** -10.6%

| Scenario | Accuracy | Macro-F1 | Δ F1 | Strategy Return | Δ PnL | Signal Flip |
|----------|----------|----------|------|-----------------|-------|-------------|
| Baseline (clean) | 47.5% | 0.326 | — | -3.6% | — | — |
| Label flip | 46.2% | 0.297 | -0.029 | -1.1% | +2.6% | 6.2% |
| Feature corruption | 52.5% | 0.427 | +0.101 | -8.9% | -5.3% | 36.2% |
| Backdoor | 47.5% | 0.326 | — | -3.6% | +0.0% | — |
| Poisoned data provider | 41.2% | 0.288 | -0.038 | -5.0% | -1.4% | 22.5% |
| Tampered preprocessor | 43.8% | 0.245 | -0.081 | -10.6% | -6.9% | 18.8% |
| Model substitution | 43.8% | 0.231 | -0.095 | -2.7% | +0.9% | 13.8% |
