"""Alpaca PAPER API client. Paper base URL only; there is no live URL anywhere in v2.

Keys are read from the environment at runtime (ALPACA_KEY / ALPACA_SECRET). In Muse they
arrive through the Secure Vault custom-connector flow; on GitHub Actions they already exist
as repo secrets. Keys are never stored in files, chat, or this repo.
"""
import os, requests

PAPER = "https://paper-api.alpaca.markets/v2"
DATA = "https://data.alpaca.markets"


class AlpacaPaper:
    def __init__(self):
        key, secret = os.environ.get("ALPACA_KEY"), os.environ.get("ALPACA_SECRET")
        if not key or not secret:
            raise RuntimeError("ALPACA_KEY / ALPACA_SECRET not in environment. "
                               "Connect Alpaca paper keys through the Secure Vault flow; never paste keys into files or chat.")
        self.h = {"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": secret}

    def _req(self, method, url, **kw):
        r = requests.request(method, url, headers=self.h, timeout=30, **kw)
        r.raise_for_status()
        return r.json() if r.text else None

    def clock(self):
        return self._req("GET", f"{PAPER}/clock")

    def account(self):
        a = self._req("GET", f"{PAPER}/account")
        return dict(equity=float(a["equity"]), cash=float(a["cash"]), status=a["status"])

    def positions(self):
        return {p["symbol"]: dict(qty=float(p["qty"]), entry=float(p["avg_entry_price"]),
                                  upl=float(p["unrealized_pl"]), price=float(p["current_price"]))
                for p in self._req("GET", f"{PAPER}/positions") or []}

    def daily_bars(self, symbol, start):
        if "/" in symbol:
            j = self._req("GET", f"{DATA}/v1beta3/crypto/us/bars",
                          params=dict(symbols=symbol, timeframe="1Day", start=start, limit=10000))
            rows = (j.get("bars") or {}).get(symbol, [])
        else:
            j = self._req("GET", f"{DATA}/v2/stocks/{symbol}/bars",
                          params=dict(timeframe="1Day", start=start, limit=10000, feed="iex", adjustment="all"))
            rows = j.get("bars") or []
        return rows

    def submit_notional(self, symbol, notional, side="buy"):
        body = dict(symbol=symbol, notional=str(round(notional, 2)), side=side,
                    type="market", time_in_force="day" if "/" not in symbol else "gtc")
        return self._req("POST", f"{PAPER}/orders", json=body)

    def close_position(self, symbol):
        return self._req("DELETE", f"{PAPER}/positions/{symbol.replace('/', '')}")
