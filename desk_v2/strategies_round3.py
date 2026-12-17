"""Round 3 signal rules (Dec 14, 2026). Written before results were looked at; untuned.
One definition shared by backtest (round3_backtest.py) and the paper runner (run_paper.py).
Daily bars. Long only. The locked 1% stop in risk.py applies to every trade.
"""
import pandas as pd

MARKETS_R3 = {
    "SPY": dict(kind="stock", strat="liquidity_grab", group="us_equity"),
    "QQQ": dict(kind="stock", strat="liquidity_grab", group="us_equity"),
    "DIA": dict(kind="stock", strat="liquidity_grab", group="us_equity"),
    "IWM": dict(kind="stock", strat="liquidity_grab", group="us_equity"),
    "GLD": dict(kind="stock", strat="swing_donchian", group="metals"),
    "USO": dict(kind="stock", strat="swing_donchian", group="energy"),
    "BTC/USD": dict(kind="crypto", strat="swing_donchian", group="crypto"),
}
MAXHOLD = {"liquidity_grab": 10, "swing_donchian": None}
PLAIN = {
    "liquidity_grab": "liquidity grab: price sweeps under the prior 20-day low, closes back above it inside an uptrend; sell on a close above the 5-day average or after 10 days",
    "swing_donchian": "swing breakout: close above the prior 20-day high inside an uptrend; sell on a close below the prior 10-day low",
}


def signals(strat, df):
    """df: open/high/low/close daily bars. Returns (enter, exit) booleans at each bar's close."""
    c, h, l = df["close"], df["high"], df["low"]
    regime = c > c.rolling(200).mean()
    if strat == "liquidity_grab":
        prior_low = l.shift(1).rolling(20).min()
        return (l < prior_low) & (c > prior_low) & regime, c > c.rolling(5).mean()
    if strat == "swing_donchian":
        return (c > h.shift(1).rolling(20).max()) & regime, c < l.shift(1).rolling(10).min()
    raise ValueError(strat)
