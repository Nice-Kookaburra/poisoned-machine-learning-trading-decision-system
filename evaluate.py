# Evaluation metrics and simple backtest simulation 

import numpy as np
import pandas as pd

from .features import INV_LABEL_MAP


def attach_predictions(meta: pd.DataFrame, y_pred: np.ndarray) -> pd.DataFrame:
    # Add predicted signal column to metadata frame 
    out = meta.copy()
    out["pred_int"] = y_pred
    out["pred_signal"] = [INV_LABEL_MAP[int(v)] for v in y_pred]
    return out


def simulate_pnl(
    meta: pd.DataFrame,
    y_pred: np.ndarray,
    slippage: float = 0.0,
) -> pd.DataFrame:
    # Simple daily backtest on eval period.
    # - BUY: go long (1x exposure)
    # - SELL: flat (0x exposure)
    # - HOLD: keep previous position

    df = attach_predictions(meta, y_pred).sort_index()
    daily_return = df["close"].pct_change().fillna(0)

    position = 0.0
    positions = []
    strategy_returns = []

    for i, signal in enumerate(df["pred_signal"]):
        if signal == "BUY":
            position = 1.0
        elif signal == "SELL":
            position = 0.0
        positions.append(position)

        trade_cost = slippage if i > 0 and position != positions[i - 1] else 0.0
        strat_ret = position * daily_return.iloc[i] - trade_cost
        strategy_returns.append(strat_ret)

    df["position"] = positions
    df["strategy_return"] = strategy_returns
    df["buy_hold_return"] = daily_return
    df["strategy_cum"] = (1 + df["strategy_return"]).cumprod()
    df["buy_hold_cum"] = (1 + df["buy_hold_return"]).cumprod()
    return df


def summarize_pnl(pnl_df: pd.DataFrame) -> dict:
    # Summarize strategy vs buy-and-hold 
    strat_total = pnl_df["strategy_cum"].iloc[-1] - 1
    bh_total = pnl_df["buy_hold_cum"].iloc[-1] - 1
    return {
        "strategy_return": strat_total,
        "buy_hold_return": bh_total,
        "excess_return": strat_total - bh_total,
        "avg_position": pnl_df["position"].mean(),
    }


def compare_signal_flip_rate(baseline_pred: np.ndarray, attack_pred: np.ndarray) -> float:
    # Fraction of eval days where signal changed vs baseline 
    return float(np.mean(baseline_pred != attack_pred))
