# Round 8 backtest report — Dec 15, 2026

ONE card, pre-registered in `strategy-cards-round8.md` (**approved
Dec 15, 2026 by Destin**). Implementation choices fixed before running,
in `round8_implementation_notes.md` — including the documented trend-line
choice: the faber_weekly line (10-month SMA of month-end closes), NOT
the 200-day SMA. Code: `round8_backtest.py`. Raw results:
`round8_results.json`. Costs 0.05% per switch leg, long only, daily bars
2011-12-14..2026-12-14.

**Gate — allocation gate, unchanged from Rounds 6–7:** both halves
positive, |max DD| ≤ 20%, CAGR / |max DD| ≥ QQQ buy-and-hold's, switches
+ exposure reported, no 1% stop. **The drawdown cap was NOT moved.**

**Headline: dual_momentum_weekly_exit FAILED.** It is not eligible for
anything. `paper_state.json` and `OPERATING_MODEL.md` were not touched
by this run (md5-verified unchanged).

## Desk benchmark context (separate from backtest buy-and-hold)

The live desk benchmark book stands at **$40.81, down 18% from its $50
start on Oct 21, 2026**. The buy-and-hold figures below are the
full-period (2011–2026) buy-and-hold performance of the backtest
markets, which is what the gate compares against. Do not conflate the two.

## Result — dual_momentum_weekly_exit (QQQ vs GLD; monthly selection + weekly trend exit)

Selection identical to Round 6 Card 3; the only change is the exit
overlay, checked at week-end closes against the held asset's trend line
(10-month SMA of month-end closes, the faber_weekly construction): at or
below the line at a week-end close → cash at next open; re-entry only at
the next monthly check; entries unfiltered.

| Book | Gate | Spells | Switches (monthly / weekly-exit) | Win | Total | CAGR | Max DD | CAGR/DD | Halves | Exposure (QQQ / GLD / cash) | Gate benchmark: QQQ buy-hold (total / CAGR / DD / CAGR/DD) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| QQQ–GLD | FAIL | 35 | 59 (36 / 23) | 51% | +443.79% | +11.95% | −27.81% | 0.43 | +48.52% / +266.14% | 79% (56% / 23% / 21%) | +1,057.98% / +17.74% / −35.62% / 0.50 |

Context benchmark, GLD buy-and-hold: +119.60% total, +5.38% CAGR,
−42.11% max DD, CAGR/DD 0.13 — beaten easily; the gate is judged
against QQQ.

Fail reasons (two of three terms):
- Max drawdown **−27.81%** breaches the 20% cap.
- CAGR/DD **0.43** (0.4297) is below QQQ buy-and-hold's **0.50** (0.4980).
- Both halves pass (+48.52% / +266.14%).

Worst spells: QQQ Oct–Nov 2026 −10.85%; QQQ Nov 2015–Jan 2016 −7.91%;
QQQ Feb 2016 −7.18% (a one-week spell — a weekly exit followed by the
monthly rule re-entering into a still-falling market); QQQ Dec 2018
−7.04%.

## The 3-way dual momentum comparison (the Round 8 question)

| Version | Total | CAGR | Max DD | CAGR/DD vs B&H 0.50 | Halves | Spells | Switches | Win | Exposure (QQQ/GLD/cash) | Gate |
|---|---|---|---|---|---|---|---|---|---|---|
| Monthly only (R6) | +537.35% | 13.14% | −29.61% | 0.44 | +88.85% / +237.50% | 20 | 25 | 75% | 87% (62/26/13) | FAIL (DD + CAGR/DD) |
| + Daily exit, 200d line (R7) | +486.76% | 12.52% | −25.08% | 0.50 | +60.76% / +264.99% | 38 | 65 (39 mo / 26 exit) | 63% | 76% (55/22/24) | FAIL (DD only) |
| + Weekly exit, 10M line (R8) | +443.79% | 11.95% | −27.81% | 0.43 | +48.52% / +266.14% | 35 | 59 (36 mo / 23 exit) | 51% | 79% (56/23/21) | FAIL (DD + CAGR/DD) |

**Honest read:** the weekly overlay is the worst of the three exit
designs on this book — worse than daily on every headline term. It gave
up the most return (+443.79% vs +486.76% daily and +537.35% monthly)
and bought the *least* drawdown relief of the two overlays (−27.81%
vs −25.08% daily), landing barely better than no overlay at all
(−29.61%) on the term it existed to fix. The whipsaw did not go away
either: 59 switches vs 25 monthly-only, and the win rate fell to 51% —
the lowest of the three. Why, on the mechanics: the 10-month month-end
line is a *slow, stale* line — it only updates once a month, so in a
fast fall the held asset can drop hard while still sitting above a
line set from older month-ends, and the week-end check keeps saying
"still above, hold." The 200-day daily line, for all its twitch,
tracks the fall continuously. The line that worked for faber_weekly on
SPY does not transplant onto a two-asset rotation book: in dual
momentum the position itself changes monthly, spells are shorter, and
a slow exit line plus monthly re-entries into still-falling assets
(the Feb 2016 one-week spell) compound the damage. Cadence was not the
only variable that mattered — the *line* was, and this run changed
both at once relative to Round 7 by design (documented before the run
in the implementation notes). The clean conclusion is narrow: **no
exit overlay tested so far gets dual momentum inside the 20% cap.**
Monthly −29.61%, weekly −27.81%, daily −25.08%. The daily-exit version
remains the closest (one term short), and closing the remaining ~5
points of drawdown would need a genuinely new mechanism, pre-registered
fresh — not another sampling of these lines.

## What this means for the desk

- **Passes: none.** Dual momentum stays ineligible in all three forms.
  The desk's only gate pass remains SPY faber_weekly (Round 7).
- No parameter was changed after seeing these numbers, and this card
  will not be re-run with a different line or cadence — that would be
  tuning. Any new dual-momentum exit idea is a new card in a new round.
- No backtest days count as paper days. The 30 logged paper days still
  start only when the live paper runner trades.
