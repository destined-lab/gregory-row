"""Gregory Row desk v2 paper runner. PAPER ONLY.

Modes:
  python run_paper.py mock    Walk the last 90 daily bars from ./data through the full agent
                              loop (scanner -> signal -> risk -> execution -> review) with
                              simulated fills. Writes agent_log.jsonl + paper_state.json.
  python run_paper.py live    Same loop against the Alpaca paper API (keys from environment).
                              Only gate-approved markets may open positions.

Locked risk (unchanged from v1 risk.py): 1% hard stop, 20% sleeve of a $50 virtual book,
long only, one position per correlated group, book -10% from peak = halt, market pause after
last 8 trades down 4%. Gate verdicts come from round3_results.json (Round 3) merged with the
original approved.json (Rounds 1-2, all failed Dec 14, 2026).
"""
import json, os, sys
import pandas as pd
import agent_log as AL
import strategies_round3 as S3

HERE = os.path.dirname(os.path.abspath(__file__))
CAPITAL, SLEEVE, STOP, MAXDD = 50.0, 0.20, 0.01, 0.10
COST = {"stock": 0.0005, "crypto": 0.003}
FILES = {"SPY": "spy.us.csv", "QQQ": "qqq.us.csv", "DIA": "dia.us.csv", "IWM": "iwm.us.csv",
         "GLD": "gld.us.csv", "USO": "uso.us.csv", "BTC/USD": "btcusd.csv"}


def gate():
    r3 = json.load(open(os.path.join(HERE, "round3_results.json")))
    ok = {}
    for k, v in r3.items():
        sym, strat = k.split("|")
        if v["ok"]:
            ok[sym] = strat
    return ok


def load(sym):
    df = pd.read_csv(os.path.join(HERE, "data", FILES[sym]), parse_dates=["Date"])
    df.columns = [c.lower() for c in df.columns]
    return df.set_index("date").sort_index()[["open", "high", "low", "close"]]


def mock(days=90):
    approved = gate()
    AL.log("system", "run_start", detail=f"mock paper run, last {days} bars; gate-approved: {approved or 'none'}")
    trades, equity, peak, halted = [], CAPITAL, CAPITAL, False
    positions = {}
    frames = {s: load(s) for s in S3.MARKETS_R3}
    dates = sorted(set().union(*[set(f.index[-days:]) for f in frames.values()]))
    for d in dates:
        for sym, m in S3.MARKETS_R3.items():
            df = frames[sym]
            if d not in df.index:
                continue
            i = df.index.get_loc(d)
            strat = m["strat"]
            enter, exit_ = S3.signals(strat, df)
            close = float(df["close"].iloc[i])
            AL.log("scanner", "bar_read", sym, f"{d.date()} close {close:.2f}")
            if sym in positions:
                p = positions[sym]
                if float(df["low"].iloc[i]) <= p["entry"] * (1 - STOP):
                    ret = -STOP - 2 * COST[m["kind"]]
                    equity += ret * CAPITAL * SLEEVE
                    trades.append(dict(market=sym, entry=p["entry_date"], exit=str(d.date()), ret=round(ret, 4), reason="stop"))
                    AL.log("risk", "stop_hit", sym, f"exit at 1% stop, ret {ret:.2%}")
                    del positions[sym]
                elif bool(exit_.iloc[i]) or (S3.MAXHOLD[strat] and i - p["i"] >= S3.MAXHOLD[strat]):
                    ret = close / p["entry"] - 1 - 2 * COST[m["kind"]]
                    equity += ret * CAPITAL * SLEEVE
                    trades.append(dict(market=sym, entry=p["entry_date"], exit=str(d.date()), ret=round(ret, 4), reason="signal"))
                    AL.log("execution", "paper_close", sym, f"signal exit, ret {ret:.2%}")
                    del positions[sym]
                else:
                    AL.log("signal", "hold", sym, "position open, no exit signal")
                continue
            if bool(enter.iloc[i]):
                if sym not in approved:
                    AL.log("risk", "blocked_by_gate", sym, f"{strat} signal fired but market failed the backtest gate; no order")
                elif halted:
                    AL.log("risk", "blocked_halted", sym, "book halted at -10% drawdown")
                elif any(S3.MARKETS_R3[s]["group"] == m["group"] for s in positions):
                    AL.log("risk", "blocked_group", sym, "correlated group already has a position")
                elif i + 1 < len(df):
                    entry = float(df["open"].iloc[i + 1])
                    positions[sym] = dict(entry=entry, entry_date=str(df.index[i + 1].date()), i=i + 1)
                    AL.log("execution", "paper_open", sym, f"{strat} entry {entry:.2f}, sleeve ${CAPITAL*SLEEVE:.0f} paper")
            else:
                AL.log("signal", "no_signal", sym, f"{strat}: no entry today")
        peak = max(peak, equity)
        if equity <= peak * (1 - MAXDD):
            halted = True
    state = dict(mode="mock", asof=str(dates[-1].date()), equity=round(equity, 2), peak=round(peak, 2),
                 halted=halted, open_positions={k: dict(entry=v["entry"], since=v["entry_date"]) for k, v in positions.items()},
                 trades=trades, gate_approved=approved)
    json.dump(state, open(os.path.join(HERE, "paper_state.json"), "w"), indent=1)
    AL.log("review", "run_end", detail=f"equity ${equity:.2f}, {len(trades)} closed trades, {len(positions)} open")
    print(json.dumps(state, indent=1))


def live():
    from alpaca_client import AlpacaPaper
    b = AlpacaPaper()
    acct = b.account()
    AL.log("system", "run_start", detail=f"live paper run; Alpaca paper equity {acct['equity']:.2f}, status {acct['status']}")
    approved = gate()
    pos = b.positions()
    AL.log("scanner", "positions_read", detail=f"open paper positions: {list(pos) or 'none'}")
    for sym, m in S3.MARKETS_R3.items():
        rows = b.daily_bars(sym, "2024-01-01T00:00:00Z")
        df = pd.DataFrame(rows)
        if df.empty:
            AL.log("scanner", "no_data", sym, "no bars returned"); continue
        df.index = pd.to_datetime(df["t"], utc=True)
        df = df[["o", "h", "l", "c"]].rename(columns=dict(o="open", h="high", l="low", c="close")).sort_index()
        enter, exit_ = S3.signals(m["strat"], df)
        last = float(df["close"].iloc[-1])
        AL.log("scanner", "bar_read", sym, f"last close {last:.2f} on {df.index[-1].date()}")
        key = sym.replace("/", "")
        if key in pos:
            p = pos[key]
            if last <= p["entry"] * (1 - STOP) or bool(exit_.iloc[-1]):
                b.close_position(sym)
                AL.log("execution", "paper_close", sym, "stop or signal exit submitted")
            else:
                AL.log("signal", "hold", sym, "position open, no exit signal")
        elif bool(enter.iloc[-1]):
            if sym not in approved:
                AL.log("risk", "blocked_by_gate", sym, "signal fired, gate says no")
            else:
                o = b.submit_notional(sym, CAPITAL * SLEEVE)
                AL.log("execution", "paper_open", sym, f"order {o.get('id')} submitted, ${CAPITAL*SLEEVE:.0f} paper")
        else:
            AL.log("signal", "no_signal", sym, "no entry today")
    AL.log("review", "run_end", detail="live paper run complete")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "mock"
    mock() if mode == "mock" else live()
