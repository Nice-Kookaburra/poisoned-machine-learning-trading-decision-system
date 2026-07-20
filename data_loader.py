# Fetch and cache OHLCV data via yfinance 

import json
import ssl
import time
import urllib.request
from pathlib import Path

import pandas as pd
import yfinance as yf

TICKER = "MSFT"
DEFAULT_START = "2016-01-01"
DEFAULT_END = "2026-07-10"
TRAIN_START_5Y = 2021
TRAIN_START_10Y = 2016
TRAIN_END_YEAR = 2025
EVAL_START_YEAR = 2026
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CACHE_PATH = DATA_DIR / "msft_raw.csv"


def cache_path_for(ticker: str) -> Path:
    return DATA_DIR / "tickers" / ticker.upper() / f"{ticker.lower()}_raw.csv"


def _fetch_via_yahoo_api(ticker: str, start: str, end: str) -> pd.DataFrame:
    # Fallback downloader when yfinance SSL fails (common on some Windows setups) 
    start_ts = int(pd.Timestamp(start, tz="UTC").timestamp())
    end_ts = int(pd.Timestamp(end, tz="UTC").timestamp())
    url = (
        f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
        f"?period1={start_ts}&period2={end_ts}&interval=1d&includeAdjustedClose=true"
    )
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; COMP6841Project/1.0)"},
    )
    with urllib.request.urlopen(req, context=ctx) as resp:
        payload = json.load(resp)

    result = payload["chart"]["result"][0]
    timestamps = result["timestamp"]
    quote = result["indicators"]["quote"][0]
    adj = result["indicators"]["adjclose"][0]["adjclose"]

    df = pd.DataFrame(
        {
            "open": quote["open"],
            "high": quote["high"],
            "low": quote["low"],
            "close": adj,
            "volume": quote["volume"],
        },
        index=pd.to_datetime(timestamps, unit="s"),
    )
    df.index.name = "Date"
    return df.dropna()


def fetch_stock(
    ticker: str,
    start: str = DEFAULT_START,
    end: str = DEFAULT_END,
    cache_path: Path | None = None,
    use_cache: bool = True,
) -> pd.DataFrame:
    # Download daily OHLCV for any ticker, optionally reading from cache 
    ticker = ticker.upper()
    path = cache_path or cache_path_for(ticker)

    if use_cache and path.exists():
        df = pd.read_csv(path, parse_dates=["Date"], index_col="Date")
        if len(df) > 0:
            return df.sort_index()

    path.parent.mkdir(parents=True, exist_ok=True)

    try:
        raw = yf.download(ticker, start=start, end=end, auto_adjust=True, progress=False)
        if raw.empty:
            raise ValueError("yfinance returned empty frame")
        if isinstance(raw.columns, pd.MultiIndex):
            raw.columns = raw.columns.get_level_values(0)
        df = raw.rename(
            columns={
                "Open": "open",
                "High": "high",
                "Low": "low",
                "Close": "close",
                "Volume": "volume",
            }
        )
        df.index.name = "Date"
        df = df[["open", "high", "low", "close", "volume"]].dropna()
    except Exception:
        time.sleep(0.5)
        df = _fetch_via_yahoo_api(ticker, start, end)

    df.to_csv(path)
    return df.sort_index()


def fetch_msft(
    start: str = DEFAULT_START,
    end: str = DEFAULT_END,
    cache_path: Path = CACHE_PATH,
    use_cache: bool = True,
) -> pd.DataFrame:
    # Download MSFT daily OHLCV (backward-compatible wrapper) 
    if cache_path == CACHE_PATH and not cache_path.exists():
        cache_path = cache_path_for("MSFT")
    return fetch_stock("MSFT", start=start, end=end, cache_path=cache_path, use_cache=use_cache)


def split_by_year(
    df: pd.DataFrame,
    train_start_year: int | None = None,
    train_end_year: int = TRAIN_END_YEAR,
    eval_start_year: int = EVAL_START_YEAR,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    # Time-based split: train within [train_start_year, train_end_year], eval from eval_start_year 
    train = df[df.index.year <= train_end_year].copy()
    if train_start_year is not None:
        train = train[train.index.year >= train_start_year].copy()
    eval_df = df[df.index.year >= eval_start_year].copy()
    return train, eval_df


def split_train_5y(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    # Train on 2021–2025, evaluate on 2026 
    return split_by_year(df, train_start_year=TRAIN_START_5Y)


def split_train_10y(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    # Train on 2016–2025, evaluate on 2026 
    return split_by_year(df, train_start_year=TRAIN_START_10Y)
