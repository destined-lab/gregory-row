# Round 7 backtest report — Dec 15, 2026

Cards pre-registered in `strategy-cards-round7.md` (**approved Dec 15, 2026
by Destin, exactly as designed: exit fast, re-enter slow**). Implementation
choices fixed before running, in `round7_implementation_notes.md`. Code:
`round7_backtest.py`. Raw results: `round7_results.json`. Costs 0.05% per
switch leg, long only, daily bars 2011-12-14..2026-12-14 for every market.

**Gate — allocation gate for ALL cards, unchanged from Round 6:** both
halves positive (equity-curve halves), |max DD| ≤ 20%, CAGR / |max DD| ≥
buy-and-hold CAGR / |max DD| same market/period, switches + exposure
reported, no 30-trade rule, no 1% stop. Card 1 judged against QQQ
buy-and-hold. **The drawdown cap was NOT moved.**

**Headline: 1 of 5 tests PASSED — SPY faber_weekly. It is the desk's first
allocation-gate pass in seven rounds and is flagged ELIGIBLE, written up
for Destin (below). `paper_state.json` was not touched (md5 verified
unchanged before/after). The SPY weekly result was additionally reproduced
to the fourth decimal by an independent second implementation before this
report was written.**

## Desk benchmark context (separate from backtest buy-and-hold)

The live desk benchmark book stands at **$40.81, down 18% from its $50 start
on Oct 21, 2026**. That is the live paper benchmark Destin tracks. The
"buy-and-hold" figures below are the full-period (2011–2026) buy-and-hold
performance of each backtest market, which is what the gate compares
against. Do not conflate the two.

## Results by card

### Card 1 — dual_momentum_daily_exit (QQQ vs GLD; monthly selection + daily 200d-SMA exit)

Selection identical to Round 6 Card 3; the only change is the daily exit
overlay (exit to cash at next open when the held asset closes below its own
200-day SMA; re-entry only at the next monthly check; entry unfiltered).

| Book | Gate | Spells | Switches (monthly / daily-exit) | Win | Total | CAGR | Max DD | CAGR/DD | Halves | Exposure (QQQ / GLD / cash) | Gate benchmark: QQQ buy-hold (total / CAGR / DD / CAGR/DD) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| QQQ–GLD | FAIL | 38 | 65 (39 / 26) | 63% | +486.76% | +12.52% | −25.08% | 0.50 | +60.76% / +264.99% | 76% (55% / 22% / 24%) | +1,057.98% / +17.74% / −35.62% / 0.50 |

Context benchmark, GLD buy-and-hold: +119.60% total, +5.38% CAGR, −42.11%
max DD, CAGR/DD 0.13 — beaten easily; the gate is judged against QQQ.

Fail reason: **only** the drawdown cap — max DD −25.08% vs the 20% cap.
Both halves pass strongly, and CAGR/DD 0.4991 now edges **above** QQQ
buy-and-hold's 0.4980 (Round 6: 0.44, a fail on this term too).

**Honest read:** the overlay did what it was designed to do, just not
enough. Drawdown improved −29.61% → −25.08% and the CAGR cost was modest
(13.14% → 12.52%; total +537.35% → +486.76%), so risk-adjusted performance
actually crossed the benchmark line. But a 200-day-SMA exit is itself a
slow trigger in a fast fall: price can drop a long way while still above
its 200-day average, and by the time the close crosses, much of the damage
is done (worst spell: QQQ Oct–Nov 2026, −11.42%). The book also traded far
more — 65 switches vs 25, 38 spells vs 20, win rate 75% → 63%, cash up
13% → 24% of days — the whipsaw toll is real but, on net, worth it here.
One term short of a pass, on the term Destin explicitly refused to move.

### Card 2 — faber_weekly (SPY, QQQ; week-end close vs most recent month-end 10-month SMA)

| Market | Gate | Spells | Switches | Win | Total | CAGR | Max DD | CAGR/DD | Halves | Exposure | Buy-hold (total / CAGR / DD / CAGR/DD) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SPY | **PASS** | 20 | 40 | 40% | +192.09% | +7.41% | −19.48% | 0.38 | +36.63% / +113.78% | 80% | +475.18% / +12.37% / −34.10% / 0.36 |
| QQQ | FAIL | 16 | 32 | 44% | +448.50% | +12.01% | −26.55% | 0.45 | +84.98% / +196.52% | 79% | +1,057.98% / +17.74% / −35.62% / 0.50 |

Fail reason (QQQ): drawdown −26.55% breaches the 20% cap; CAGR/DD 0.45 <
0.50. Both halves pass.

**Honest read:** SPY weekly is a clean pass on the gate as written, not a
squeaker manufactured by rounding: drawdown −19.48% is inside the cap,
CAGR/DD 0.3802 vs buy-and-hold 0.3627, both halves comfortably positive.
The caveats Destin should see with the pass: the CAGR/DD margin is thin
(0.38 vs 0.36 — a ~5% edge over the benchmark ratio, not a moat); the spell
win rate is only 40% (the money is made in a few long holds, e.g.
Nov 2023 → Mar 2025, +29.11%); and absolute CAGR 7.41% is well below
buy-and-hold's 12.37% — this strategy wins on drawdown control, not return.
QQQ weekly improved on monthly (see head-to-head) but QQQ's deeper, faster
falls still break the cap.

### Card 3 — faber_daily (SPY, QQQ; close vs 200-day SMA, checked daily)

| Market | Gate | Spells | Switches | Win | Total | CAGR | Max DD | CAGR/DD | Halves | Exposure | Buy-hold (total / CAGR / DD / CAGR/DD) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SPY | FAIL | 41 | 82 | 29% | +187.48% | +7.29% | −22.77% | 0.32 | +50.96% / +90.43% | 79% | +475.18% / +12.37% / −34.10% / 0.36 |
| QQQ | FAIL | 34 | 68 | 26% | +444.43% | +11.96% | −24.58% | 0.49 | +64.28% / +231.40% | 79% | +1,057.98% / +17.74% / −35.62% / 0.50 |

Fail reasons: SPY — drawdown −22.77% breaches the cap; CAGR/DD 0.32 < 0.36.
QQQ — drawdown −24.58% breaches the cap; CAGR/DD 0.49 < 0.50 (close).
Both pass both-halves.

**Honest read:** daily checking is *worse* than weekly on SPY and roughly a
wash on QQQ. The 200-day line gets crossed back and forth in sideways
markets: 82 switches on SPY (vs 40 weekly, 25 monthly), spell win rates of
29%/26%, and the extra whipsaw spells drag CAGR/DD below the weekly form
on both markets despite similar totals. Faster is not monotonically better.

## Head-to-head: cadence (the Round 7 question)

### Faber — monthly (R6) vs weekly (R7) vs daily (R7)

| Market | Cadence | Total | CAGR | Max DD | CAGR/DD | Spells | Switches | Win | Exposure | Gate |
|---|---|---|---|---|---|---|---|---|---|---|
| SPY | Monthly | +144.69% | +6.15% | −26.19% | 0.23 | 12 | 25 | 58% | 81% | FAIL |
| SPY | **Weekly** | **+192.09%** | **+7.41%** | **−19.48%** | **0.38** | 20 | 40 | 40% | 80% | **PASS** |
| SPY | Daily | +187.48% | +7.29% | −22.77% | 0.32 | 41 | 82 | 29% | 79% | FAIL |
| QQQ | Monthly | +428.48% | +11.74% | −28.56% | 0.41 | 13 | 26 | 46% | 78% | FAIL |
| QQQ | Weekly | +448.50% | +12.01% | −26.55% | 0.45 | 16 | 32 | 44% | 79% | FAIL |
| QQQ | Daily | +444.43% | +11.96% | −24.58% | 0.49 | 34 | 68 | 26% | 79% | FAIL |

### Dual momentum — monthly only (R6) vs + daily exit (R7)

| Book | Total | CAGR | Max DD | CAGR/DD | Halves | Spells | Switches | Win | Exposure (QQQ/GLD/cash) | Gate |
|---|---|---|---|---|---|---|---|---|---|---|
| Monthly only | +537.35% | +13.14% | −29.61% | 0.44 | +88.85% / +237.50% | 20 | 25 | 75% | 87% (62/26/13) | FAIL (DD + CAGR/DD) |
| + Daily exit | +486.76% | +12.52% | −25.08% | 0.50 | +60.76% / +264.99% | 38 | 65 (39 mo / 26 exit) | 63% | 76% (55/22/24) | FAIL (DD only) |

**Did faster exit cut drawdown, and at what CAGR cost?** Yes on both
questions, in every test. Drawdown fell everywhere versus monthly:
SPY Faber −26.19% → −19.48% (weekly) / −22.77% (daily); QQQ Faber
−28.56% → −26.55% / −24.58%; dual momentum −29.61% → −25.08%. The CAGR
"cost" was negative for Faber — weekly and daily both *raised* CAGR
slightly on SPY and QQQ (exiting earlier also meant re-entering the
recovery sooner under these constructions) — and real but small for dual
momentum (−0.62pp CAGR for +4.53pp of drawdown relief, and its CAGR/DD
rose from 0.44 to 0.50, crossing the benchmark). The true cost shows up
elsewhere: switches roughly doubled-to-tripled and spell win rates fell
across the board (whipsaw), and exposure dropped ~11pp on dual momentum.
And the dose-response is not linear: **weekly beat daily** on the desk's
only pass and on SPY CAGR/DD, while daily was best only on QQQ drawdown.
Monthly was too slow; daily is twitchy; weekly was the sweet spot in this
round — that is a result, not a rule, and it was not tuned into existence:
all three cadences were pre-registered and run as written.

## Summary table

| Card × Market | Gate | Spells | Switches | Win | Total | CAGR | Max DD | CAGR/DD vs B&H |
|---|---|---|---|---|---|---|---|---|---|
| dual_momentum_daily_exit QQQ–GLD | FAIL | 38 | 65 (39/26) | 63% | +486.76% | +12.52% | −25.08% | 0.50 vs 0.50* |
| faber_weekly SPY | **PASS** | 20 | 40 | 40% | +192.09% | +7.41% | −19.48% | 0.38 vs 0.36 |
| faber_weekly QQQ | FAIL | 16 | 32 | 44% | +448.50% | +12.01% | −26.55% | 0.45 vs 0.50 |
| faber_daily SPY | FAIL | 41 | 82 | 29% | +187.48% | +7.29% | −22.77% | 0.32 vs 0.36 |
| faber_daily QQQ | FAIL | 34 | 68 | 26% | +444.43% | +11.96% | −24.58% | 0.49 vs 0.50 |

*0.4991 vs 0.4980 unrounded — the CAGR/DD term passes; the card fails on
the drawdown cap alone.

## What this means for the desk

- **One pass: SPY faber_weekly — ELIGIBLE, written up for Destin.** It
  cleared every term of the allocation gate Destin approved before the
  run, with the cap unmoved. Per the run protocol, `paper_state.json` is
  unchanged and nothing trades yet: live paper eligibility still needs the
  Dec 16 cash-split decision and the rotated Alpaca paper keys, and the
  autonomous-execution spec (gate-passed strategies execute on schedule,
  no per-trade approval) applies only once those are in place.
- **The pass is real but modest.** CAGR/DD beats buy-and-hold by ~5%
  relative, CAGR is 7.41% vs buy-and-hold's 12.37%, and the edge is
  drawdown control (−19.48% vs −34.10%). It is a risk-managed SPY hold,
  not a return engine. Size and expectations should be set accordingly.
- **Dual momentum is one term from passing** — it now beats QQQ on
  CAGR/DD and fails only the 20% cap at −25.08%. Closing that gap would
  need a *new* pre-registered idea (a faster or additional exit
  mechanism), not a tweak to this card: re-running it with a different
  exit line after seeing −25.08% would be tuning.
- **Cadence is now a measured variable, not a guess:** monthly too slow,
  weekly best on this evidence, daily whipsaw-heavy. Any Round 8 card
  should be written with that on the record.
- No parameter was changed after seeing these numbers. No backtest days
  count as paper days; the 30 logged paper days still start only when the
  live paper runner trades.
