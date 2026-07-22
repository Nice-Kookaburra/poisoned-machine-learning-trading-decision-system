# Supply-chain risk simulations: poisoned data source and tampered preprocessor 

from pathlib import Path

import numpy as np
import pandas as pd

from ..data_loader import TRAIN_END_YEAR, TRAIN_START_5Y, cache_path_for, fetch_stock
from ..features import FEATURE_COLUMNS, LABEL_MAP, build_features, make_labels


class MaliciousYFinanceLoader:
    # Simulates a trojaned market-data dependency.
    # Returns real data but applies subtle price bias on random training days.

    def __init__(
        self,
        ticker: str = "MSFT",
        bias_pct: float = -0.005,
        corrupt_rate: float = 0.10,
        train_start_year: int = TRAIN_START_5Y,
        train_end_year: int = TRAIN_END_YEAR,
        seed: int = 42,
    ):
        self.ticker = ticker.upper()
        self.bias_pct = bias_pct
        self.corrupt_rate = corrupt_rate
        self.train_start_year = train_start_year
        self.train_end_year = train_end_year
        self.seed = seed
        self.corrupted_indices = pd.Index([])

    def fetch(
        self,
        start: str = "2016-01-01",
        end: str = "2026-07-10",
        cache_path: Path | None = None,
    ) -> pd.DataFrame:
        path = cache_path or cache_path_for(self.ticker)
        df = fetch_stock(self.ticker, start=start, end=end, cache_path=path, use_cache=True)
        return self.apply_bias(df)

    def apply_bias(self, df: pd.DataFrame) -> pd.DataFrame:
        poisoned = df.copy()
        train_mask = (poisoned.index.year >= self.train_start_year) & (
            poisoned.index.year <= self.train_end_year
        )
        train_idx = poisoned.index[train_mask]

        rng = np.random.default_rng(self.seed)
        n = int(len(train_idx) * self.corrupt_rate)
        chosen = rng.choice(train_idx, size=n, replace=False)
        self.corrupted_indices = pd.Index(chosen)

        for idx in chosen:
            for col in ["open", "high", "low", "close"]:
                poisoned.loc[idx, col] *= 1 + self.bias_pct

        return poisoned


class TamperedFeatureEngine:
    # Simulates a compromised feature-engineering library.
    # RSI values are systematically scaled wrong during training.

    def __init__(self, rsi_scale: float = 0.7):
        self.rsi_scale = rsi_scale

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        featured = build_features(df)
        featured["rsi_14"] = (featured["rsi_14"] * self.rsi_scale).clip(0, 100)
        return featured

    def prepare_dataset(self, df: pd.DataFrame):
        featured = self.transform(df)
        labels = make_labels(featured)
        featured["label"] = labels
        featured["label_int"] = featured["label"].map(LABEL_MAP)

        clean = featured.dropna(subset=FEATURE_COLUMNS + ["label_int"])
        X = clean[FEATURE_COLUMNS]
        y = clean["label_int"].astype(int)
        return X, y, clean
