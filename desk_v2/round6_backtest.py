"""Round 6 backtests: rsi2_pullback, faber_trend, dual_momentum.
Pre-registered cards: strategy-cards-round6.md (approved Dec 15, 2026 by Destin,
gate split applied). Implementation choices fixed BEFORE running:
round6_implementation_notes.md.

Gate split:
- Trade card (rsi2_pullback): old gate — 30+ trades, total > 0, profitable in
  both halves (trades by entry date), total/|DD| >= buy-and-hold's.
- Allocation cards (faber_trend, dual_momentum): both halves positive
  (equity-curve halves), |DD| <= 20%, CAGR/|DD| >= buy-and-hold CAGR/|DD|
  same market/period (dual momentum judged vs QQQ buy-and-hold). No 1% stop.
Costs 0.05%/side (allocation: per switch leg), long only, no leverage.
paper_state.json is NOT touched by this script.
"""
import json, os
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
COST = 0.0005
STOP = 0.01


def load(fn):
    df = pd.read_csv(os.path.join(HERE, "data", fn), parse_dates=["Date"])
    df.columns = [c.lower() for c in df.columns]
    return df.set_index("date").sort_index()[["open", "high", "low", "close"]].dropna()


def years_of(idx):
    return (idx[-1] - idx[0]).days / 365.25


def cagr(total, years):
    if 1 + total <= 0:
        return -1.0
    return float((1 + total) ** (1 / years) - 1)


def bh_stats(df):
    """Buy-and-hold over the full period: total, CAGR, DD, CAGR/DD, curve halves."""
    c = df["close"].values
    idx = df.index
    yrs = years_of(idx)
    total = float(c[-1] / c[0] - 1)
    cg = cagr(total, yrs)
    dd = float((pd.Series(c, index=idx) / pd.Series(c, index=idx).cummax() - 1).min())
    m = len(c) // 2
    h1 = float(c[m - 1] / c[0] - 1)
    h2 = float(c[-1] / c[m - 1] - 1)
    return dict(bh_total=round(total, 4), bh_cagr=round(cg, 4), bh_maxdd=round(dd, 4),
                bh_cagr_dd=round(cg / abs(dd), 4) if dd else 0.0,
                bh_half1=round(h1, 4), bh_half2=round(h2, 4))


# ---------- Card 1: rsi2_pullback (TRADE card) ----------

def wilder_rsi(c, period=2):
    n = len(c)
    rsi = np.full(n, np.nan)
    diff = np.diff(c)  # diff[i-1] is the change into bar i
    gains = np.where(diff > 0, diff, 0.0)
    losses = np.where(diff < 0, -diff, 0.0)
    if n <= period:
        return rsi
    avg_gain = gains[:period].mean()
    avg_loss = losses[:period].mean()
    def _rsi(ag, al):
        if al == 0:
            return 100.0 if ag > 0 else 50.0
        return 100 - 100 / (1 + ag / al)
    rsi[period] = _rsi(avg_gain, avg_loss)
    for i in range(period + 1, n):
        avg_gain = (avg_gain * (period - 1) + gains[i - 1]) / period
        avg_loss = (avg_loss * (period - 1) + losses[i - 1]) / period
        rsi[i] = _rsi(avg_gain, avg_loss)
    return rsi


def run_rsi2(df):
    o, l, c = df["open"].values, df["low"].values, df["close"].values
    idx = df.index
    n = len(df)
    sma200 = pd.Series(c).rolling(200).mean().values
    sma5 = pd.Series(c).rolling(5).mean().values
    rsi = wilder_rsi(c, 2)
    enter = np.zeros(n, dtype=bool)
    for i in range(n):
        if not np.isnan(sma200[i]) and not np.isnan(rsi[i]):
            enter[i] = (c[i] > sma200[i]) and (rsi[i] < 10)
    trades, eq, curve = [], 1.0, []
    pos = None  # (entry_i, entry_px)
    for i in range(n):
        if pos is not None:
            ei, epx = pos
            stop_px = epx * (1 - STOP)
            if l[i] <= stop_px:
                ret = (stop_px / epx - 1) - 2 * COST
                trades.append((idx[ei], idx[i], ret, "stop")); eq *= (1 + ret); pos = None
            elif (not np.isnan(sma5[i]) and c[i] > sma5[i]) or i - ei >= 10:
                reason = "signal" if (not np.isnan(sma5[i]) and c[i] > sma5[i]) else "time"
                ret = (c[i] / epx - 1) - 2 * COST
                trades.append((idx[ei], idx[i], ret, reason)); eq *= (1 + ret); pos = None
        if pos is None and enter[i] and i + 1 < n:
            pos = (i + 1, o[i + 1])
        curve.append(eq * (c[i] / pos[1] if pos else 1.0))
    curve = pd.Series(curve, index=idx)
    bh = bh_stats(df)
    yrs = years_of(idx)
    dd = float((curve / curve.cummax() - 1).min())
    mid = idx[len(idx) // 2]
    h1 = float(np.prod([1 + t[2] for t in trades if t[0] < mid]) - 1) if any(t[0] < mid for t in trades) else 0.0
    h2 = float(np.prod([1 + t[2] for t in trades if t[0] >= mid]) - 1) if any(t[0] >= mid for t in trades) else 0.0
    wins = [t[2] for t in trades if t[2] > 0]
    total = float(np.prod([1 + t[2] for t in trades]) - 1) if trades else 0.0
    cg = cagr(total, yrs)
    ratio = total / abs(dd) if dd else 0.0
    bh_ratio = bh["bh_total"] / abs(bh["bh_maxdd"]) if bh["bh_maxdd"] else 0.0
    why = []
    if len(trades) < 30: why.append(f"only {len(trades)} trades (<30)")
    if total <= 0: why.append("negative total return")
    if h1 <= 0 or h2 <= 0: why.append(f"not profitable in both halves ({h1:.1%} / {h2:.1%})")
    if ratio < bh_ratio: why.append("less return per unit of drawdown than buy and hold")
    reasons = {}
    for t in trades: reasons[t[3]] = reasons.get(t[3], 0) + 1
    return dict(gate_type="trade (old gate)", ok=not why, why=why, trades=len(trades),
                total=round(total, 4), cagr=round(cg, 4), maxdd=round(dd, 4),
                half1=round(h1, 4), half2=round(h2, 4),
                win_rate=round(len(wins) / len(trades), 3) if trades else 0,
                avg_trade=round(float(np.mean([t[2] for t in trades])), 4) if trades else 0,
                ratio=round(ratio, 4), bh_ratio=round(bh_ratio, 4), **bh,
                exit_reasons=reasons, years=f"{idx[0].date()}..{idx[-1].date()}",
                worst=[dict(entry=str(t[0].date()), exit=str(t[1].date()), ret=round(t[2], 4), reason=t[3])
                       for t in sorted(trades, key=lambda x: x[2])[:5]],
                last_trades=[dict(entry=str(t[0].date()), exit=str(t[1].date()), ret=round(t[2], 4), reason=t[3])
                             for t in trades[-8:]])


# ---------- Allocation engine (Cards 2 & 3) ----------

def month_end_indices(idx):
    """Bar indices that are the last trading bar of each calendar month."""
    ym = [(d.year, d.month) for d in idx]
    return [i for i in range(len(idx)) if i == len(idx) - 1 or ym[i + 1] != ym[i]]


def alloc_summarize(curve, idx, switches, spells, open_spell, exposure_fields, bh_gate):
    curve = np.asarray(curve, dtype=float)
    yrs = years_of(idx)
    total = float(curve[-1] - 1)
    cg = cagr(total, yrs)
    dd = float((pd.Series(curve, index=idx) / pd.Series(curve, index=idx).cummax() - 1).min())
    m = len(curve) // 2
    h1 = float(curve[m - 1] - 1)
    h2 = float(curve[-1] / curve[m - 1] - 1)
    ratio = cg / abs(dd) if dd else (float("inf") if cg > 0 else 0.0)
    wins = [s[2] for s in spells if s[2] > 0]
    why = []
    if h1 <= 0 or h2 <= 0: why.append(f"not profitable in both halves ({h1:.1%} / {h2:.1%})")
    if abs(dd) > 0.20: why.append(f"max drawdown {dd:.1%} exceeds the 20% allocation cap")
    if ratio < bh_gate["bh_cagr_dd"]: why.append(
        f"CAGR/DD {ratio:.2f} below buy-and-hold's {bh_gate['bh_cagr_dd']:.2f}")
    return dict(gate_type="allocation (gate split)", ok=not why, why=why,
                spells=len(spells), switches=int(switches), open_spell=bool(open_spell),
                total=round(total, 4), cagr=round(cg, 4), maxdd=round(dd, 4),
                cagr_dd=round(float(ratio), 4) if np.isfinite(ratio) else None,
                half1=round(h1, 4), half2=round(h2, 4),
                win_rate=round(len(wins) / len(spells), 3) if spells else 0,
                avg_spell=round(float(np.mean([s[2] for s in spells])), 4) if spells else 0,
                **exposure_fields,
                years=f"{idx[0].date()}..{idx[-1].date()}",
                worst_spells=[dict(entry=str(s[0].date()), exit=str(s[1].date()), ret=round(s[2], 4),
                                    asset=s[3]) for s in sorted(spells, key=lambda x: x[2])[:5]],
                last_spells=[dict(entry=str(s[0].date()), exit=str(s[1].date()), ret=round(s[2], 4),
                                  asset=s[3]) for s in spells[-8:]])


def run_faber(df):
    o, c = df["open"].values, df["close"].values
    idx = df.index
    n = len(df)
    me = month_end_indices(idx)
    me_closes = c[me]
    decisions = {}  # effective bar -> target invested (bool)
    for k, bar in enumerate(me):
        if k >= 9:
            sma10 = me_closes[k - 9:k + 1].mean()
            if bar + 1 < n:
                decisions[bar + 1] = bool(me_closes[k] > sma10)
    cash, shares = 1.0, 0.0
    invested = False
    switches = 0
    invested_days = 0
    spells = []
    spell_eq_before = None
    spell_entry = None
    curve = []
    for i in range(n):
        if i in decisions and decisions[i] != invested:
            target = decisions[i]
            if invested and not target:
                cash = shares * o[i] * (1 - COST)
                shares = 0.0
                spells.append((spell_entry, idx[i], cash / spell_eq_before - 1, "self"))
                invested = False
            elif target and not invested:
                spell_eq_before = cash
                spell_entry = idx[i]
                shares = cash * (1 - COST) / o[i]
                cash = 0.0
                invested = True
            switches += 1
        if shares > 0:
            invested_days += 1
        curve.append(cash + shares * c[i])
    bh = bh_stats(df)
    exp = dict(exposure=round(invested_days / n, 4))
    return alloc_summarize(curve, idx, switches, spells, shares > 0, exp, bh) | bh


def run_dual_momentum(df_q, df_g):
    idx = df_q.index
    assert idx.equals(df_g.index), "QQQ/GLD calendars differ"
    n = len(idx)
    opens = {"QQQ": df_q["open"].values, "GLD": df_g["open"].values}
    closes = {"QQQ": df_q["close"].values, "GLD": df_g["close"].values}
    me = month_end_indices(idx)
    me_closes = {a: closes[a][me] for a in closes}
    decisions = {}  # effective bar -> target asset or None
    for k, bar in enumerate(me):
        if k >= 12:
            rets = {a: me_closes[a][k] / me_closes[a][k - 12] - 1 for a in closes}
            best = "QQQ" if rets["QQQ"] >= rets["GLD"] else "GLD"
            if bar + 1 < n:
                decisions[bar + 1] = best if rets[best] > 0 else None
    cash, shares = 1.0, 0.0
    held = None
    switches = 0
    days = {"QQQ": 0, "GLD": 0, "cash": 0}
    spells = []
    spell_eq_before = None
    spell_entry = None
    curve = []
    for i in range(n):
        if i in decisions and decisions[i] != held:
            target = decisions[i]
            if held is not None:
                cash = shares * opens[held][i] * (1 - COST)
                shares = 0.0
                spells.append((spell_entry, idx[i], cash / spell_eq_before - 1, held))
                held = None
            if target is not None:
                spell_eq_before = cash
                spell_entry = idx[i]
                shares = cash * (1 - COST) / opens[target][i]
                cash = 0.0
                held = target
            switches += 1
        days[held if held is not None else "cash"] += 1
        curve.append(cash + (shares * closes[held][i] if held is not None else 0.0))
    bh_q = bh_stats(df_q)
    bh_g = bh_stats(df_g)
    exp = dict(exposure=round((days["QQQ"] + days["GLD"]) / n, 4),
               exposure_qqq=round(days["QQQ"] / n, 4),
               exposure_gld=round(days["GLD"] / n, 4),
               exposure_cash=round(days["cash"] / n, 4))
    out = alloc_summarize(curve, idx, switches, spells, held is not None, exp, bh_q)
    out |= dict(bh_gate_against="QQQ",
                qqq_bh_total=bh_q["bh_total"], qqq_bh_cagr=bh_q["bh_cagr"],
                qqq_bh_maxdd=bh_q["bh_maxdd"], qqq_bh_cagr_dd=bh_q["bh_cagr_dd"],
                gld_bh_total=bh_g["bh_total"], gld_bh_cagr=bh_g["bh_cagr"],
                gld_bh_maxdd=bh_g["bh_maxdd"], gld_bh_cagr_dd=bh_g["bh_cagr_dd"],
                bh_total=bh_q["bh_total"], bh_cagr=bh_q["bh_cagr"],
                bh_maxdd=bh_q["bh_maxdd"], bh_cagr_dd=bh_q["bh_cagr_dd"])
    return out


def main():
    out = {}
    for sym, fn in {"SPY": "spy.us.csv", "QQQ": "qqq.us.csv"}.items():
        df = load(fn)
        r = run_rsi2(df)
        out[f"{sym}|rsi2_pullback"] = r
        print(f"{sym:8s} rsi2_pullback  ok={r['ok']} trades={r['trades']} total={r['total']:+.2%} "
              f"cagr={r['cagr']:+.2%} dd={r['maxdd']:.2%} h1={r['half1']:+.2%} h2={r['half2']:+.2%} "
              f"win={r['win_rate']:.0%} bh={r['bh_total']:+.2%} why={r['why']}")
    dfs = {}
    for sym, fn in {"SPY": "spy.us.csv", "QQQ": "qqq.us.csv", "GLD": "gld.us.csv"}.items():
        dfs[sym] = load(fn)
        r = run_faber(dfs[sym])
        out[f"{sym}|faber_trend"] = r
        print(f"{sym:8s} faber_trend    ok={r['ok']} spells={r['spells']} switches={r['switches']} "
              f"total={r['total']:+.2%} cagr={r['cagr']:+.2%} dd={r['maxdd']:.2%} "
              f"h1={r['half1']:+.2%} h2={r['half2']:+.2%} win={r['win_rate']:.0%} exp={r['exposure']:.0%} "
              f"bh_cagr={r['bh_cagr']:+.2%} why={r['why']}")
    r = run_dual_momentum(dfs["QQQ"], dfs["GLD"])
    out["QQQ-GLD|dual_momentum"] = r
    print(f"{'QQQ/GLD':8s} dual_momentum  ok={r['ok']} spells={r['spells']} switches={r['switches']} "
          f"total={r['total']:+.2%} cagr={r['cagr']:+.2%} dd={r['maxdd']:.2%} "
          f"h1={r['half1']:+.2%} h2={r['half2']:+.2%} win={r['win_rate']:.0%} "
          f"exp={r['exposure']:.0%} (QQQ {r['exposure_qqq']:.0%} / GLD {r['exposure_gld']:.0%} / cash {r['exposure_cash']:.0%}) "
          f"why={r['why']}")
    json.dump(out, open(os.path.join(HERE, "round6_results.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
