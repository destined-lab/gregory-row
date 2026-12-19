"""Gregory Row — SPY faber_weekly paper runner. PAPER ONLY.

Implements EXACTLY the Round 7 Card 2 rule (strategy-cards-round7.md,
round7_implementation_notes.md) that PASSED the allocation gate Dec 15, 2026:

  - Week-end = last trading bar of the ISO calendar week.
  - Trend line = 10-month SMA of month-end closes, taken from the most recent
    month-end at or before the week-end bar (a step function within a month).
  - At each week-end close: hold SPY from the NEXT open if close > trend line,
    else be in cash. Strict >; equal means cash.
  - Signal logic is imported from round7_backtest.py (faber_weekly_decisions)
    so live signals are the backtest's signals by construction.

Settled decisions applied (Dec 15, 2026, OPERATING_MODEL.md):
  - Desk cash $25 of the $50 virtual paper book (Hold keeps the other $25).
  - Allocation sizing = 100% of desk cash, one position (SPY) max.
  - -10% desk brake = pause new entries + alert flag in paper_state.json.
    It NEVER force-exits an open allocation position.
  - No per-trade approval: a gate-passed strategy executes on schedule.
  - BTC/USD swing_donchian is BENCHED and is not traded by this runner.

Modes:
  python faber_weekly_runner.py mock   Local data/spy.us.csv, simulated.
                                       Logs the check to agent_log.jsonl and
                                       updates last_check/current_signal in
                                       paper_state.json. Places no orders.
  python faber_weekly_runner.py live   Alpaca PAPER API via alpaca_client.py.
                                       Keys come only from the environment
                                       (ALPACA_KEY / ALPACA_SECRET). If they
                                       are not configured, live mode fails
                                       cleanly with a "keys not connected"
                                       message and places NO orders.

Real money is locked until Feb 16, 2027 + the full proof standard. This runner
only ever talks to the Alpaca paper API (alpaca_client.py hard-codes it).
"""
import json, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import agent_log as AL
from round7_backtest import load as load_csv, month_end_indices, week_end_indices, faber_weekly_decisions

STATE = os.path.join(HERE, "paper_state.json")
SYMBOL = "SPY"


# ---------- signal ----------

def strict_month_end_indices(idx):
    """True month-ends only. round7_backtest.month_end_indices also counts the
    final bar as a month-end just because the data stops there; that bar's
    decision has no effect in a backtest, but live it would fold a mid-month
    close into the 10-month SMA as a fake month-end and move the trend line.
    Here a bar is a month-end only if the next bar is in a different month, or
    it is the last calendar day of its month. On every bar except possibly the
    final one this is identical to the backtest construction, and all backtest
    decisions are reproduced exactly (verified in the build run)."""
    import calendar as _cal
    ym = [(d.year, d.month) for d in idx]
    out = [i for i in range(len(idx) - 1) if ym[i + 1] != ym[i]]
    last = len(idx) - 1
    d = idx[last]
    if d.day == _cal.monthrange(d.year, d.month)[1]:
        out.append(last)
    return out


def trend_line_series(df):
    """10-month SMA of month-end closes as a step function over all bars.
    Same construction as round7_backtest.faber_weekly_decisions, except the
    month-end set is strict (see strict_month_end_indices)."""
    c = df["close"].values
    idx = df.index
    n = len(df)
    me = strict_month_end_indices(idx)
    me_closes = c[me]
    ref = np.full(n, np.nan)
    k = -1
    for i in range(n):
        while k + 1 < len(me) and me[k + 1] <= i:
            k += 1
        if k >= 9:
            ref[i] = me_closes[k - 9:k + 1].mean()
    return ref


def completed_week_ends(df):
    """Week-end bars whose week has actually completed in-sample.

    The index helpers count the final bar as a week-end (and month-end) just
    because the data stops there — in the backtest that bar's decision has no
    effect, but for a live 'current signal' it would corrupt the trend line
    (it would fold a mid-month close into the 10-month SMA as a fake
    month-end). So a week-end counts here only if a later bar exists in the
    data (the week demonstrably ended) or the bar is itself a Friday."""
    idx = df.index
    n = len(df)
    return [i for i in week_end_indices(idx)
            if i + 1 < n or idx[i].weekday() == 4]


def latest_check(df):
    """Most recent completed week-end decision, using only data in df.
    Returns a dict: check_date, spy_close, trend_line, signal ('invested'|'cash'),
    effective_date (next bar after the week-end, or None if the week-end is the
    last bar — the decision then executes at the next session's open)."""
    c = df["close"].values
    idx = df.index
    ref = trend_line_series(df)
    decisions = faber_weekly_decisions(df)  # effective bar -> invested bool (backtest code)
    we = [i for i in completed_week_ends(df) if not np.isnan(ref[i])]
    if not we:
        return None
    i = we[-1]
    invested = bool(c[i] > ref[i])
    # Cross-check against the backtest decisions map: the decision made at this
    # week-end is recorded at bar i+1 when that bar exists in-sample.
    if i + 1 < len(df):
        assert decisions.get(i + 1) == invested, "runner/backtest signal mismatch"
        effective = str(idx[i + 1].date())
    else:
        effective = None  # executes at the next session's open, not yet in data
    return dict(check_date=str(idx[i].date()), spy_close=round(float(c[i]), 2),
                trend_line=round(float(ref[i]), 2), signal="invested" if invested else "cash",
                effective_date=effective)


def recent_week_end_signals(df, count=8):
    """Last `count` week-end signals (date, close, trend line, signal) — used to
    verify the runner reproduces the backtest's recent signals."""
    c = df["close"].values
    idx = df.index
    ref = trend_line_series(df)
    out = []
    for i in completed_week_ends(df):
        if not np.isnan(ref[i]):
            out.append(dict(date=str(idx[i].date()), close=round(float(c[i]), 2),
                            trend_line=round(float(ref[i]), 2),
                            signal="invested" if c[i] > ref[i] else "cash"))
    return out[-count:]


# ---------- state ----------

def read_state():
    return json.load(open(STATE))


def write_state(state):
    json.dump(state, open(STATE, "w"), indent=1)


def brake_active(state):
    desk = state["desk"]
    peak = desk.get("peak", desk["equity"])
    return peak > 0 and desk["equity"] <= peak * (1 + state["brake"]["threshold_pct"])


def record_check(state, check, mode, action):
    state["last_check"] = dict(date=check["check_date"], mode=mode, action=action,
                               spy_close=check["spy_close"], trend_line=check["trend_line"],
                               signal=check["signal"])
    state["current_signal"] = check["signal"]
    state["asof"] = check["check_date"]
    write_state(state)


# ---------- mock ----------

def mock():
    df = load_csv("spy.us.csv")
    check = latest_check(df)
    state = read_state()
    pos = state["desk"].get("open_position")
    action = "no_trade"
    detail = ""
    if check["signal"] == "invested" and not pos:
        if brake_active(state):
            action = "blocked_by_brake"
            detail = "signal is invested but the -10% brake pauses new entries (alert only, no forced exit)"
            state["brake"]["alert_flag"] = True
        else:
            # Simulated fill at the next open after the check date, if in data.
            eff = check["effective_date"]
            if eff is not None:
                px = float(df.loc[eff, "open"])
                state["desk"]["open_position"] = dict(market=SYMBOL, entry=round(px, 2),
                                                      entry_date=eff, notional=state["desk"]["cash"],
                                                      simulated=True)
                state["desk"]["cash"] = 0.0
                action = "simulated_open"
                detail = f"simulated buy SPY at next open {px:.2f} ({eff}), 100% of desk cash"
            else:
                action = "would_open_next_session"
                detail = "signal is invested; position would open at the next session's open (not in local data)"
    elif check["signal"] == "cash" and pos:
        eff = check["effective_date"]
        if eff is not None:
            px = float(df.loc[eff, "open"])
            ret = px / pos["entry"] - 1 - 2 * 0.0005
            state["desk"]["cash"] = round(pos["notional"] * (1 + ret), 2)
            state["desk"]["equity"] = state["desk"]["cash"]
            state["desk"]["peak"] = max(state["desk"].get("peak", 0), state["desk"]["equity"])
            state["trades"].append(dict(market=SYMBOL, entry=pos["entry_date"], exit=eff,
                                         ret=round(float(ret), 4), reason="signal", simulated=True))
            state["desk"]["open_position"] = None
            action = "simulated_close"
            detail = f"simulated sell SPY at next open {px:.2f} ({eff}), ret {ret:.2%}"
        else:
            action = "would_close_next_session"
            detail = "signal is cash; open position would close at the next session's open (not in local data)"
    else:
        detail = (f"signal is {check['signal']}, desk already "
                  f"{'invested' if pos else 'in cash'} — nothing to do")
    AL.log("scanner", "faber_weekly_check", SYMBOL,
           f"[mock] week-end {check['check_date']}: SPY close {check['spy_close']:.2f} "
           f"vs trend line {check['trend_line']:.2f} -> {check['signal']}; action {action}",
           data=dict(check=check, action=action))
    if action.startswith("simulated"):
        AL.log("execution", f"paper_{action.split('_')[1]}", SYMBOL, detail)
    record_check(state, check, "mock", action)
    print(json.dumps(dict(mode="mock", check=check, action=action, detail=detail), indent=1))
    return check


# ---------- live (Alpaca paper) ----------

def live():
    try:
        from alpaca_client import AlpacaPaper
        broker = AlpacaPaper()
    except RuntimeError as e:
        msg = (f"KEYS NOT CONNECTED — live mode cannot run and NO orders were placed. {e}")
        AL.log("system", "keys_not_connected", SYMBOL, msg)
        print(msg, file=sys.stderr)
        return 2
    acct = broker.account()
    rows = broker.daily_bars(SYMBOL, "2023-01-01T00:00:00Z")
    df = pd.DataFrame(rows)
    df.index = pd.DatetimeIndex(pd.to_datetime(df["t"], utc=True)).tz_convert("America/New_York").normalize().tz_localize(None)
    df = df[["o", "h", "l", "c"]].rename(columns=dict(o="open", h="high", l="low", c="close")).sort_index()
    df = df[~df.index.duplicated(keep="last")]
    check = latest_check(df)
    state = read_state()
    pos = broker.positions().get(SYMBOL)
    action, detail = "no_trade", ""
    if check["signal"] == "invested" and not pos:
        if brake_active(state):
            action = "blocked_by_brake"
            detail = "signal is invested but the -10% brake pauses new entries (alert only, no forced exit)"
            state["brake"]["alert_flag"] = True
            AL.log("risk", "blocked_by_brake", SYMBOL, detail, data=dict(check=check))
        else:
            notional = float(state["desk"]["cash"])
            o = broker.submit_notional(SYMBOL, notional)
            state["desk"]["open_position"] = dict(market=SYMBOL, entry=None, entry_date=check["check_date"],
                                                   notional=notional, order_id=o.get("id"), simulated=False)
            state["desk"]["cash"] = 0.0
            action = "paper_open"
            detail = f"buy order {o.get('id')} submitted, ${notional:.2f} paper (100% of desk cash)"
            AL.log("execution", "paper_open", SYMBOL, detail, data=dict(check=check, order_id=o.get("id")))
    elif check["signal"] == "cash" and pos:
        broker.close_position(SYMBOL)
        state["desk"]["open_position"] = None
        action = "paper_close"
        detail = "close-position order submitted (signal is cash)"
        AL.log("execution", "paper_close", SYMBOL, detail, data=dict(check=check))
    else:
        detail = (f"signal is {check['signal']}, Alpaca paper position "
                  f"{'open' if pos else 'none'} — nothing to do")
    AL.log("scanner", "faber_weekly_check", SYMBOL,
           f"[live] week-end {check['check_date']}: SPY close {check['spy_close']:.2f} vs trend line "
           f"{check['trend_line']:.2f} -> {check['signal']}; action {action}; Alpaca paper equity {acct['equity']:.2f}",
           data=dict(check=check, action=action))
    record_check(state, check, "live", action)
    print(json.dumps(dict(mode="live", check=check, action=action, detail=detail), indent=1))
    return 0


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "mock"
    if mode == "mock":
        mock()
    elif mode == "live":
        sys.exit(live())
    else:
        print(f"unknown mode {mode!r} — use mock or live", file=sys.stderr)
        sys.exit(64)
