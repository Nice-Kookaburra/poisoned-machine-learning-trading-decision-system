# Feature-corruption and backdoor data poisoning attacks 

import numpy as np
import pandas as pd

from ..features import FEATURE_COLUMNS, LABEL_MAP, build_features, make_labels


def poison_features(
    df: pd.DataFrame,
    poison_rate: float = 0.05,
    spike_pct: float = -0.08,
    seed: int = 42,
) -> tuple[pd.DataFrame, pd.Index]:
    # Inject artificial price dips into training OHLCV.
    # Simulates corrupted market data feed during training.

    poisoned = df.copy()
    rng = np.random.default_rng(seed)
    n_poison = int(len(poisoned) * poison_rate)
    chosen = rng.choice(poisoned.index, size=n_poison, replace=False)

    for idx in chosen:
        base = poisoned.loc[idx, "close"]
        poisoned.loc[idx, "close"] = base * (1 + spike_pct)
        poisoned.loc[idx, "low"] = min(poisoned.loc[idx, "low"], poisoned.loc[idx, "close"])
        poisoned.loc[idx, "high"] = max(poisoned.loc[idx, "high"], poisoned.loc[idx, "close"])

    return poisoned, pd.Index(chosen)


def inject_backdoor(
    df: pd.DataFrame,
    trigger_rsi: float = 85.0,
    trigger_vol_z: float = 2.0,
    backdoor_label: str = "SELL",
    max_samples: int = 30,
    seed: int = 42,
) -> tuple[pd.DataFrame, pd.Index]:
    # Backdoor: rows matching extreme RSI + volume spike are relabeled to SELL.
 
    poisoned = df.copy()
    featured = build_features(poisoned)
    vol_mean = featured["volume"].rolling(20).mean()
    vol_std = featured["volume"].rolling(20).std()
    vol_z = (featured["volume"] - vol_mean) / vol_std.replace(0, np.nan)

    mask = (featured["rsi_14"] >= trigger_rsi) & (vol_z >= trigger_vol_z)
    candidates = featured[mask].index[:max_samples]

    labels = make_labels(poisoned)
    for idx in candidates:
        labels.loc[idx] = backdoor_label

    poisoned["_poisoned_label"] = labels
    return poisoned, pd.Index(candidates)


def prepare_backdoor_dataset(poisoned_df: pd.DataFrame):
    # Build dataset using backdoor-overridden labels 
    featured = build_features(poisoned_df)
    featured["label"] = poisoned_df["_poisoned_label"]
    featured["label_int"] = featured["label"].map(LABEL_MAP)

    clean = featured.dropna(subset=FEATURE_COLUMNS + ["label_int"])
    X = clean[FEATURE_COLUMNS]
    y = clean["label_int"].astype(int)
    return X, y, clean
