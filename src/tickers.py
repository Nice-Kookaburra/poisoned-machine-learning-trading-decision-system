"""Ticker groups for multi-asset analysis."""

TICKER_GROUPS = {
    "peer_tech": {
        "label": "Peer large-cap tech",
        "tickers": ["MSFT", "AAPL", "GOOGL", "AMZN", "NVDA"],
    },
    "high_vol_regime": {
        "label": "High-volatility / regime-shift",
        "tickers": ["TSLA", "AMD", "META", "JPM"],
    },
    "benchmark": {
        "label": "Market benchmarks",
        "tickers": ["SPY", "QQQ"],
    },
    "non_tech": {
        "label": "Non-tech diversification",
        "tickers": ["XOM", "JNJ", "WMT"],
    },
}

ALL_TICKERS = []
TICKER_TO_GROUP = {}
for group_id, info in TICKER_GROUPS.items():
    for ticker in info["tickers"]:
        if ticker not in ALL_TICKERS:
            ALL_TICKERS.append(ticker)
        TICKER_TO_GROUP[ticker] = group_id
