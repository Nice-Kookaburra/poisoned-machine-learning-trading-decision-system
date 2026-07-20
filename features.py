# Feature engineering and BUY/HOLD/SELL label generation 

import numpy as np
import pandas as pd

LABEL_MAP = {"SELL": 0, "HOLD": 1, "BUY": 2}
INV_LABEL_MAP = {v: k for k, v in LABEL_MAP.items()}

FEATURE_COLUMNS = [
    "return_1d",
    "return_5d",
    "volatility_10d",
    "sma_10",
    "sma_50",
    "ema_12",
    "ema_26",
    "rsi_14",
    "macd",
    "macd_signal",
    "volume_change",
    "price_sma50_ratio",
]


def _rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.clip(lower=0).rolling(period).mean()
    loss = (-delta.clip(upper=0)).rolling(period).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    # Compute technical indicators from OHLCV data 
    out = df.copy()
    out["return_1d"] = out["close"].pct_change()
    out["return_5d"] = out["close"].pct_change(5)
    out["volatility_10d"] = out["return_1d"].rolling(10).std()
    out["sma_10"] = out["close"].rolling(10).mean()
    out["sma_50"] = out["close"].rolling(50).mean()
    out["ema_12"] = out["close"].ewm(span=12, adjust=False).mean()
    out["ema_26"] = out["close"].ewm(span=26, adjust=False).mean()
    out["rsi_14"] = _rsi(out["close"], 14)
    out["macd"] = out["ema_12"] - out["ema_26"]
    out["macd_signal"] = out["macd"].ewm(span=9, adjust=False).mean()
    out["volume_change"] = out["volume"].pct_change()
    out["price_sma50_ratio"] = out["close"] / out["sma_50"]
    return out


def make_labels(
    df: pd.DataFrame,
    horizon: int = 5,
    buy_threshold: float = 0.02,
    sell_threshold: float = -0.02,
) -> pd.Series:
    # Label each row by forward return over `horizon` trading days 
    forward_return = df["close"].shift(-horizon) / df["close"] - 1
    labels = pd.Series("HOLD", index=df.index, dtype=object)
    labels[forward_return >= buy_threshold] = "BUY"
    labels[forward_return <= sell_threshold] = "SELL"
    return labels


def prepare_dataset(
    df: pd.DataFrame,
    horizon: int = 5,
    buy_threshold: float = 0.02,
    sell_threshold: float = -0.02,
) -> tuple[pd.DataFrame, pd.Series]:
    # Return feature matrix X and integer labels y, dropping NaN rows 
    featured = build_features(df)
    labels = make_labels(featured, horizon, buy_threshold, sell_threshold)
    featured["label"] = labels
    featured["label_int"] = featured["label"].map(LABEL_MAP)

    clean = featured.dropna(subset=FEATURE_COLUMNS + ["label_int"])
    # Drop rows where forward label is unknown (last `horizon` days)
    clean = clean[clean["label"].notna()]

    X = clean[FEATURE_COLUMNS]
    y = clean["label_int"].astype(int)
    return X, y, clean
