# Round 9 — LOCKED CARDS (Dec 17, 2026)
Locked before any run, per Destin's ruling C (Dec 17, 2026 ~2:59 AM):
BOTH versions tested as two separate cards. No mid-test edits. Any
change after results = a new round, not a retune.

SHARED BY BOTH CARDS:
- Market: GBPJPY only. Data: the verified Dukascopy pull
  (~/workspace/trading-desk/intraday-cache/, 1m bid+ask,
  2011-01-02..2026-12-14, 11,905,932 rows), resampled per card.
- Window: FULL 2011-2026 desk window, halves split at the midpoint.
- Costs: REAL bid/ask — entries fill on the ask series, exits on the
  bid series. No flat 0.05% proxy. Within one bar, stop is checked
  before target (conservative, desk convention).
- Stop: the desk's LOCKED 1% stop (1% below entry) on BOTH cards.
  NOTE: McLaurin's own public stop is 10 pips past the last swing;
  Destin's ruling holds the desk's 1% stop for both cards, so Card A
  tests his entry/target with the desk's stop. This deviation is
  stated here, before the run, not discovered after.
- Long only (both cards test the bullish pullback, as in Round 4).
- One entry per impulse leg. Legs reset at the weekend gap.
- Fractals: 5-bar, 2-bar confirmation lag (desk convention, both).
- Gate: TRADE-card gate, unchanged, both cards — 30+ trades, total
  return > 0, profitable in BOTH halves, return per unit of max
  drawdown >= GBPJPY buy-and-hold over the same window.

## CARD A — fib_touch_extension (KJ's version)
Source: study-mclaurin-peers.md (his public method).
- Timeframe: 4H bars. Regime: NONE — no moving-average filter
  (his material has none; trend/structure is the filter: only legs
  that are swing-low -> swing-high impulse legs qualify).
- Impulse leg: confirmed fractal swing low -> following confirmed
  fractal swing high.
- Entry: TOUCH. The first bar that trades down into the fib zone
  (bar low <= the 38.2% retracement price of the leg) fills at the
  38.2% retracement price. No reversal-close confirmation.
- Exit: 80% of the position at the -27% extension price (127% of
  the leg above the swing high); the remaining 20% ("runner") at
  the -61.8% extension price. Stop (1%, shared) or time stop closes
  whatever remains.
- Time stop: 5 calendar days from entry (his stated holds are 2-3
  days; 5 is the outside limit, fixed here in advance).

## CARD B — fib_pullback_hybrid (the desk hybrid, ex-draft)
Source: strategy-cards-round9-draft.md, locked as drafted.
- Timeframe: 5M bars (the draft's default, now locked).
- Regime: daily close > 200-day SMA computed from DAILY bars,
  applied to intraday entries (the Round 4 rule's meaning kept).
- Impulse leg: confirmed fractal swing low -> swing high on 5m.
- Entry: bullish REVERSAL CLOSE inside the 38.2-61.8 zone (a bar
  that enters the zone and closes back up within/above it) — desk
  confirmation, next-bar-open fill on the ask series.
- Exit: target = prior swing high (the leg's high). Stop = 1%
  (shared). Time stop: 5 calendar days max hold.
- Session: no new entries 16:00-18:00 New York (rollover window);
  legs reset at the weekend gap.

## What this round settles
Round 4/5 verdict was "fib fails on daily bars under both stops."
Round 9 asks the two remaining honest questions: does HIS version
(4H touch + extension) hold an edge, and does the DESK'S intraday
hybrid? If both fail the gate, fib is closed for good on this desk
(the draft's standing term). If one passes, it is eligible for a
paper candidacy write-up — nothing enters the book from a backtest
alone, and faber_weekly's paper proof stays first in line.
