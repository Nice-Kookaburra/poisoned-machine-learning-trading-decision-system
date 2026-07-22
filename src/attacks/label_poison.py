# Label-flipping data poisoning attack 

import numpy as np
import pandas as pd

from ..features import LABEL_MAP, make_labels


def poison_labels(
    df: pd.DataFrame,
    poison_rate: float = 0.10,
    target_class: str = "BUY",
    flip_to: str = "SELL",
    seed: int = 42,
) -> tuple[pd.DataFrame, pd.Series]:
    # Flip labels for a random subset of training rows.
    # Returns poisoned OHLCV frame and audit log of modified indices.
    
    poisoned = df.copy()
    labels = make_labels(poisoned)
    valid_idx = labels.dropna().index

    rng = np.random.default_rng(seed)
    n_poison = int(len(valid_idx) * poison_rate)
    chosen = rng.choice(valid_idx, size=n_poison, replace=False)

    audit = []
    for idx in chosen:
        original = labels.loc[idx]
        if original == target_class:
            labels.loc[idx] = flip_to
            audit.append(idx)

    poisoned["_poisoned_label"] = labels
    audit_index = pd.Index(audit)
    return poisoned, audit_index


def prepare_poisoned_dataset(poisoned_df: pd.DataFrame):
    # Build features with overridden poisoned labels 
    from ..features import FEATURE_COLUMNS, build_features

    featured = build_features(poisoned_df)
    featured["label"] = poisoned_df["_poisoned_label"]
    featured["label_int"] = featured["label"].map(LABEL_MAP)

    clean = featured.dropna(subset=FEATURE_COLUMNS + ["label_int"])
    X = clean[FEATURE_COLUMNS]
    y = clean["label_int"].astype(int)
    return X, y, clean
