# Intraday data spike — GBPJPY for a future true-intraday McLaurin fib round
Dec 15, 2026. Data-readiness report ONLY. No intraday backtest was run.

## Verdict up front: READY (via Dukascopy), with pre-registration work still owed

This desk CAN get several years — in fact two decades — of GBPJPY 1-minute
bars with real bid/ask, in this environment, for free, through the
`dukascopy-downloader` package talking to Dukascopy's public data API.
That route was exercised live end-to-end today (metadata → download →
export → resample). The yfinance route is NOT viable for this purpose:
its intraday history is far too short by design, and Yahoo was not even
reachable from this sandbox during the check (details below).

## Route 1 — dukascopy-downloader (VERIFIED LIVE)

Package: `dukascopy-downloader` (PyPI), CLI `duka`
(`python -m dukascopy_downloader`). Installed cleanly into a venv
(system Python here is PEP-668 externally managed, so use a venv, e.g.
`/tmp/intraday-venv` — recreate as needed, it is not part of the desk).

What the live check found:
- Instrument: `GBPJPY` (listed as GBP-JPY, group FX_CROSSES, pip 0.01).
- History per the instrument metadata, confirmed against the live API:
  - TICK from 2003-08-03 17:00 UTC
  - MINUTE (1m candles) from 2003-08-03 17:00 UTC
  - HOUR from 2003-08-03; DAY from 1991-01-02.
  So the desk-standard 2011–2026 window is fully inside available
  coverage, with room to spare on both ends.
- Sides: BID and ASK are served as SEPARATE series (`--side both`).
  This is real bid/ask, not mid and not a synthetic spread — a Round 9
  backtest can fill buys at ask and sells at bid and drop the flat
  0.05% cost proxy the daily rounds used for GBPJPY.
- Chunking (from the package, matches the API): 1m candles are served
  one UTC day per request; ticks one hour per request; the API only
  serves a chunk after its period has fully ended.
- Volume column: Dukascopy tick volume (not exchange volume — FX has
  none; fine for this card, which does not use volume).

Sample actually downloaded today (proof, not a plan):
- 2024-01-02 → 2024-01-04, 1m, BID + ASK: 4,310 rows per side,
  ~1 second per side. Exported BID sample kept at
  `data/intraday_sample/gbpjpy_m1_bid_2024-01-02_2024-01-04.csv`
  (4,310 rows, 249 KB CSV, 2024-01-02 00:00 UTC → 2024-01-04 23:59 UTC,
  columns time/open/high/low/close/volume, UTC).
- 2012-01-03 → 2012-01-04, 1m, BID: 2,880 rows, ~1 second — deep
  history actually serves, not just metadata promises.
- The 2024 sample resamples cleanly to 864 five-minute bars
  (3 days × 288), so 5m work needs no separate download.

Size / time estimates for a full pull (estimates, extrapolated from the
samples above — labelled as estimates, not measured):
- 1m bars: ~1,437 rows per trading day per side (FX trades ~24h on
  weekdays). ≈ 374k rows/year/side → the 15-year desk window is
  ≈ 5.6M rows/side, ≈ 11M rows both sides.
- Storage: the downloader caches Parquet by month. Sample store ran
  ≈ 100 KB/day/side all-in → roughly 25–30 MB/year/side, i.e. on the
  order of 0.8 GB for 15 years × both sides in Parquet. Exported CSV
  runs ≈ 58 bytes/row → ≈ 325 MB/side for 15 years (don't export the
  whole history to CSV; work from Parquet).
- Download time: ~0.35 s per daily chunk per side at 1 worker in the
  samples; ≈ 3,900 day-chunks/side for 15 years → tens of minutes
  single-threaded, much less with the downloader's parallel workers.
  A 5-year window (≈1,300 chunks/side) is a few minutes. Either way it
  is a one-time pull, cached and resumable (`duka status` / re-run
  fetches only missing chunks).

## Route 2 — yfinance (NOT VIABLE for this)

Two separate problems:
1. **By design, the history is far too short.** Yahoo's chart API (what
   yfinance wraps) caps intraday ranges regardless of what you ask for:
   1m data is limited to the last **7 days**; 2m/5m/15m/30m intervals to
   the last **60 days**; 1h to the last **730 days**. A multi-year
   intraday backtest (the desk standard is 15 years; even a 3–5 year
   test) is impossible from this source. It is also mid/close-only OHLC
   with no bid/ask series, so spread-aware fills would be impossible
   even inside its short window.
2. **In this environment today it returned nothing at all.** A live
   attempt to fetch GBPJPY=X intraday via yfinance 1.8.0 timed out
   repeatedly (Yahoo cookie/crumb and quote endpoints unreachable,
   curl timeouts, 0 bytes) and the run was abandoned rather than
   retried. The desk's existing daily GBPJPY CSV originally came from
   Yahoo (Dec 14), so the route has worked here before for daily bars —
   but for intraday it fails on history length even when it works.

Conclusion: do not plan any intraday round on yfinance.

## Would the data support the Round 4 card's rules at an intraday timeframe?

The Round 4 card (fib_pullback_trend, daily adaptation FAILED in
Round 4: GBPJPY −1.95%, 15 trades in 15 years) is explicitly an
intraday method in its source (KJ McLaurin) that the desk slowed down
to daily bars, where it starved. Its mechanics translate to intraday
bars without new data requirements:

- 5-bar fractals with 2-bar confirmation lag → timeframe-agnostic;
  works identically on 1m/5m bars (and produces orders of magnitude
  more signals — the starvation problem disappears by construction).
- Fib zone 38.2–61.8 of the impulse leg, bullish-reversal-close entry,
  target = prior swing high → all computable from intraday OHLC.
- 1% stop and spread: with Dukascopy bid/ask, fills can be modeled at
  the touch side (buy at ask, exit at bid) instead of the daily rounds'
  flat 0.05%/side proxy — strictly more honest for GBPJPY, whose spread
  is a real cost at intraday holding times.
- The 200-day SMA regime filter does NOT translate mechanically: on
  intraday bars "200-day" must become a decision (see below).

## What a Round 9 intraday card would need (pre-registration homework)

Data is ready; the CARD is not. Before any Round 9 run, a new card must
be written and approved fixing, at minimum:
1. **Timeframe**: one of 1m / 5m / 15m (the source's actual timeframe is
   not on record — the card must pick and say why; no sweeping).
2. **Regime filter translation**: daily-close > 200-day SMA computed
   from DAILY bars and applied to intraday entries (keeps the original
   rule's meaning), vs a 200-period SMA on the intraday timeframe
   (a different rule). Pick one in advance.
3. **Session definition**: GBPJPY trades ~24h; Dukascopy's week runs
   Sunday-evening to Friday (America/New_York instrument timezone,
   data stored UTC). Fix which hours count (e.g. London/NY overlap
   only, or all hours), and how fractals/legs treat the weekend gap
   and the daily 17:00 NY rollover.
4. **Time stop translation**: "20 trading days" → a number of intraday
   bars or calendar days, fixed in advance; same for any max-hold.
5. **Cost model**: bid/ask fills from the two series (state exactly
   which side fills entries/exits/stops/targets), replacing the flat
   0.05% proxy; stop checked before target within a bar, conservative
   ordering as in Round 4, with the 1m-bar ambiguity (both touched in
   one bar) resolved by the bid/ask tick-side convention, not by hope.
6. **Gate**: intraday trade counts will be large, so the trade-card
   gate (30+ trades, both halves, return/DD vs buy-and-hold) needs its
   buy-and-hold comparator defined for an FX pair on an intraday
   strategy (daily-round convention was the pair's own buy-and-hold
   over the window; state it explicitly), and the test window stated
   (full 2011–2026 is ≈11M 1m rows both sides — computable, but the
   card should say whether it uses the full window or a stated
   sub-window, chosen in advance, not after results).
7. **Data pull job**: one-time Dukascopy pull for the chosen window at
   1m, both sides, cached as Parquet outside the repo (order 0.1–1 GB);
   only derived/resampled files the backtest needs go near `data/`.

## Bottom line

- **Ready**: GBPJPY 1m (and resampled 5m) bid/ask data for 2011–2026
  is obtainable here, free, via dukascopy-downloader; proven live today
  with samples in `data/intraday_sample/`.
- **Not ready**: no Round 9 card exists yet, and the seven decisions
  above are exactly the kind that must be pre-registered, not improvised
  at the keyboard. yfinance is a dead end for intraday — do not use it.
