# Round 6 backtest report — Dec 15, 2026

Cards pre-registered in `strategy-cards-round6.md` (draft Dec 15, 2026;
**approved Dec 15, 2026 by Destin, gate split applied** — the draft file is
kept alongside). Implementation choices fixed before running, in
`round6_implementation_notes.md`. Code: `round6_backtest.py`. Raw results:
`round6_results.json`. Costs 0.05%/side (allocation cards: per switch leg),
long only, daily bars 2011-12-14..2026-12-14 for every market.

**Gate split applied, as approved before the run:**
- Trade cards (Card 1): old gate — 30+ trades, total > 0, profitable in both
  halves, total / |max DD| ≥ buy-and-hold's over the same period.
- Allocation cards (Cards 2–3): both halves positive (equity-curve halves),
  |max DD| ≤ 20%, CAGR / |max DD| ≥ buy-and-hold CAGR / |max DD| same
  market/period, switches + exposure reported, no 30-trade rule, no 1% stop.
  Card 3 is judged against QQQ buy-and-hold (the stronger benchmark).

**Headline: 0 of 6 tests passed. Nothing in Round 6 is eligible for the paper
runner, so nothing is written up for Destin as a pass. `paper_state.json` was
not touched (verified unchanged).**

## Desk benchmark context (separate from backtest buy-and-hold)

The live desk benchmark book stands at **$40.81, down 18% from its $50 start on
Oct 21, 2026**. That is the live paper benchmark Destin tracks. The
"buy-and-hold" figures below are something different: the full-period
(2011–2026) buy-and-hold performance of each backtest market, which is what
the gates compare against. Do not conflate the two.

## Results by card

### Card 1 — rsi2_pullback (TRADE card, old gate; SPY, QQQ daily)

Entry: close > 200-day SMA and Wilder RSI(2) < 10, next open. Exits: 1% stop
first (daily low), then close > 5-day SMA at that close, then 10-day time stop.

| Market | Gate | Trades | Win | Total | CAGR | Max DD | Halves | Avg trade | Exits (stop/signal/time) | Buy-hold (total / CAGR / DD) |
|---|---|---|---|---|---|---|---|---|---|---|
| SPY | FAIL | 170 | 51% | −7.49% | −0.52% | −22.00% | −0.58% / −6.95% | −0.04% | 79 / 91 / 0 | +475.18% / +12.37% / −34.10% |
| QQQ | FAIL | 193 | 42% | −7.09% | −0.49% | −21.03% | +3.73% / −10.43% | −0.03% | 105 / 88 / 0 | +1,057.98% / +17.74% / −35.62% |

Fail reasons (both): negative total return; not profitable in both halves;
total/DD far below buy-and-hold's (strategy −0.34 vs SPY 13.93 and QQQ 29.70 —
the old-gate ratio uses total return, so a negative total fails it outright).
The 30-trade bar clears easily (170 / 193 trades).

**Honest read:** plenty of trades, no edge. Average trade is ≈0% on both
markets before the drag shows up: roughly half of all trades exit on the 1%
stop at exactly −1.1% (79 of 170 SPY, 105 of 193 QQQ), and the snap-back exits
(close > 5-day SMA) don't pay enough to cover those stops plus costs. No trade
ever reached the 10-day time stop — every exit was the stop or the signal.
The second half is the worse half on both markets (QQQ −10.43%). RSI(2)
oversold-in-uptrend, on daily bars with a 1% stop, is a coin flip with a toll.
Different family from Rounds 3–5, same verdict.

### Card 2 — faber_trend (ALLOCATION card, gate split; SPY, QQQ, GLD monthly)

Rule: month-end close > 10-month SMA of month-end closes → hold from next
open, else cash. No stop. Halves are equity-curve halves (see implementation
notes).

| Market | Gate | Spells | Switches | Win (spells) | Total | CAGR | Max DD | CAGR/DD | Halves | Exposure | Buy-hold (total / CAGR / DD / CAGR/DD) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SPY | FAIL | 12 | 25 | 58% | +144.69% | +6.15% | −26.19% | 0.23 | +46.53% / +66.99% | 81% | +475.18% / +12.37% / −34.10% / 0.36 |
| QQQ | FAIL | 13 | 26 | 46% | +428.48% | +11.74% | −28.56% | 0.41 | +82.58% / +189.45% | 78% | +1,057.98% / +17.74% / −35.62% / 0.50 |
| GLD | FAIL | 15 | 30 | 20% | +66.32% | +3.45% | −31.37% | 0.11 | −25.41% / +122.97% | 57% | +119.60% / +5.38% / −42.11% / 0.13 |

Fail reasons: SPY — drawdown −26.19% breaches the 20% cap; CAGR/DD 0.23 <
buy-and-hold 0.36 (both halves positive, so that test passes). QQQ — drawdown
−28.56% breaches the cap; CAGR/DD 0.41 < 0.50 (both halves pass). GLD — all
three: first half −25.41%, drawdown −31.37%, CAGR/DD 0.11 < 0.13.

Notes: SPY ends the period invested (a spell is open at the last bar; it is
inside the equity curve but not counted in the spell stats). GLD's one huge
spell (Nov 2023 → Jul 2026, +101.64%) is most of its total — 20% spell win
rate, the rest is whipsaw, worst in the 2013–2015 gold bear (first half
−25.41%).

**Honest read:** this family is the first in six rounds to actually make
serious money — +145% and +428% with both halves positive on SPY/QQQ — and it
still fails, on the two terms the gate split was built around. The monthly
check is the drawdown problem: the rule only looks at month-ends, so the book
rides a falling market for weeks before the signal can exit (worst SPY spell
−12.33% into the Dec 2018 low; QQQ spells through early 2022), and every
allocation test in this round breaches the 20% cap. It does cut drawdown vs
buy-and-hold (−26%/−29% vs −34%/−36%), but it gives back too much return
while out (19–22% of days in cash, plus whipsaw spells): CAGR is roughly half
of buy-and-hold's on SPY and two-thirds on QQQ, so CAGR/DD lands below the
bar on both. GLD is simply bad — trend-following gold on a monthly cadence
whipsaws through its long bear and only works in the final gold run.

### Card 3 — dual_momentum (ALLOCATION card, gate split; QQQ vs GLD combined book)

Rule: monthly, hold the asset with the higher trailing 12-month return if
that return > 0, else cash. One position at a time. No stop.

| Book | Gate | Spells | Switches | Win (spells) | Total | CAGR | Max DD | CAGR/DD | Halves | Exposure (QQQ / GLD / cash) | Gate benchmark: QQQ buy-hold (total / CAGR / DD / CAGR/DD) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| QQQ–GLD | FAIL | 20 | 25 | 75% | +537.35% | +13.14% | −29.61% | 0.44 | +88.85% / +237.50% | 87% (62% / 26% / 13%) | +1,057.98% / +17.74% / −35.62% / 0.50 |

Context benchmark, GLD buy-and-hold: +119.60% total, +5.38% CAGR, −42.11%
max DD, CAGR/DD 0.13 — the book beats that benchmark on CAGR/DD easily; the
gate is judged against QQQ, as pre-registered.

Fail reasons: drawdown −29.61% breaches the 20% cap; CAGR/DD 0.44 < QQQ
buy-and-hold's 0.50. Both halves pass strongly (+88.85% / +237.50%).

Notes: the book ends the period invested in GLD (open spell from Oct 1, 2026;
inside the equity curve, not counted in spell stats). All five worst spells
are small GLD spells (worst −4.99%); the money is made in long holds — GLD
Jan 2025 → May 2026 +72.38%, QQQ Jun 2023 → Aug 2024 +35.53%.

**Honest read:** the strongest result the desk has produced in six rounds —
+537% at 13.14% CAGR, 75% of closed spells positive, profitable in both
halves by wide margins, and it rotates into gold exactly when equities stall
(26% of days in GLD). It fails on the same two terms as Faber: a monthly
rotation cannot get out inside a fast fall, so max drawdown reaches −29.61%
against the 20% cap, and 13.14% CAGR against that drawdown is 0.44 vs the
0.50 bar. Close on the merits, not a pass — the gate was set before the run
and was not moved after it.

## Summary table

| Card × Market | Gate (type) | Trades/Spells | Win | Total | CAGR | Max DD |
|---|---|---|---|---|---|---|
| rsi2_pullback SPY | FAIL (trade) | 170 | 51% | −7.49% | −0.52% | −22.00% |
| rsi2_pullback QQQ | FAIL (trade) | 193 | 42% | −7.09% | −0.49% | −21.03% |
| faber_trend SPY | FAIL (allocation) | 12 | 58% | +144.69% | +6.15% | −26.19% |
| faber_trend QQQ | FAIL (allocation) | 13 | 46% | +428.48% | +11.74% | −28.56% |
| faber_trend GLD | FAIL (allocation) | 15 | 20% | +66.32% | +3.45% | −31.37% |
| dual_momentum QQQ–GLD | FAIL (allocation) | 20 | 75% | +537.35% | +13.14% | −29.61% |

## What this means for the desk

- **Passes: none.** No card is eligible for the paper runner, nothing is
  written up for Destin as a pass, and `paper_state.json` is unchanged. No
  parameter was changed after seeing these numbers.
- **The gate split did its job.** It separated the questions cleanly: the
  trade card failed the old gate on raw edge (negative returns — no gate
  design saves it), while the allocation cards were judged on the terms they
  were designed for and failed on their own terms — the 20% drawdown cap
  (all four allocation tests breach it: −26% to −31%) and CAGR/DD vs
  buy-and-hold. This is not a retroactive-pass situation: judged under the
  old gate the allocation cards would have failed too, and judged under the
  allocation gate the Round 5 near-misses still fail (per the
  pre-registration math).
- **The pattern across the round is cadence vs drawdown.** Every allocation
  strategy checks monthly, and every one eats a ~26–31% drawdown because a
  position can fall for a full month before the rule is allowed to look.
  Whether a future, separately pre-registered card should test a faster
  trend check is a Round 7 design question for Destin — nothing in this run
  retunes Faber or dual momentum, and re-running these cards with a
  different cadence or cap after seeing these results would be tuning.
- **The stop question, again:** the one trade card kept the 1% stop and it
  fired on ~half its trades at exactly −1.1%; the strategy's gross edge was
  ≈0, so the stop is not what killed it either. Across Rounds 4–6 the 1%
  stop has never been the sole cause of a failure.
- No backtest days count as paper days. The 30 logged paper days still start
  only when the live paper runner trades, which still waits on a strategy
  actually passing a gate, the Dec 16 cash-split decision, and the rotated
  Alpaca paper keys.
