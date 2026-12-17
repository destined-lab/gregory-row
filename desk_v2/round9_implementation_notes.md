# Round 9 — Implementation Notes (written BEFORE the run, Dec 17, 2026)

Cards: `strategy-cards-round9.md` (LOCKED). These notes fix every ambiguous
mechanic in advance. Nothing here was chosen after seeing results.

## Data handling
- Source: monthly Dukascopy 1m Parquet, BID and ASK separately, in
  `~/workspace/trading-desk/intraday-cache/m1/Forex/Crosses/GBP-JPY/{BID,ASK}/`.
- Resampling is done month-by-month (memory), then concatenated:
  - Card A: 4H bars, bins anchored 00:00 UTC, label/closed = left.
  - Card B: 5M bars, standard clock bins, label/closed = left.
  - Daily bars (Card B regime + buy-and-hold): UTC calendar days from BID 1m.
- A resampled bar exists only if at least one 1m bar falls inside it.
- BID bars from the BID series, ASK bars from the ASK series. All signal
  math (fractals, zones, closes) is on BID bars (the chart series, as in
  Round 4's single-series engine); fills cross the spread per the cards.

## Shared mechanics
- Fractals: exactly Round 4 — a swing high at center bar j if
  high[j] == max(high[j-2..j+2]); known at bar j+2 (2-bar confirmation
  lag). Same for swing lows with low/min. Ties register (== convention,
  inherited from Round 4).
- Leg state machine: inherited from Round 4. Track the most recent
  confirmed swing low L0 (a new swing low replaces L0 only if it is lower
  than the current L0, or price has closed below the old L0). A confirmed
  swing high H0 > L0 arriving after L0 makes the leg live. The leg ends
  when: BID close > H0 (complete), BID close < L0 (invalid), a newer
  confirmed swing high arrives (new leg), an entry is taken on it (one
  entry per leg), or a weekend-gap reset fires.
- Weekend gap: a gap of >12 hours between consecutive bar start times
  clears pending leg state (L0/H0). An OPEN position is NOT force-closed
  by the gap; its stop/target/time-stop apply on the first bars after
  the gap, with the stop still filled at the stop price (the desk's
  exit-at-stop-price convention from Round 4; noted as optimistic when
  a gap jumps the stop).
- One position at a time (Round 4 engine convention). Entry signals are
  only generated while flat.
- Bar processing order each bar: (1) register newly confirmed swings,
  (2) update/terminate leg, (3) manage open position exits,
  (4) check entry if flat. Exception: Card B fills at the NEXT bar's
  open, so its entry executes at step (0) of the following bar, and
  exits for that position are live from that same bar (fill is at the
  open). Card A's touch fill is intrabar, so exits are checked on the
  entry bar too, stop before target.
- Stop before target within any bar (both cards, per the locked cards).
- Halves: split at the TIME midpoint of the window
  (first bar 2011-01-02 22:00 UTC, last bar 2026-12-14 23:59 UTC;
  midpoint ≈ 2018-12-09). Trades are assigned to a half by ENTRY time.
  Half return = compounded product of that half's trade returns − 1.
- Equity curve / max drawdown: mark-to-market at every bar close.
  While a trade is open, curve = realized equity × (1 + unrealized
  return of the open trade at that bar's BID close vs the ASK entry
  price). For Card A after the 80% partial fills, the unrealized return
  blends the locked partial return (weight 0.8) with the runner's
  mark (weight 0.2) — exact, not an approximation.
- CAGR: (final equity)^(1/years) − 1, years = window days / 365.25.
- Gate ratio: total return / |max drawdown| (Round 4 convention).
- Buy-and-hold comparator (IDENTICAL for both cards): GBPJPY BID,
  first 1m close of the window to last 1m close; its max drawdown is
  computed on DAILY BID closes over the same window. Gate ratio for
  buy-and-hold computed the same way.

## Card A — fib_touch_extension (4H)
- Zone: retracement prices of the leg (L0→H0): level(p) = H0 − p×(H0−L0).
  Zone top = level(0.382), zone bottom = level(0.618).
- Entry trigger is evaluated on the ASK bars (the executable side —
  you can only buy when the ASK reaches the level): the first bar,
  after the leg is live, whose ASK low ≤ zone top fills at exactly the
  zone-top price (the 38.2% retracement price). Leg-liveness and
  termination are still judged on BID (shared state machine above).
- Extension targets (on BID, the side you sell at): ext27 = H0 +
  0.27×(H0−L0); ext618 = H0 + 0.618×(H0−L0). When BID high ≥ ext27,
  80% exits at ext27. When BID high ≥ ext618, the remaining 20% exits
  at ext618. If both are reached in one bar (and the stop was not hit
  first), both fill in that order.
- Stop: BID low ≤ entry×0.99 exits ALL remaining position at the stop
  price. Checked before any target in the same bar.
- Time stop: 5 CALENDAR days from the entry timestamp; the remaining
  position exits at the BID close of the first bar whose start time is
  at or after entry_time + 5 days.
- Trade return = Σ (exit fraction × (exit price / entry price − 1))
  across that trade's fills. A trade is a WIN if its blended return > 0.
- Exit-reason labels: `stop`, `time`, `ext27+runner` (both targets),
  `ext27_then_stop`, `ext27_then_time`, `open_at_end` (still open at
  the last bar — force-closed at the last BID close for accounting,
  flagged in results).

## Card B — fib_pullback_hybrid (5M)
- Reversal close: exactly Round 4, on BID bars — bar low ≤ zone top,
  close inside the zone [zone bottom, zone top], close > open, and
  close > prior bar's close. Leg must be live; regime must pass.
- Regime (no lookahead translation): for a signal on UTC date D, use
  the most recent COMPLETED UTC daily bar before D: its BID close must
  be > the 200-day SMA of daily BID closes up to and including that
  day. (Round 4 used the signal day's own daily close because the
  signal bar WAS the daily bar; intraday, the prior completed day is
  the honest equivalent.)
- Fill: ASK open of the bar immediately after the signal bar.
- Session filter: applied at the FILL bar — if the fill bar's start
  time falls in 16:00–18:00 America/New_York, the entry is skipped
  and the leg is NOT consumed (a later reversal close on the same leg
  may still trigger).
- Exits (on BID bars, from the entry bar onward): stop — BID low ≤
  entry×0.99, exit at the stop price, checked BEFORE target; target —
  BID high ≥ H0 (the leg's swing high), exit at H0; time stop — 5
  CALENDAR days from entry, exit at the BID close of the first bar
  starting at/after the deadline.
- Trade return = exit price / entry price − 1 (entry ASK, exit BID —
  the spread is the cost, per the locked card; no extra fee added).
- Exit-reason labels: `stop`, `target`, `time`, `open_at_end`
  (force-closed at last BID close, flagged).

## What is NOT in this round
- No short side (cards are long-only). No extra variants, no parameter
  variants, no re-runs with different choices. One run, as locked.
