"""Append-only agent activity log. Every desk decision lands here with the role that made it,
so the whole desk is auditable: scanner reads data, signal evaluates rules, risk checks the
locked limits, execution places (paper) orders, review closes the loop. Nothing is edited
after the fact; corrections are new entries."""
import datetime as dt, json, os

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent_log.jsonl")
ROLES = ("scanner", "signal", "risk", "execution", "review", "system")


def log(role, event, market="", detail="", data=None):
    assert role in ROLES, role
    row = dict(ts=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
               role=role, event=event, market=market, detail=detail, data=data or {})
    with open(LOG, "a") as f:
        f.write(json.dumps(row) + "\n")
    return row


def read(limit=200):
    if not os.path.exists(LOG):
        return []
    rows = [json.loads(x) for x in open(LOG) if x.strip()]
    return rows[-limit:]
