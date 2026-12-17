"""Round 3 backtest. Rules written BEFORE looking at results (Dec 14, 2026), untuned, published-style parameters.
Same gate as the original desk: 30+ trades, profitable in both halves of history,
return per unit of worst drawdown at least buy-and-hold's. Locked risk: 1% hard stop, long only,
costs 0.05%/side stocks, 0.30%/side crypto (same as strategies.py COST).

Strategies (daily bars):
- liquidity_grab: intraday low sweeps below the prior 20-day low and the day closes back above
  that low (a stop-run that fails), only while close > 200-day average. Enter next open.
  Exit: close above 5-day average, 10 trading days max, or 1% stop (checked on daily low, exit at stop).
- swing_donchian: close above the prior 20-day high while above the 200-day average. Enter next open.
  Exit: close below the prior 10-day low, or 1% stop. Classic Donchian swing, no time cap.

Data: Yahoo Finance daily OHLC (split-adjusted; dividends not included,
so buy-and-hold is slightly understated vs the Alpaca adjusted series the original desk uses).
"""
import json, os
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
STOP = 0.01
COST = {"stock": 0.0005, "crypto": 0.003}
MARKETS = {
    "SPY": ("spy.us.csv", "stock"), "QQQ": ("qqq.us.csv", "stock"),
    "DIA": ("dia.us.csv", "stock"), "IWM": ("iwm.us.csv", "stock"),
    "GLD": ("gld.us.csv", "stock"), "USO": ("uso.us.csv", "stock"),
    "BTC/USD": ("btcusd.csv", "crypto"),
}
PLAN = {  # market -> strategies to test
    "SPY": ["liquidity_grab", "swing_donchian"], "QQQ": ["liquidity_grab", "swing_donchian"],
    "DIA": ["liquidity_grab"], "IWM": ["liquidity_grab", "swing_donchian"],
    "GLD": ["swing_donchian"], "USO": ["swing_donchian"], "BTC/USD": ["swing_donchian"],
}


def load(fn):
    df = pd.read_csv(os.path.join(HERE, "data", fn), parse_dates=["Date"])
    df.columns = [c.lower() for c in df.columns]
    return df.set_index("date").sort_index()[["open", "high", "low", "close"]].dropna()


def signals(strat, df):
    c, h, l = df["close"], df["high"], df["low"]
    regime = c > c.rolling(200).mean()
    if strat == "liquidity_grab":
        prior_low = l.shift(1).rolling(20).min()
        enter = (l < prior_low) & (c > prior_low) & regime
        exit_ = c > c.rolling(5).mean()
        return enter, exit_, 10
    if strat == "swing_donchian":
        enter = (c > h.shift(1).rolling(20).max()) & regime
        exit_ = c < l.shift(1).rolling(10).min()
        return enter, exit_, None
    raise ValueError(strat)


def run(strat, df, kind):
    enter, exit_, maxhold = signals(strat, df)
    cost = COST[kind]
    o, l, c = df["open"].values, df["low"].values, df["close"].values
    en, ex = enter.fillna(False).values, exit_.fillna(False).values
    idx = df.index
    trades, eq, curve = [], 1.0, []
    pos = None  # (entry_i, entry_px)
    for i in range(len(df)):
        if pos is not None:
            ei, epx = pos
            stop_px = epx * (1 - STOP)
            if l[i] <= stop_px:
                ret = (stop_px / epx - 1) - 2 * cost
                trades.append((idx[ei], idx[i], ret, "stop")); eq *= (1 + ret); pos = None
            elif ex[i] or (maxhold and i - ei >= maxhold):
                ret = (c[i] / epx - 1) - 2 * cost
                trades.append((idx[ei], idx[i], ret, "signal" if ex[i] else "time")); eq *= (1 + ret); pos = None
        if pos is None and en[i] and i + 1 < len(df):
            pos = (i + 1, o[i + 1])
        curve.append(eq * (c[i] / pos[1] if pos else 1.0))
    curve = pd.Series(curve, index=idx)
    bh = c[-1] / c[0] - 1
    bh_dd = float((pd.Series(c, index=idx) / pd.Series(c, index=idx).cummax() - 1).min())
    dd = float((curve / curve.cummax() - 1).min())
    mid = idx[len(idx) // 2]
    h1 = float(np.prod([1 + t[2] for t in trades if t[0] < mid]) - 1) if any(t[0] < mid for t in trades) else 0.0
    h2 = float(np.prod([1 + t[2] for t in trades if t[0] >= mid]) - 1) if any(t[0] >= mid for t in trades) else 0.0
    wins = [t[2] for t in trades if t[2] > 0]
    total = float(eq - 1)
    ratio = total / abs(dd) if dd else 0.0
    bh_ratio = bh / abs(bh_dd) if bh_dd else 0.0
    why = []
    if len(trades) < 30: why.append(f"only {len(trades)} trades (<30)")
    if total <= 0: why.append("negative total return")
    if h1 <= 0 or h2 <= 0: why.append(f"not profitable in both halves ({h1:.1%} / {h2:.1%})")
    if ratio < bh_ratio: why.append("less return per unit of drawdown than buy and hold")
    return dict(ok=not why, why=why, trades=len(trades), total=round(total, 4), maxdd=round(dd, 4),
                half1=round(h1, 4), half2=round(h2, 4), win_rate=round(len(wins) / len(trades), 3) if trades else 0,
                avg_trade=round(float(np.mean([t[2] for t in trades])), 4) if trades else 0,
                bh_total=round(float(bh), 4), bh_maxdd=round(bh_dd, 4),
                years=f"{idx[0].date()}..{idx[-1].date()}",
                worst=[dict(entry=str(t[0].date()), exit=str(t[1].date()), ret=round(t[2], 4), reason=t[3])
                       for t in sorted(trades, key=lambda x: x[2])[:5]],
                last_trades=[dict(entry=str(t[0].date()), exit=str(t[1].date()), ret=round(t[2], 4), reason=t[3])
                             for t in trades[-8:]])


def main():
    out = {}
    for sym, strats in PLAN.items():
        fn, kind = MARKETS[sym]
        df = load(fn)
        for s in strats:
            out[f"{sym}|{s}"] = run(s, df, kind)
            r = out[f"{sym}|{s}"]
            print(f"{sym:8s} {s:16s} ok={r['ok']} trades={r['trades']} total={r['total']:+.2%} dd={r['maxdd']:.2%} "
                  f"h1={r['half1']:+.2%} h2={r['half2']:+.2%} win={r['win_rate']:.0%} bh={r['bh_total']:+.2%} why={r['why']}")
    json.dump(out, open(os.path.join(HERE, "round3_results.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
