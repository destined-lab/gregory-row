"""Round 8 backtest: dual_momentum_weekly_exit.
Pre-registered card: strategy-cards-round8.md (approved Dec 15, 2026 by Destin).
Implementation choices fixed BEFORE running: round8_implementation_notes.md.

ONE card: Round 6 dual momentum monthly selection (QQQ vs GLD, trailing
12-month return, higher one if > 0 else cash, next open) + a WEEKLY exit
overlay: at each week-end close, if the held asset's close is at or below
its trend line — the 10-month SMA of month-end closes from the most recent
month-end (the Round 7 faber_weekly construction) — exit to cash at the
next open. Re-entry only at the next monthly check; entries unfiltered.

Gate = allocation gate (unchanged from Rounds 6-7): both halves positive,
|max DD| <= 20%, CAGR/|DD| >= QQQ buy-and-hold CAGR/|DD|, switches +
exposure reported, no 30-trade rule, no 1% stop. Costs 0.05% per switch
leg, long only. Engine conventions (shares model, spells, halves,
exposure) copied from round7_backtest.py so numbers are comparable.
paper_state.json and OPERATING_MODEL.md are NOT touched by this script.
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


def trend_line_series(closes_arr, me):
    """Step-function 10-month SMA of month-end closes (faber_weekly construction).
    ref[i] = mean of the 10 month-end closes ending at the most recent
    month-end <= i; NaN until 10 month-end closes exist."""
    n = len(closes_arr)
    me_closes = closes_arr[me]
    ref = np.full(n, np.nan)
    k = -1
    for i in range(n):
        while k + 1 < len(me) and me[k + 1] <= i:
            k += 1
        if k >= 9:
            ref[i] = me_closes[k - 9:k + 1].mean()
    return ref


def run_dual_momentum_weekly_exit(df_q, df_g):
    idx = df_q.index
    assert idx.equals(df_g.index), "QQQ/GLD calendars differ"
    n = len(idx)
    opens = {"QQQ": df_q["open"].values, "GLD": df_g["open"].values}
    closes = {"QQQ": df_q["close"].values, "GLD": df_g["close"].values}
    me = month_end_indices(idx)
    me_closes = {a: closes[a][me] for a in closes}
    week_ends = set(week_end_indices(idx))
    trend = {a: trend_line_series(closes[a], me) for a in closes}
    # monthly target decided at each eligible month-end bar (Round 6 rule, unchanged)
    monthly_target_at = {}
    for k, bar in enumerate(me):
        if k >= 12:
            rets = {a: me_closes[a][k] / me_closes[a][k - 12] - 1 for a in closes}
            best = "QQQ" if rets["QQQ"] >= rets["GLD"] else "GLD"
            monthly_target_at[bar] = best if rets[best] > 0 else None

    cash, shares = 1.0, 0.0
    held = None
    switches = 0
    switches_monthly = 0
    switches_weekly_exit = 0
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
                    switches_weekly_exit += 1
        days[held if held is not None else "cash"] += 1
        curve.append(cash + (shares * closes[held][i] if held is not None else 0.0))
        # decide at close i, effective next open
        if i + 1 < n:
            overlay = (i in week_ends and held is not None
                       and not np.isnan(trend[held][i])
                       and closes[held][i] <= trend[held][i])
            if i in monthly_target_at:
                mt = monthly_target_at[i]
                if mt != held:
                    pending = (mt, "monthly")
                elif overlay:
                    pending = (None, "weekly_exit")
            elif overlay:
                pending = (None, "weekly_exit")
    bh_q = bh_stats(df_q)
    bh_g = bh_stats(df_g)
    exp = dict(exposure=round((days["QQQ"] + days["GLD"]) / n, 4),
               exposure_qqq=round(days["QQQ"] / n, 4),
               exposure_gld=round(days["GLD"] / n, 4),
               exposure_cash=round(days["cash"] / n, 4))
    extra = dict(switches_monthly=int(switches_monthly),
                 switches_weekly_exit=int(switches_weekly_exit))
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
    df_q = load("qqq.us.csv")
    df_g = load("gld.us.csv")
    r = run_dual_momentum_weekly_exit(df_q, df_g)
    out = {"QQQ-GLD|dual_momentum_weekly_exit": r}
    print(f"{'QQQ/GLD':8s} dm_weekly_exit ok={r['ok']} spells={r['spells']} switches={r['switches']} "
          f"(monthly {r['switches_monthly']} / weekly-exit {r['switches_weekly_exit']}) "
          f"total={r['total']:+.2%} cagr={r['cagr']:+.2%} dd={r['maxdd']:.2%} cagr_dd={r['cagr_dd']} "
          f"h1={r['half1']:+.2%} h2={r['half2']:+.2%} win={r['win_rate']:.0%} "
          f"exp={r['exposure']:.0%} (QQQ {r['exposure_qqq']:.0%} / GLD {r['exposure_gld']:.0%} / cash {r['exposure_cash']:.0%}) "
          f"bh_cagr_dd={r['bh_cagr_dd']} why={r['why']}")
    json.dump(out, open(os.path.join(HERE, "round8_results.json"), "w"), indent=1,
              default=lambda o: o.item() if hasattr(o, "item") else str(o))


if __name__ == "__main__":
    main()
