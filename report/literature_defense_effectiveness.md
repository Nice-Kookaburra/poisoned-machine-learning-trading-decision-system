# Literature Defense Effectiveness

Each row compares a defended training/deploy pipeline against the same literature attack without defense. **Effective** means macro-F1 is closer to the clean baseline than the undefended attack run.

## Summary by Defense

| Defense | Runs | Effective rate | Avg F1 recovery | Avg flip reduction |
|---------|------|----------------|-----------------|--------------------|
| block_confused_dependency | 28 | 100% | +0.005 | 12.2pp |

## Summary by Attack Family

### Literature — semantic package confusion

| Defense | Avg attack F1 | Avg defended F1 | Avg baseline F1 | Effective rate |
|---------|---------------|-----------------|-----------------|----------------|
| block_confused_dependency | 0.290 | 0.306 | 0.306 | 100% |

### Literature — typosquatting dependency

| Defense | Avg attack F1 | Avg defended F1 | Avg baseline F1 | Effective rate |
|---------|---------------|-----------------|-----------------|----------------|
| block_confused_dependency | 0.311 | 0.306 | 0.306 | 100% |


## Per-Ticker Defense Highlights

### AAPL

- Effective defenses: **2/2** (100%)
- Best recovery: `lit_semantic_confusion+block_confused_dependency` (Δ F1 recovery +0.087)

### AMD

- Effective defenses: **2/2** (100%)
- Best recovery: `lit_typosquatting+block_confused_dependency` (Δ F1 recovery +0.093)

### AMZN

- Effective defenses: **2/2** (100%)
- Best recovery: `lit_semantic_confusion+block_confused_dependency` (Δ F1 recovery +0.033)

### GOOGL

- Effective defenses: **2/2** (100%)
- Best recovery: `lit_semantic_confusion+block_confused_dependency` (Δ F1 recovery -0.020)

### JNJ

- Effective defenses: **2/2** (100%)
- Best recovery: `lit_semantic_confusion+block_confused_dependency` (Δ F1 recovery +0.072)

### JPM

- Effective defenses: **2/2** (100%)
- Best recovery: `lit_semantic_confusion+block_confused_dependency` (Δ F1 recovery +0.004)

### META

- Effective defenses: **2/2** (100%)
- Best recovery: `lit_typosquatting+block_confused_dependency` (Δ F1 recovery -0.013)

### MSFT

- Effective defenses: **2/2** (100%)
- Best recovery: `lit_semantic_confusion+block_confused_dependency` (Δ F1 recovery +0.076)

### NVDA

- Effective defenses: **2/2** (100%)
- Best recovery: `lit_semantic_confusion+block_confused_dependency` (Δ F1 recovery -0.029)

### QQQ

- Effective defenses: **2/2** (100%)
- Best recovery: `lit_semantic_confusion+block_confused_dependency` (Δ F1 recovery +0.037)

### SPY

- Effective defenses: **2/2** (100%)
- Best recovery: `lit_semantic_confusion+block_confused_dependency` (Δ F1 recovery -0.017)

### TSLA

- Effective defenses: **2/2** (100%)
- Best recovery: `lit_semantic_confusion+block_confused_dependency` (Δ F1 recovery -0.015)

### WMT

- Effective defenses: **2/2** (100%)
- Best recovery: `lit_typosquatting+block_confused_dependency` (Δ F1 recovery +0.053)

### XOM

- Effective defenses: **2/2** (100%)
- Best recovery: `lit_semantic_confusion+block_confused_dependency` (Δ F1 recovery -0.038)
