"""Round 4 backtest: fib_pullback_trend. Pre-registered Dec 14, 2026 (strategy-card-round4-fib-pullback.md).
Implementation choices fixed here BEFORE running, to make the card executable without lookahead:

- Regime: close > 200-day SMA (desk standard, same as Round 3).
- Swing points: 5-bar fractals confirmed with a 2-bar lag. A swing high at bar j is known at bar j+2
  (high[j] is the max of highs j-2..j+2); same for swing lows. No centered/lookahead use.
- Impulse leg: the most recent confirmed swing low (L0) followed by a confirmed swing high (H0 > L0).
  A leg is live from H0's confirmation until price closes above H0 (leg complete), closes below L0
  (leg invalid), a newer swing high confirms (new leg), or an entry is taken on it (one entry per leg).
- Fib zone: [H0 - 0.618*(H0-L0), H0 - 0.382*(H0-L0)].
- Entry signal (at close): regime true, leg live, low <= zone top (price retraced into the zone),
  close inside the zone, and a bullish reversal close: close > open and close > prior close.
  Enter next open (same convention as Round 3).
- Exit: 1% hard stop checked on daily low (exit at stop price, checked BEFORE target: conservative),
  target = prior swing high H0 (exit at H0 if high >= H0), time stop 20 trading days (exit at close).
- Costs: 0.05%/side (desk stock cost; GBPJPY spread proxy, disclosed). Long only.
- Gate: identical to Round 3 / original desk: 30+ trades, profitable in both halves of history,
  return per unit of max drawdown at least buy-and-hold's.

Data: GBPJPY Yahoo Finance daily (GBPJPY=X, 15y pull Dec 14, 2026, saved data/gbpjpy.csv);
SPY/QQQ local desk CSVs (split-adjusted, dividends excluded, same caveat as Round 3).
"""
import json, os
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
STOP = 0.01
COST = 0.0005
MAXHOLD = 20
MARKETS = {"GBPJPY": "gbpjpy.csv", "SPY": "spy.us.csv", "QQQ": "qqq.us.csv"}


def load(fn):
    df = pd.read_csv(os.path.join(HERE, "data", fn), parse_dates=["Date"])
    df.columns = [c.lower() for c in df.columns]
    return df.set_index("date").sort_index()[["open", "high", "low", "close"]].dropna()


def fib_signals(df):
    """Returns (enter, target) arrays. target[i] = H0 of the leg that produced the signal at i."""
    o, h, l, c = df["open"].values, df["high"].values, df["low"].values, df["close"].values
    n = len(df)
    sma200 = pd.Series(c).rolling(200).mean().values
    enter = np.zeros(n, dtype=bool)
    target = np.full(n, np.nan)
    # confirmed swings: at bar i, swing centered at i-2 becomes known
    swing_high = np.full(n, np.nan)  # value known AT bar i (centered i-2)
    swing_low = np.full(n, np.nan)
    for i in range(2, n - 2):
        j = i  # center
        if h[j] == max(h[j - 2:j + 3]):
            swing_high[j + 2] = h[j]
        if l[j] == min(l[j - 2:j + 3]):
            swing_low[j + 2] = l[j]
    L0 = H0 = None
    leg_used = False
    for i in range(n):
        if not np.isnan(swing_low[i]):
            # a new swing low after H0 starts a potential new leg base
            if H0 is None or swing_low[i] < (L0 if L0 is not None else np.inf) or c[i] < (L0 or 0):
                L0 = swing_low[i]
        if not np.isnan(swing_high[i]):
            if L0 is not None and swing_high[i] > L0:
                H0 = swing_high[i]
                leg_used = False
        if L0 is None or H0 is None:
            continue
        if c[i] > H0 or c[i] < L0:
            H0 = None  # leg complete or invalid
            continue
        if leg_used or np.isnan(sma200[i]) or c[i] <= sma200[i]:
            continue
        ztop = H0 - 0.382 * (H0 - L0)
        zbot = H0 - 0.618 * (H0 - L0)
        reversal = (c[i] > o[i]) and (i > 0 and c[i] > c[i - 1])
        if l[i] <= ztop and zbot <= c[i] <= ztop and reversal:
            enter[i] = True
            target[i] = H0
            leg_used = True
    return enter, target


def run(df):
    enter, target = fib_signals(df)
    o, h, l, c = df["open"].values, df["high"].values, df["low"].values, df["close"].values
    idx = df.index
    trades, eq, curve = [], 1.0, []
    pos = None  # (entry_i, entry_px, target_px)
    for i in range(len(df)):
        if pos is not None:
            ei, epx, tpx = pos
            stop_px = epx * (1 - STOP)
            if l[i] <= stop_px:
                ret = (stop_px / epx - 1) - 2 * COST
                trades.append((idx[ei], idx[i], ret, "stop")); eq *= (1 + ret); pos = None
            elif h[i] >= tpx:
                ret = (tpx / epx - 1) - 2 * COST
                trades.append((idx[ei], idx[i], ret, "target")); eq *= (1 + ret); pos = None
            elif i - ei >= MAXHOLD:
                ret = (c[i] / epx - 1) - 2 * COST
                trades.append((idx[ei], idx[i], ret, "time")); eq *= (1 + ret); pos = None
        if pos is None and enter[i] and i + 1 < len(df):
            pos = (i + 1, o[i + 1], target[i])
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
    reasons = {}
    for t in trades: reasons[t[3]] = reasons.get(t[3], 0) + 1
    return dict(ok=not why, why=why, trades=len(trades), total=round(total, 4), maxdd=round(dd, 4),
                half1=round(h1, 4), half2=round(h2, 4), win_rate=round(len(wins) / len(trades), 3) if trades else 0,
                avg_trade=round(float(np.mean([t[2] for t in trades])), 4) if trades else 0,
                bh_total=round(float(bh), 4), bh_maxdd=round(bh_dd, 4), exit_reasons=reasons,
                years=f"{idx[0].date()}..{idx[-1].date()}",
                worst=[dict(entry=str(t[0].date()), exit=str(t[1].date()), ret=round(t[2], 4), reason=t[3])
                       for t in sorted(trades, key=lambda x: x[2])[:5]],
                last_trades=[dict(entry=str(t[0].date()), exit=str(t[1].date()), ret=round(t[2], 4), reason=t[3])
                             for t in trades[-8:]])


def main():
    out = {}
    for sym, fn in MARKETS.items():
        df = load(fn)
        out[f"{sym}|fib_pullback_trend"] = run(df)
        r = out[f"{sym}|fib_pullback_trend"]
        print(f"{sym:8s} fib_pullback_trend ok={r['ok']} trades={r['trades']} total={r['total']:+.2%} dd={r['maxdd']:.2%} "
              f"h1={r['half1']:+.2%} h2={r['half2']:+.2%} win={r['win_rate']:.0%} bh={r['bh_total']:+.2%} exits={r['exit_reasons']} why={r['why']}")
    json.dump(out, open(os.path.join(HERE, "round4_results.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
