"""Round 9 backtest: Card A fib_touch_extension (4H) + Card B fib_pullback_hybrid (5M).
Pre-registered Dec 17, 2026 (strategy-cards-round9.md, LOCKED).
Implementation choices: round9_implementation_notes.md — written before this run.

Signals on BID bars; entries fill on ASK, exits on BID (real spread is the cost).
Fractals/leg machine inherited from Round 4. Stop checked before target in every bar.
"""
import json, os, glob
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.expanduser("~/workspace/trading-desk/intraday-cache/m1/Forex/Crosses/GBP-JPY")
STOP = 0.01
GAP_HOURS = 12.0
TMP = "/tmp/round9_resampled"
os.makedirs(TMP, exist_ok=True)


# ---------- data ----------
def resample_side(side, rule, tag):
    out = os.path.join(TMP, f"{tag}_{side}.parquet")
    if os.path.exists(out):
        return pd.read_parquet(out)
    parts = []
    for fn in sorted(glob.glob(os.path.join(CACHE, side, "*.parquet"))):
        df = pd.read_parquet(fn)
        df = df.set_index("time").sort_index()
        r = df.resample(rule, label="left", closed="left").agg(
            {"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
        parts.append(r)
    full = pd.concat(parts)
    full = full[~full.index.duplicated(keep="first")].sort_index()
    full.to_parquet(out)
    return full


def daily_bid():
    out = os.path.join(TMP, "daily_BID.parquet")
    if os.path.exists(out):
        return pd.read_parquet(out)
    parts = []
    for fn in sorted(glob.glob(os.path.join(CACHE, "BID", "*.parquet"))):
        df = pd.read_parquet(fn).set_index("time").sort_index()
        parts.append(df.resample("1D", label="left", closed="left").agg(
            {"open": "first", "high": "max", "low": "min", "close": "last"}).dropna())
    full = pd.concat(parts)
    full = full[~full.index.duplicated(keep="first")].sort_index()
    full.to_parquet(out)
    return full


def bh_comparator(daily):
    files = sorted(glob.glob(os.path.join(CACHE, "BID", "*.parquet")))
    first = pd.read_parquet(files[0])["close"].iloc[0]
    last = pd.read_parquet(files[-1])["close"].iloc[-1]
    c = daily["close"]
    dd = float((c / c.cummax() - 1).min())
    total = float(last / first - 1)
    return dict(bh_total=round(total, 4), bh_maxdd=round(dd, 4),
                bh_ratio=round(total / abs(dd), 4) if dd else 0.0)


# ---------- shared signal machinery ----------
def swing_arrays(h, l):
    """Known-at-bar-i swing values (center i-2), Round 4 convention."""
    n = len(h)
    sh = np.full(n, np.nan); sl = np.full(n, np.nan)
    if n < 5:
        return sh, sl
    hw = np.lib.stride_tricks.sliding_window_view(h, 5)
    lw = np.lib.stride_tricks.sliding_window_view(l, 5)
    centers = np.arange(2, n - 2)
    is_h = h[2:n - 2] == hw.max(axis=1)
    is_l = l[2:n - 2] == lw.min(axis=1)
    sh[centers[is_h] + 2] = h[centers[is_h]]
    sl[centers[is_l] + 2] = l[centers[is_l]]
    return sh, sl


def stats_and_gate(trades, curve, idx, bh, window_years):
    eq = float(curve.iloc[-1]) if len(curve) else 1.0
    total = eq - 1.0
    dd = float((curve / curve.cummax() - 1).min()) if len(curve) else 0.0
    mid = idx[0] + (idx[-1] - idx[0]) / 2
    h1t = [t for t in trades if t["entry_time"] < mid]
    h2t = [t for t in trades if t["entry_time"] >= mid]
    h1 = float(np.prod([1 + t["ret"] for t in h1t]) - 1) if h1t else 0.0
    h2 = float(np.prod([1 + t["ret"] for t in h2t]) - 1) if h2t else 0.0
    ratio = total / abs(dd) if dd else 0.0
    wins = [t for t in trades if t["ret"] > 0]
    cagr = (eq ** (1 / window_years) - 1) if eq > 0 else -1.0
    gate = {
        "trades>=30": len(trades) >= 30,
        "total>0": total > 0,
        "both_halves>0": (h1 > 0 and h2 > 0),
        "ret/dd>=buyhold": ratio >= bh["bh_ratio"],
    }
    why = []
    if not gate["trades>=30"]: why.append(f"only {len(trades)} trades (<30)")
    if not gate["total>0"]: why.append("negative total return")
    if not gate["both_halves>0"]: why.append(f"not profitable in both halves ({h1:.1%} / {h2:.1%})")
    if not gate["ret/dd>=buyhold"]: why.append("less return per unit of drawdown than buy and hold")
    reasons = {}
    for t in trades: reasons[t["reason"]] = reasons.get(t["reason"], 0) + 1
    fmt = lambda t: dict(entry=str(t["entry_time"]), exit=str(t["exit_time"]),
                         ret=round(t["ret"], 4), reason=t["reason"])
    return dict(ok=not why, why=why, gate=gate, trades=len(trades),
                total=round(total, 4), cagr=round(float(cagr), 4), maxdd=round(dd, 4),
                ratio=round(ratio, 4),
                half1=round(h1, 4), half2=round(h2, 4),
                win_rate=round(len(wins) / len(trades), 3) if trades else 0,
                avg_trade=round(float(np.mean([t["ret"] for t in trades])), 4) if trades else 0,
                exit_reasons=reasons,
                years=f"{idx[0]}..{idx[-1]}",
                worst=[fmt(t) for t in sorted(trades, key=lambda x: x["ret"])[:5]],
                last_trades=[fmt(t) for t in trades[-8:]])


# ---------- Card A ----------
def run_card_a(bid, ask, bh):
    o = bid["open"].values; h = bid["high"].values; l = bid["low"].values; c = bid["close"].values
    ask_low = ask["low"].values
    idx = bid.index
    n = len(bid)
    sh, sl = swing_arrays(h, l)
    times = idx.values
    gap = np.zeros(n, dtype=bool)
    gap[1:] = (np.diff(times).astype("timedelta64[h]").astype(float) > GAP_HOURS)

    L0 = H0 = None; leg_used = False
    pos = None  # dict(entry_i, entry_time, entry_px, remaining, locked_ret, partial_done, fills, reason_marks)
    trades, curve = [], np.empty(n)
    eq = 1.0

    def close_out(p, when, final_reason):
        ret = p["locked_ret"] + p["remaining"] * p["open_ret"]
        trades.append(dict(entry_time=p["entry_time"], exit_time=when, ret=ret, reason=final_reason))
        return ret

    for i in range(n):
        if gap[i]:
            L0 = H0 = None; leg_used = False
        # swings / leg (Round 4 rules)
        if not np.isnan(sl[i]):
            if H0 is None or (L0 is not None and sl[i] < L0) or (L0 is not None and c[i] < L0) or L0 is None:
                if H0 is None or L0 is None or sl[i] < L0 or c[i] < L0:
                    L0 = sl[i]
        if not np.isnan(sh[i]):
            if L0 is not None and sh[i] > L0:
                H0 = sh[i]; leg_used = False
        leg_dead = False
        if L0 is not None and H0 is not None and (c[i] > H0 or c[i] < L0):
            H0 = None; leg_dead = True

        # manage open position (also on its entry bar, handled below by flag)
        if pos is not None:
            stop_px = pos["entry_px"] * (1 - STOP)
            leg_len = pos["H0"] - pos["L0"]
            ext27 = pos["H0"] + 0.27 * leg_len
            ext618 = pos["H0"] + 0.618 * leg_len
            done = False
            if l[i] <= stop_px:  # stop first
                pos["open_ret"] = stop_px / pos["entry_px"] - 1
                r = close_out(pos, idx[i], "ext27_then_stop" if pos["partial_done"] else "stop")
                eq *= (1 + r); pos = None; done = True
            else:
                if not pos["partial_done"] and h[i] >= ext27:
                    pos["locked_ret"] += 0.8 * (ext27 / pos["entry_px"] - 1)
                    pos["remaining"] = 0.2; pos["partial_done"] = True
                    pos["fills"].append("ext27")
                if pos is not None and pos["remaining"] > 0 and h[i] >= ext618:
                    pos["open_ret"] = ext618 / pos["entry_px"] - 1
                    r = close_out(pos, idx[i], "ext27+runner")
                    eq *= (1 + r); pos = None; done = True
                if pos is not None and idx[i] >= pos["deadline"]:
                    pos["open_ret"] = c[i] / pos["entry_px"] - 1
                    r = close_out(pos, idx[i], "ext27_then_time" if pos["partial_done"] else "time")
                    eq *= (1 + r); pos = None; done = True
            _ = done

        # entry (touch on ASK)
        if pos is None and not leg_dead and L0 is not None and H0 is not None and not leg_used:
            ztop = H0 - 0.382 * (H0 - L0)
            if ask_low[i] <= ztop:
                pos = dict(entry_i=i, entry_time=idx[i], entry_px=ztop, L0=L0, H0=H0,
                           remaining=1.0, locked_ret=0.0, open_ret=0.0, partial_done=False,
                           fills=[], deadline=idx[i] + pd.Timedelta(days=5))
                leg_used = True
                # exits live on the entry bar too, stop before target
                stop_px = ztop * (1 - STOP)
                leg_len = H0 - L0
                ext27 = H0 + 0.27 * leg_len; ext618 = H0 + 0.618 * leg_len
                if l[i] <= stop_px:
                    pos["open_ret"] = stop_px / ztop - 1
                    r = close_out(pos, idx[i], "stop")
                    eq *= (1 + r); pos = None
                else:
                    if h[i] >= ext27:
                        pos["locked_ret"] += 0.8 * (ext27 / ztop - 1)
                        pos["remaining"] = 0.2; pos["partial_done"] = True
                        pos["fills"].append("ext27")
                    if pos is not None and pos["remaining"] > 0 and h[i] >= ext618:
                        pos["open_ret"] = ext618 / ztop - 1
                        r = close_out(pos, idx[i], "ext27+runner")
                        eq *= (1 + r); pos = None

        # mark to market
        if pos is not None:
            unreal = pos["locked_ret"] + pos["remaining"] * (c[i] / pos["entry_px"] - 1)
            curve[i] = eq * (1 + unreal)
        else:
            curve[i] = eq

    if pos is not None:
        pos["open_ret"] = c[-1] / pos["entry_px"] - 1
        r = close_out(pos, idx[-1], "open_at_end")
        eq *= (1 + r); curve[-1] = eq

    curve_s = pd.Series(curve, index=idx)
    years = (idx[-1] - idx[0]).days / 365.25
    return stats_and_gate(trades, curve_s, idx, bh, years)


# ---------- Card B ----------
def run_card_b(bid, ask, daily, bh):
    o = bid["open"].values; h = bid["high"].values; l = bid["low"].values; c = bid["close"].values
    ask_open = ask["open"].values
    idx = bid.index
    n = len(bid)
    sh, sl = swing_arrays(h, l)
    times = idx.values
    gap = np.zeros(n, dtype=bool)
    gap[1:] = (np.diff(times).astype("timedelta64[h]").astype(float) > GAP_HOURS)

    # regime: last completed UTC day before the bar's date
    d_close = daily["close"]
    sma200 = d_close.rolling(200).mean()
    d_mid = daily.index.values  # midnight timestamps
    bar_mid = idx.normalize().values
    pos_in_daily = np.searchsorted(d_mid, bar_mid, side="left") - 1
    dc = d_close.values; ds = sma200.values
    regime = np.zeros(n, dtype=bool)
    valid = pos_in_daily >= 0
    pi = np.where(valid, pos_in_daily, 0)
    regime[valid] = (~np.isnan(ds[pi[valid]])) & (dc[pi[valid]] > ds[pi[valid]])

    # NY session window at fill bar (16:00-18:00 America/New_York)
    ny = idx.tz_convert("America/New_York")
    ny_min = (ny.hour * 60 + ny.minute).values
    in_rollover = (ny_min >= 16 * 60) & (ny_min < 18 * 60)

    L0 = H0 = None; leg_used = False
    pos = None
    pending = None  # (target H0) signalled last bar
    trades, curve = [], np.empty(n)
    eq = 1.0

    for i in range(n):
        # (0) execute pending fill at this bar's ASK open
        if pos is None and pending is not None:
            if not in_rollover[i]:
                pos = dict(entry_time=idx[i], entry_px=ask_open[i], target=pending,
                           deadline=idx[i] + pd.Timedelta(days=5))
                leg_used = True
            pending = None

        if gap[i]:
            L0 = H0 = None; leg_used = False
        if not np.isnan(sl[i]):
            if H0 is None or L0 is None or sl[i] < L0 or c[i] < L0:
                L0 = sl[i]
        if not np.isnan(sh[i]):
            if L0 is not None and sh[i] > L0:
                H0 = sh[i]; leg_used = False
        leg_dead = False
        if L0 is not None and H0 is not None and (c[i] > H0 or c[i] < L0):
            H0 = None; leg_dead = True

        # exits (live from entry bar)
        if pos is not None:
            stop_px = pos["entry_px"] * (1 - STOP)
            if l[i] <= stop_px:
                ret = stop_px / pos["entry_px"] - 1
                trades.append(dict(entry_time=pos["entry_time"], exit_time=idx[i], ret=ret, reason="stop"))
                eq *= (1 + ret); pos = None
            elif h[i] >= pos["target"]:
                ret = pos["target"] / pos["entry_px"] - 1
                trades.append(dict(entry_time=pos["entry_time"], exit_time=idx[i], ret=ret, reason="target"))
                eq *= (1 + ret); pos = None
            elif idx[i] >= pos["deadline"]:
                ret = c[i] / pos["entry_px"] - 1
                trades.append(dict(entry_time=pos["entry_time"], exit_time=idx[i], ret=ret, reason="time"))
                eq *= (1 + ret); pos = None

        # signal: reversal close, only while flat, no pending already
        if pos is None and pending is None and not leg_dead and L0 is not None and H0 is not None \
                and not leg_used and regime[i] and i + 1 < n:
            ztop = H0 - 0.382 * (H0 - L0)
            zbot = H0 - 0.618 * (H0 - L0)
            reversal = (c[i] > o[i]) and (i > 0 and c[i] > c[i - 1])
            if l[i] <= ztop and zbot <= c[i] <= ztop and reversal:
                pending = H0

        curve[i] = eq * (c[i] / pos["entry_px"]) if pos is not None else eq

    if pos is not None:
        ret = c[-1] / pos["entry_px"] - 1
        trades.append(dict(entry_time=pos["entry_time"], exit_time=idx[-1], ret=ret, reason="open_at_end"))
        eq *= (1 + ret); curve[-1] = eq

    curve_s = pd.Series(curve, index=idx)
    years = (idx[-1] - idx[0]).days / 365.25
    return stats_and_gate(trades, curve_s, idx, bh, years)


def main():
    daily = daily_bid()
    bh = bh_comparator(daily)
    print("buy&hold:", bh, flush=True)

    bid4 = resample_side("BID", "4h", "4h"); ask4 = resample_side("ASK", "4h", "4h")
    ask4 = ask4.reindex(bid4.index)
    print(f"4H bars: {len(bid4)}", flush=True)
    ra = run_card_a(bid4, ask4, bh)
    print("Card A:", {k: ra[k] for k in ("ok", "trades", "total", "cagr", "maxdd", "half1", "half2", "win_rate")}, ra["why"], flush=True)

    bid5 = resample_side("BID", "5min", "5m"); ask5 = resample_side("ASK", "5min", "5m")
    ask5 = ask5.reindex(bid5.index)
    print(f"5M bars: {len(bid5)}", flush=True)
    rb = run_card_b(bid5, ask5, daily, bh)
    print("Card B:", {k: rb[k] for k in ("ok", "trades", "total", "cagr", "maxdd", "half1", "half2", "win_rate")}, rb["why"], flush=True)

    out = {"GBPJPY|fib_touch_extension": dict(strategy="fib_touch_extension", timeframe="4H", **ra, **bh),
           "GBPJPY|fib_pullback_hybrid": dict(strategy="fib_pullback_hybrid", timeframe="5M", **rb, **bh)}
    json.dump(out, open(os.path.join(HERE, "round9_results.json"), "w"), indent=1)
    print("wrote round9_results.json", flush=True)


if __name__ == "__main__":
    main()
