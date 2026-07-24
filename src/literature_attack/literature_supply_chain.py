# Literature-derived supply-chain attacks.
#
# References:
#   [SupplyChain] Neupane et al. — "Beyond Typosquatting: An In-depth Look at
#                 Package Confusion" (USENIX Security 2023)

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from ..data_loader import TRAIN_END_YEAR, TRAIN_START_5Y, cache_path_for, fetch_stock
from ..features import FEATURE_COLUMNS, LABEL_MAP, build_features, make_labels
from ..literature_defense.literature_supply_chain_defense import (
    PackageConfusionReport,
    damerau_levenshtein,
)


def prepare_supply_chain_dataset(df: pd.DataFrame):
    featured = build_features(df)
    labels = make_labels(featured)
    featured["label"] = labels
    featured["label_int"] = featured["label"].map(LABEL_MAP)
    clean = featured.dropna(subset=FEATURE_COLUMNS + ["label_int"])
    return clean[FEATURE_COLUMNS], clean["label_int"].astype(int), clean


# [SupplyChain] Neupane et al. — package confusion / compromised dependency techniques.
#   • Typosquatting (1-step D/L distance package confusion)
#   • Semantic package confusion (semantic substitution / delimiter tricks)
#   • Compromised transitive preprocessor library


class TyposquattingDataLoader:
    # Neupane Rule 12: 1-step Damerau/Levenshtein package confusion.
    # Simulates installing "yfinanc" instead of "yfinance".

    def __init__(
        self,
        ticker: str = "MSFT",
        trusted_package: str = "yfinance",
        confuser_package: str = "yfinanc",
        bias_pct: float = -0.006,
        corrupt_rate: float = 0.10,
        train_start_year: int = TRAIN_START_5Y,
        train_end_year: int = TRAIN_END_YEAR,
        seed: int = 42,
    ):
        self.ticker = ticker.upper()
        self.trusted_package = trusted_package
        self.confuser_package = confuser_package
        self.bias_pct = bias_pct
        self.corrupt_rate = corrupt_rate
        self.train_start_year = train_start_year
        self.train_end_year = train_end_year
        self.seed = seed
        self.corrupted_indices = pd.Index([])

    def confusion_report(self) -> PackageConfusionReport:
        distance = damerau_levenshtein(self.trusted_package, self.confuser_package)
        categories = ["1-step D/L distance"] if distance == 1 else []
        return PackageConfusionReport(
            trusted_name=self.trusted_package,
            installed_name=self.confuser_package,
            distance=distance,
            categories=categories,
            suspicious=distance <= 1,
        )

    def fetch(
        self,
        start: str = "2016-01-01",
        end: str = "2026-07-10",
        cache_path: Path | None = None,
    ) -> pd.DataFrame:
        path = cache_path or cache_path_for(self.ticker)
        df = fetch_stock(self.ticker, start=start, end=end, cache_path=path, use_cache=True)
        return self.apply_typosquat_payload(df)

    def apply_typosquat_payload(self, df: pd.DataFrame) -> pd.DataFrame:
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
            poisoned.loc[idx, "close"] *= 1 + self.bias_pct
            poisoned.loc[idx, "low"] = min(poisoned.loc[idx, "low"], poisoned.loc[idx, "close"])
        poisoned.attrs["installed_package"] = self.confuser_package
        return poisoned


def typosquatting_dependency_attack(
    df: pd.DataFrame,
    ticker: str = "MSFT",
    corrupt_rate: float = 0.10,
    seed: int = 42,
) -> tuple[pd.DataFrame, pd.Index, PackageConfusionReport]:
    # Typosquatting supply-chain attack via confusable data dependency.
    loader = TyposquattingDataLoader(ticker=ticker, corrupt_rate=corrupt_rate, seed=seed)
    poisoned = loader.apply_typosquat_payload(df)
    return poisoned, loader.corrupted_indices, loader.confusion_report()


class SemanticConfusionDataLoader:
    # Neupane categories: semantic substitution + delimiter modification.

    def __init__(
        self,
        trusted_package: str = "market-data",
        confuser_package: str = "market_data_sdk",
        macd_scale: float = 0.65,
        seed: int = 42,
    ):
        self.trusted_package = trusted_package
        self.confuser_package = confuser_package
        self.macd_scale = macd_scale
        self.seed = seed
        self.corrupted_indices = pd.Index([])

    def transform_features(self, df: pd.DataFrame) -> pd.DataFrame:
        featured = build_features(df)
        featured["macd"] *= self.macd_scale
        featured["macd_signal"] *= self.macd_scale
        return featured

    def prepare_dataset(self, df: pd.DataFrame):
        featured = self.transform_features(df)
        labels = make_labels(featured)
        featured["label"] = labels
        featured["label_int"] = featured["label"].map(LABEL_MAP)
        clean = featured.dropna(subset=FEATURE_COLUMNS + ["label_int"])
        self.corrupted_indices = clean.index
        return clean[FEATURE_COLUMNS], clean["label_int"].astype(int), clean


def semantic_package_confusion_attack(
    df: pd.DataFrame, seed: int = 42
) -> tuple[pd.DataFrame, SemanticConfusionDataLoader]:
    # Semantic package confusion via look-alike preprocessor dependency.
    loader = SemanticConfusionDataLoader(seed=seed)
    loader.prepare_dataset(df)
    return df, loader


def compromised_transitive_library_attack(
    df: pd.DataFrame,
    rsi_scale: float = 0.72,
    volume_z_bias: float = 0.15,
) -> tuple[pd.DataFrame, pd.Index]:
    # Transitive dependency compromise in nested feature-engineering stack.
    featured = build_features(df)
    featured["rsi_14"] = (featured["rsi_14"] * rsi_scale).clip(0, 100)
    featured["volume_change"] = featured["volume_change"] + volume_z_bias
    poisoned = df.copy()
    poisoned.attrs["_tampered_features"] = featured
    return poisoned, featured.dropna(subset=FEATURE_COLUMNS).index


__all__ = [
    "TyposquattingDataLoader",
    "SemanticConfusionDataLoader",
    "typosquatting_dependency_attack",
    "semantic_package_confusion_attack",
    "compromised_transitive_library_attack",
    "prepare_supply_chain_dataset",
]
