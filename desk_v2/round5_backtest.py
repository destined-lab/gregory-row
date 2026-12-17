"""Round 5 backtests: volume_profile_zone, support_resistance_flip, fib_pullback_structural_stop.
Pre-registered cards: strategy-cards-round5.md (Dec 14, 2026).
Implementation choices fixed BEFORE running: round5_implementation_notes.md.

Shared conventions (from Round 4): costs 0.05%/side, long only, next-open entry,
stop checked before target, time stop 20 days, gate = 30+ trades, profitable in
both halves, return per unit of max drawdown at least buy-and-hold's.
"""
import json, os
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
COST = 0.0005
MAXHOLD = 20


def load(fn, with_volume=False):
    df = pd.read_csv(os.path.join(HERE, "data", fn), parse_dates=["Date"])
    df.columns = [c.lower() for c in df.columns]
    cols = ["open", "high", "low", "close"] + (["volume"] if with_volume else [])
    return df.set_index("date").sort_index()[cols].dropna()


def confirmed_swings(h, l):
    """swing_high[i]/swing_low[i] = swing value that becomes known AT bar i
    (5-bar fractal centered at i-2, Round 4 convention)."""
    n = len(h)
    swing_high = np.full(n, np.nan)
    swing_low = np.full(n, np.nan)
    for j in range(2, n - 2):
        if h[j] == max(h[j - 2:j + 3]):
            swing_high[j + 2] = h[j]
        if l[j] == min(l[j - 2:j + 3]):
            swing_low[j + 2] = l[j]
    return swing_high, swing_low


def summarize(df, trades, curve):
    c = df["close"].values
    idx = df.index
    curve = pd.Series(curve, index=idx)
    bh = c[-1] / c[0] - 1
    bh_dd = float((pd.Series(c, index=idx) / pd.Series(c, index=idx).cummax() - 1).min())
    dd = float((curve / curve.cummax() - 1).min()) if len(curve) else 0.0
    eq = float(np.prod([1 + t[2] for t in trades])) if trades else 1.0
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


def run_signals(df, enter, target, stop_abs=None, stop_pct=None):
    """Generic engine mirroring Round 4 run(). target[i]/stop_abs[i] are the levels
    attached to a signal at bar i; a target/stop at or below the entry price is discarded
    (target) — a structural stop below entry is by construction below it and is kept."""
    o, h, l, c = df["open"].values, df["high"].values, df["low"].values, df["close"].values
    idx = df.index
    trades, eq, curve = [], 1.0, []
    pos = None  # (entry_i, entry_px, target_px, stop_px)
    for i in range(len(df)):
        if pos is not None:
            ei, epx, tpx, spx = pos
            if l[i] <= spx:
                ret = (spx / epx - 1) - 2 * COST
                trades.append((idx[ei], idx[i], ret, "stop")); eq *= (1 + ret); pos = None
            elif not np.isnan(tpx) and h[i] >= tpx:
                ret = (tpx / epx - 1) - 2 * COST
                trades.append((idx[ei], idx[i], ret, "target")); eq *= (1 + ret); pos = None
            elif i - ei >= MAXHOLD:
                ret = (c[i] / epx - 1) - 2 * COST
                trades.append((idx[ei], idx[i], ret, "time")); eq *= (1 + ret); pos = None
        if pos is None and enter[i] and i + 1 < len(df):
            epx = o[i + 1]
            tpx = target[i]
            if not np.isnan(tpx) and tpx <= epx:
                tpx = np.nan
            spx = epx * (1 - stop_pct) if stop_pct is not None else stop_abs[i]
            pos = (i + 1, epx, tpx, spx)
        curve.append(eq * (c[i] / pos[1] if pos else 1.0))
    return summarize(df, trades, curve)


# ---------- Card 3: fib_pullback_structural_stop (Round 4 signals, stop = L0) ----------

def fib_signals_structural(df):
    o, h, l, c = df["open"].values, df["high"].values, df["low"].values, df["close"].values
    n = len(df)
    sma200 = pd.Series(c).rolling(200).mean().values
    enter = np.zeros(n, dtype=bool)
    target = np.full(n, np.nan)
    stop = np.full(n, np.nan)
    swing_high, swing_low = confirmed_swings(h, l)
    L0 = H0 = None
    leg_used = False
    for i in range(n):
        if not np.isnan(swing_low[i]):
            if H0 is None or swing_low[i] < (L0 if L0 is not None else np.inf) or c[i] < (L0 or 0):
                L0 = swing_low[i]
        if not np.isnan(swing_high[i]):
            if L0 is not None and swing_high[i] > L0:
                H0 = swing_high[i]
                leg_used = False
        if L0 is None or H0 is None:
            continue
        if c[i] > H0 or c[i] < L0:
            H0 = None
            continue
        if leg_used or np.isnan(sma200[i]) or c[i] <= sma200[i]:
            continue
        ztop = H0 - 0.382 * (H0 - L0)
        zbot = H0 - 0.618 * (H0 - L0)
        reversal = (c[i] > o[i]) and (i > 0 and c[i] > c[i - 1])
        if l[i] <= ztop and zbot <= c[i] <= ztop and reversal:
            enter[i] = True
            target[i] = H0
            stop[i] = L0
            leg_used = True
    return enter, target, stop


# ---------- Card 2: support_resistance_flip ----------

def sr_flip_signals(df):
    h, l, c = df["high"].values, df["low"].values, df["close"].values
    n = len(df)
    swing_high, _ = confirmed_swings(h, l)
    conf = [(i, swing_high[i]) for i in range(n) if not np.isnan(swing_high[i])]  # (conf_bar, price)
    enter = np.zeros(n, dtype=bool)
    target = np.full(n, np.nan)
    stop = np.full(n, np.nan)

    def candidate_at(i):
        win = [(ci, p) for ci, p in conf if i - 119 <= ci <= i]
        for ci, p in reversed(win):  # most recently confirmed first
            cnt = sum(1 for _, q in win if abs(q / p - 1) <= 0.005)
            if cnt >= 3:
                return p
        return None

    def target_at(i, P, entry_ref):
        above = [p for ci, p in conf if ci <= i and p > P * 1.005]
        return min(above) if above else np.nan

    phase = "seek"
    P = None
    breakout_i = None
    for i in range(n):
        if phase == "seek":
            cand = candidate_at(i)
            if cand is not None:
                P = cand
                if c[i] > P:
                    phase = "retest"
                    breakout_i = i
        elif phase == "retest":
            if c[i] < P or i - breakout_i > 20:
                phase = "seek"; P = None; breakout_i = None
            elif l[i] <= P * 1.005 and l[i] >= P * 0.995 and c[i] >= P:
                enter[i] = True
                target[i] = target_at(i, P, c[i])
                stop[i] = P
                phase = "seek"; P = None; breakout_i = None
    return enter, target, stop


# ---------- Card 1: volume_profile_zone ----------

def volume_profile_signals(df):
    o, h, l, c = df["open"].values, df["high"].values, df["low"].values, df["close"].values
    v = df["volume"].values.astype(float)
    n = len(df)
    sma200 = pd.Series(c).rolling(200).mean().values
    swing_high, _ = confirmed_swings(h, l)
    inside = np.zeros(n, dtype=bool)
    hvn_bottoms = [[] for _ in range(n)]  # bottom edges of bar i's HVN buckets
    for i in range(59, n):
        lo = l[i - 59:i + 1].min(); hi = h[i - 59:i + 1].max()
        if hi <= lo:
            continue
        w = (hi - lo) / 20.0
        vol = np.zeros(20)
        for k in range(i - 59, i + 1):
            b = min(19, int((c[k] - lo) / w))
            vol[b] += v[k]
        top2 = sorted(range(20), key=lambda b: (-vol[b], b))[:2]
        b_today = min(19, int((c[i] - lo) / w))
        inside[i] = b_today in top2
        hvn_bottoms[i] = [lo + b * w for b in top2]
    enter = np.zeros(n, dtype=bool)
    target = np.full(n, np.nan)
    away = 0  # consecutive not-inside bars up to i-1, updated as we scan
    last_sh = np.nan  # most recent confirmed swing high price above close, tracked below
    for i in range(n):
        if i > 0:
            away = away + 1 if not inside[i - 1] else 0
        if (i >= 200 and inside[i] and not inside[i - 1] and away >= 10
                and not np.isnan(sma200[i]) and c[i] > sma200[i]):
            enter[i] = True
            cands = [b for b in hvn_bottoms[i] if b > c[i]]
            sh_above = [swing_high[k] for k in range(i + 1)
                        if not np.isnan(swing_high[k]) and swing_high[k] > c[i]]
            if sh_above:
                cands.append(sh_above[-1])  # latest confirmed (scan order = confirmation order)
            if cands:
                target[i] = min(cands)
    return enter, target


def main():
    out = {}
    # Card 3 — GBPJPY, SPY, QQQ exactly as Round 4
    for sym, fn in {"GBPJPY": "gbpjpy.csv", "SPY": "spy.us.csv", "QQQ": "qqq.us.csv"}.items():
        df = load(fn)
        enter, target, stop = fib_signals_structural(df)
        r = run_signals(df, enter, target, stop_abs=stop)
        out[f"{sym}|fib_pullback_structural_stop"] = r
        print(f"{sym:8s} fib_pullback_structural_stop ok={r['ok']} trades={r['trades']} total={r['total']:+.2%} "
              f"dd={r['maxdd']:.2%} h1={r['half1']:+.2%} h2={r['half2']:+.2%} win={r['win_rate']:.0%} "
              f"bh={r['bh_total']:+.2%} exits={r['exit_reasons']} why={r['why']}")
    # Card 2 — SPY, QQQ
    for sym, fn in {"SPY": "spy.us.csv", "QQQ": "qqq.us.csv"}.items():
        df = load(fn)
        enter, target, stop = sr_flip_signals(df)
        r = run_signals(df, enter, target, stop_abs=stop)
        out[f"{sym}|support_resistance_flip"] = r
        print(f"{sym:8s} support_resistance_flip      ok={r['ok']} trades={r['trades']} total={r['total']:+.2%} "
              f"dd={r['maxdd']:.2%} h1={r['half1']:+.2%} h2={r['half2']:+.2%} win={r['win_rate']:.0%} "
              f"bh={r['bh_total']:+.2%} exits={r['exit_reasons']} why={r['why']}")
    # Card 1 — SPY, QQQ (volume present in both CSVs)
    for sym, fn in {"SPY": "spy.us.csv", "QQQ": "qqq.us.csv"}.items():
        df = load(fn, with_volume=True)
        enter, target = volume_profile_signals(df)
        r = run_signals(df, enter, target, stop_pct=0.01)
        out[f"{sym}|volume_profile_zone"] = r
        print(f"{sym:8s} volume_profile_zone          ok={r['ok']} trades={r['trades']} total={r['total']:+.2%} "
              f"dd={r['maxdd']:.2%} h1={r['half1']:+.2%} h2={r['half2']:+.2%} win={r['win_rate']:.0%} "
              f"bh={r['bh_total']:+.2%} exits={r['exit_reasons']} why={r['why']}")
    json.dump(out, open(os.path.join(HERE, "round5_results.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
