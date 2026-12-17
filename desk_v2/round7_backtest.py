"""Round 7 backtests: dual_momentum_daily_exit, faber_weekly, faber_daily.
Pre-registered cards: strategy-cards-round7.md (approved Dec 15, 2026 by Destin).
Implementation choices fixed BEFORE running: round7_implementation_notes.md.

Gate for ALL cards = allocation gate (unchanged from Round 6): both halves
positive (equity-curve halves), |max DD| <= 20%, CAGR/|DD| >= buy-and-hold
CAGR/|DD| same market/period (Card 1 judged vs QQQ buy-and-hold), switches +
exposure reported, no 30-trade rule, no 1% stop. Costs 0.05% per switch leg,
long only, no leverage. paper_state.json is NOT touched by this script.
Engine conventions (shares model, spells, halves, exposure) are copied from
round6_backtest.py so numbers are directly comparable.
"""
import json, os
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
COST = 0.0005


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


def month_end_indices(idx):
    ym = [(d.year, d.month) for d in idx]
    return [i for i in range(len(idx)) if i == len(idx) - 1 or ym[i + 1] != ym[i]]


def week_end_indices(idx):
    iso = idx.isocalendar()
    yw = [(int(y), int(w)) for y, w in zip(iso["year"], iso["week"])]
    return [i for i in range(len(idx)) if i == len(idx) - 1 or yw[i + 1] != yw[i]]


def alloc_summarize(curve, idx, switches, spells, open_spell, exposure_fields, bh_gate, extra=None):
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
    out = dict(gate_type="allocation (gate split)", ok=bool(not why), why=why,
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
    if extra:
        out.update(extra)
    return out


# ---------- Generic single-asset allocation runner (Faber variants) ----------

def run_single(df, decisions):
    """decisions: effective bar -> target invested (bool). Shares model, R6 conventions."""
    o, c = df["open"].values, df["close"].values
    idx = df.index
    n = len(df)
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


def faber_weekly_decisions(df):
    """Week-end close vs 10-month SMA of month-end closes (most recent month-end)."""
    c = df["close"].values
    idx = df.index
    n = len(df)
    me = month_end_indices(idx)
    me_closes = c[me]
    # reference SMA at each bar: from most recent month-end <= i, if >=10 month-ends exist
    ref = np.full(n, np.nan)
    k = -1  # index into me of most recent month-end <= i
    for i in range(n):
        while k + 1 < len(me) and me[k + 1] <= i:
            k += 1
        if k >= 9:
            ref[i] = me_closes[k - 9:k + 1].mean()
    decisions = {}
    for i in week_end_indices(idx):
        if not np.isnan(ref[i]) and i + 1 < n:
            decisions[i + 1] = bool(c[i] > ref[i])
    return decisions


def faber_daily_decisions(df):
    c = df["close"].values
    n = len(df)
    sma200 = pd.Series(c).rolling(200).mean().values
    decisions = {}
    for i in range(n):
        if not np.isnan(sma200[i]) and i + 1 < n:
            decisions[i + 1] = bool(c[i] > sma200[i])
    return decisions


# ---------- Card 1: dual_momentum_daily_exit ----------

def run_dual_momentum_daily_exit(df_q, df_g):
    idx = df_q.index
    assert idx.equals(df_g.index), "QQQ/GLD calendars differ"
    n = len(idx)
    opens = {"QQQ": df_q["open"].values, "GLD": df_g["open"].values}
    closes = {"QQQ": df_q["close"].values, "GLD": df_g["close"].values}
    sma200 = {a: pd.Series(closes[a]).rolling(200).mean().values for a in closes}
    me = month_end_indices(idx)
    me_set = set(me)
    me_closes = {a: closes[a][me] for a in closes}
    # monthly target decided at each eligible month-end bar (Round 6 rule, unchanged)
    monthly_target_at = {}  # decision bar -> target asset or None
    for k, bar in enumerate(me):
        if k >= 12:
            rets = {a: me_closes[a][k] / me_closes[a][k - 12] - 1 for a in closes}
            best = "QQQ" if rets["QQQ"] >= rets["GLD"] else "GLD"
            monthly_target_at[bar] = best if rets[best] > 0 else None

    cash, shares = 1.0, 0.0
    held = None
    switches = 0
    switches_monthly = 0
    switches_daily_exit = 0
    days = {"QQQ": 0, "GLD": 0, "cash": 0}
    spells = []
    spell_eq_before = None
    spell_entry = None
    curve = []
    pending = None  # (target_asset_or_None, cause) to execute at this bar's open
    for i in range(n):
        if pending is not None:
            target, cause = pending
            pending = None
            if target != held:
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
                if cause == "monthly":
                    switches_monthly += 1
                else:
                    switches_daily_exit += 1
        days[held if held is not None else "cash"] += 1
        curve.append(cash + (shares * closes[held][i] if held is not None else 0.0))
        # decide at close i, effective next open
        if i + 1 < n:
            overlay = (held is not None and not np.isnan(sma200[held][i])
                       and closes[held][i] < sma200[held][i])
            if i in monthly_target_at:
                mt = monthly_target_at[i]
                if mt != held:
                    pending = (mt, "monthly")
                elif overlay:
                    pending = (None, "daily_exit")
            elif overlay:
                pending = (None, "daily_exit")
    bh_q = bh_stats(df_q)
    bh_g = bh_stats(df_g)
    exp = dict(exposure=round((days["QQQ"] + days["GLD"]) / n, 4),
               exposure_qqq=round(days["QQQ"] / n, 4),
               exposure_gld=round(days["GLD"] / n, 4),
               exposure_cash=round(days["cash"] / n, 4))
    extra = dict(switches_monthly=int(switches_monthly),
                 switches_daily_exit=int(switches_daily_exit))
    out = alloc_summarize(curve, idx, switches, spells, held is not None, exp, bh_q, extra=extra)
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
    dfs = {sym: load(fn) for sym, fn in
           {"SPY": "spy.us.csv", "QQQ": "qqq.us.csv", "GLD": "gld.us.csv"}.items()}
    for sym in ["SPY", "QQQ"]:
        r = run_single(dfs[sym], faber_weekly_decisions(dfs[sym]))
        out[f"{sym}|faber_weekly"] = r
        print(f"{sym:8s} faber_weekly   ok={r['ok']} spells={r['spells']} switches={r['switches']} "
              f"total={r['total']:+.2%} cagr={r['cagr']:+.2%} dd={r['maxdd']:.2%} cagr_dd={r['cagr_dd']} "
              f"h1={r['half1']:+.2%} h2={r['half2']:+.2%} win={r['win_rate']:.0%} exp={r['exposure']:.0%} "
              f"bh_cagr_dd={r['bh_cagr_dd']} why={r['why']}")
        r = run_single(dfs[sym], faber_daily_decisions(dfs[sym]))
        out[f"{sym}|faber_daily"] = r
        print(f"{sym:8s} faber_daily    ok={r['ok']} spells={r['spells']} switches={r['switches']} "
              f"total={r['total']:+.2%} cagr={r['cagr']:+.2%} dd={r['maxdd']:.2%} cagr_dd={r['cagr_dd']} "
              f"h1={r['half1']:+.2%} h2={r['half2']:+.2%} win={r['win_rate']:.0%} exp={r['exposure']:.0%} "
              f"bh_cagr_dd={r['bh_cagr_dd']} why={r['why']}")
    r = run_dual_momentum_daily_exit(dfs["QQQ"], dfs["GLD"])
    out["QQQ-GLD|dual_momentum_daily_exit"] = r
    print(f"{'QQQ/GLD':8s} dm_daily_exit  ok={r['ok']} spells={r['spells']} switches={r['switches']} "
          f"(monthly {r['switches_monthly']} / daily-exit {r['switches_daily_exit']}) "
          f"total={r['total']:+.2%} cagr={r['cagr']:+.2%} dd={r['maxdd']:.2%} cagr_dd={r['cagr_dd']} "
          f"h1={r['half1']:+.2%} h2={r['half2']:+.2%} win={r['win_rate']:.0%} "
          f"exp={r['exposure']:.0%} (QQQ {r['exposure_qqq']:.0%} / GLD {r['exposure_gld']:.0%} / cash {r['exposure_cash']:.0%}) "
          f"why={r['why']}")
    json.dump(out, open(os.path.join(HERE, "round7_results.json"), "w"), indent=1,
              default=lambda o: o.item() if hasattr(o, "item") else str(o))


if __name__ == "__main__":
    main()
