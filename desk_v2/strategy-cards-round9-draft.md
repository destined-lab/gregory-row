# Round 9 — DRAFT pre-registration (Dec 16, 2026)
Status: SUPERSEDED Dec 17, 2026 by strategy-cards-round9.md (LOCKED,
ruling C: both versions). This draft is kept for the record only.
Defaults below are Gregory Row's picks, fixed in this draft. ONE pick is
flagged for Destin's ruling (timeframe) because the source's actual
timeframe is not on record. No run until he rules and the card is final.

## Card 1: fib_pullback_intraday (McLaurin fib, true intraday form)
- Market: GBPJPY only (the source market). Data: Dukascopy 1m bid+ask,
  resampled to the chosen timeframe. Window: full desk window
  2011-01-01..2026-12-14, both halves split at the midpoint, same as
  every other round. No sub-window cherry-picking.
- Mechanics: IDENTICAL to the Round 4 card (5-bar fractals, 2-bar
  confirmation lag, impulse leg = confirmed swing low -> swing high,
  fib zone 38.2-61.8, bullish-reversal-close entry inside the zone,
  target = prior swing high, one entry per leg). Only the timeframe
  and the items below change — that is the whole point of the round:
  Round 4 starved on daily bars (15 trades in 15 years); the source
  method is intraday.

## Fixed defaults (Gregory Row's picks, in this draft)
1. TIMEFRAME — ** NEEDS DESTIN'S RULING ** (see decision list).
   Candidates: 5m (draft default) / 15m / 1m.
2. Regime filter: daily close > 200-day SMA, computed from DAILY bars,
   applied to intraday entries. Keeps the original Round 4 rule's
   meaning instead of inventing a new one.
3. Session: all trading hours count, EXCEPT no new entries in the
   16:00-18:00 New York rollover window (thinnest, widest spreads).
   Fractals/legs reset at the weekend gap (Friday close -> Sunday
   open starts a fresh leg search; no leg carries over the gap).
4. Stop: the desk's locked 1% stop for trade cards (settled in the
   gate split). Stop checked before target inside a bar, conservative,
   same ordering as Round 4.
5. Time stop: 20 trading days becomes 5 calendar days max hold
   (intraday method; a fib pullback that has not worked in 5 days is
   dead). Exit at market on the first bar after the limit.
6. Costs: REAL bid/ask fills — entries buy at ask, exits sell at bid,
   stop/target fills at the touched side's price. No flat 0.05% proxy.
   Within one bar where both stop and target are touched: stop first.
7. Gate: TRADE-card gate, unchanged — 30+ trades, total > 0,
   profitable in both halves, return per unit of max drawdown >=
   buy-and-hold's. Buy-and-hold comparator = GBPJPY itself held over
   the same window (daily-round convention, stated explicitly).

## Data job (agent-side, running in background)
One-time Dukascopy pull, GBPJPY 1m bid+ask 2011-2026, Parquet cache
OUTSIDE the repo at ~/workspace/trading-desk/intraday-cache/ (est.
~0.8 GB, resumable). Only resampled working files go in v2/data/.

## ADDENDUM — Dec 17, 2026, after the peer study (study-mclaurin-peers.md)
The study found this draft tests the DESK'S HYBRID, not McLaurin's actual
method. Evidence: in his own words he SWING trades GBPJPY and holds 2-3
days; structure judged on daily/4H (a strategy PDF matching his levels,
authorship unverified, calls 2H "noise"); his own profit clip shows a 1H
chart. His public method differs from the Round 4 card in four ways:
(1) entry = immediate TOUCH of 38.2/50/61.8, not a reversal-close;
(2) target = the -27% fib extension (75-85% off, runner to -61.8%), not
the prior swing high; (3) stop = 10 pips beyond the last swing, not 1%;
(4) NO 200-day/MA filter anywhere in his material — trend/structure is
his filter. Also: stated 10%-per-trade risk and course-selling economics
($4K Vault, $785 Whop) with NO verified track record — peer input only,
per Destin's standing rule.
THEREFORE the timeframe question is reframed for Destin's ruling:
(A) test HIS version: 4H entries / daily structure / touch entry /
extension target / swing stop — new card, this draft superseded;
(B) test the desk hybrid as drafted (intraday bars, desk rules);
(C) both, as two pre-registered cards in one round.
No run until he rules. Data note: 4H/1H resample from the pulled 1m
cache trivially; the cache serves all three options.

## What this round answers
Was McLaurin's fib killed by the daily timeframe (Round 4's diagnosis),
or is the method itself empty? Rounds 4-5 proved the stop was not the
sole problem on daily bars. This is the last fib test: if the true
intraday form also fails the gate, fib is closed for good on this desk.
