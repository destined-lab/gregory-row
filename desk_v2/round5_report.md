# Round 5 backtest report — Dec 14, 2026

Cards pre-registered in `strategy-cards-round5.md` before any backtest.
Implementation choices fixed before running, in `round5_implementation_notes.md`.
Code: `round5_backtest.py`. Raw results: `round5_results.json`.
Costs 0.05%/side, long only, next-open entry, daily bars 2011-12-14..2026-12-14
(GBPJPY from 2011-12-14). Gate unchanged from Rounds 3–4: 30+ trades, total > 0,
profitable in both halves, return per unit of max drawdown ≥ buy-and-hold's over
the same period.

**Headline: 0 of 7 tests passed. Nothing in Round 5 is written up for approval,
because nothing passed. `paper_state.json` was not touched.**

## Desk benchmark context (separate from backtest buy-and-hold)

The live desk benchmark book stands at **$40.81, down 18% from its $50 start on
Oct 21, 2026**. That is the live paper benchmark Destin tracks. The
"buy-and-hold" columns below are something different: the full-period
(2011–2026) buy-and-hold return of each backtest market, which is what the gate
compares against. Do not conflate the two.

## Results by card

### Card 3 — fib_pullback_structural_stop (same entries as Round 4; stop moved to the swing low L0)

Signals verified programmatically identical to Round 4's fib_pullback_trend on
all three markets (17 / 62 / 50 signals) — only the stop changed, so this is a
clean answer to the stop question. Fewer trades than Round 4 execute because
wider stops hold positions longer and the runner takes one position at a time.

| Market | Gate | Trades | Win | Total | Max DD | Halves | Avg trade | Exits (stop/target/time) | Buy-hold (total / DD) |
|---|---|---|---|---|---|---|---|---|---|
| GBPJPY | FAIL | 14 | 50% | −2.15% | −7.66% | +4.64% / −6.49% | −0.14% | 5 / 5 / 4 | +72.21% / −35.65% |
| SPY | FAIL | 52 | 58% | −5.66% | −19.66% | +3.39% / −8.75% | −0.09% | 19 / 28 / 5 | +475.18% / −34.10% |
| QQQ | FAIL | 43 | 58% | −2.11% | −19.06% | +10.18% / −11.15% | −0.00% | 17 / 22 / 4 | +1,057.98% / −35.62% |

Fail reasons (all three): negative total return; not profitable in both halves;
less return per unit of drawdown than buy-and-hold. GBPJPY also fails the
30-trade bar (14).

**Honest read:** the structural stop does exactly what was predicted on the win
side — win rate jumps (SPY 41%→58%, QQQ 26%→58%, more targets hit: SPY 28,
QQQ 22) — and it still loses. The reason is asymmetry: the target is capped at
the prior swing high H0, but the stop now sits at the swing low L0, so losses
grow from a flat −1.1% in Round 4 to as much as −4.36% (SPY worst trade) and
−8.34% (QQQ worst trade), and max drawdown roughly doubles on SPY/QQQ. Round 4's
diagnosis ("the 1% stop sits inside fib-zone noise") was true but incomplete:
moving the stop out fixes the noise problem and creates a reward/risk problem.
**The fib pullback, as pre-registered, does not work on daily bars under either
stop.** This is direct evidence for Destin's Dec 16 stop decision: the 1% stop
is not what is killing this strategy family.

### Card 2 — support_resistance_flip (SPY, QQQ)

| Market | Gate | Trades | Win | Total | Max DD | Halves | Avg trade | Exits (stop/target/time) | Buy-hold (total / DD) |
|---|---|---|---|---|---|---|---|---|---|
| SPY | FAIL | 103 | 42% | −3.78% | −14.59% | −10.02% / +6.94% | −0.03% | 63 / 33 / 7 | +475.18% / −34.10% |
| QQQ | FAIL | 91 | 43% | +45.38% | −9.95% | +7.77% / +34.90% | +0.44% | 57 / 21 / 13 | +1,057.98% / −35.62% |

Fail reasons: SPY — negative total, not profitable in both halves, return/DD
below buy-and-hold. QQQ — **only** the return-per-drawdown vs buy-and-hold
criterion.

**Honest read:** SPY bleeds slowly — 63 of 103 trades stop out at the flipped
level, i.e. most "held" retests fail later anyway. QQQ is the strongest result
in Round 5: +45.38% with only −9.95% drawdown, profitable in both halves, 91
trades. It fails the gate on one criterion only — no daily strategy in a
15-year QQQ bull market (+1,058% buy-and-hold) clears that hurdle, and the same
criterion is what failed every Round 3 strategy except BTC. That is an
observation about the hurdle, not a pass: the gate is the gate, it was not
changed, and no parameter was tuned after seeing this.

### Card 1 — volume_profile_zone (SPY, QQQ)

Data note: SPY/QQQ CSVs contain real volume, so this card ran **as written** —
60-day trailing profile, 20 buckets, HVN = top-2 buckets by volume, return after
10+ sessions away, 200-day uptrend only, 1% stop. No proxy, not blocked.

| Market | Gate | Trades | Win | Total | Max DD | Halves | Avg trade | Exits (stop/target/time) | Buy-hold (total / DD) |
|---|---|---|---|---|---|---|---|---|---|
| SPY | FAIL | 83 | 46% | −9.98% | −19.75% | +3.01% / −12.61% | −0.12% | 44 / 37 / 2 | +475.18% / −34.10% |
| QQQ | FAIL | 78 | 42% | +18.71% | −7.09% | +7.95% / +9.97% | +0.24% | 42 / 36 / 0 | +1,057.98% / −35.62% |

Fail reasons: SPY — negative total, not profitable in both halves, return/DD
below buy-and-hold. QQQ — **only** the return-per-drawdown vs buy-and-hold
criterion.

**Honest read:** SPY is a clear loser in the second half (−12.61%). QQQ is the
second near-miss of the round: profitable in both halves, shallow −7.09%
drawdown, but +18.71% against buy-and-hold's +1,057.98% is nowhere near the
return-per-drawdown bar (2.64 vs 29.69). Returning to a high-volume node, on
daily bars, behaves like a mild mean-reversion entry that the 1% stop keeps
cutting (42 stop-outs vs 36 targets on QQQ). The card's intraday adaptation is
explicitly a later card; nothing here either justifies or kills it — this test
was daily only, as pre-registered.

## Summary table

| Card × Market | Gate | Trades | Win | Total | Max DD |
|---|---|---|---|---|---|
| fib_structural GBPJPY | FAIL | 14 | 50% | −2.15% | −7.66% |
| fib_structural SPY | FAIL | 52 | 58% | −5.66% | −19.66% |
| fib_structural QQQ | FAIL | 43 | 58% | −2.11% | −19.06% |
| SR flip SPY | FAIL | 103 | 42% | −3.78% | −14.59% |
| SR flip QQQ | FAIL | 91 | 43% | +45.38% | −9.95% |
| Volume profile SPY | FAIL | 83 | 46% | −9.98% | −19.75% |
| Volume profile QQQ | FAIL | 78 | 42% | +18.71% | −7.09% |

## What this means for the desk

- **Passes: none.** No card is written up for Destin's approval, no strategy
  becomes eligible for the paper runner, and `paper_state.json` is unchanged.
- The two QQQ near-misses (SR flip, volume profile) failed on the
  buy-and-hold hurdle alone. Whether that hurdle is the right bar for daily
  SPY/QQQ strategies in a historic bull market is a **desk-design question for
  Destin**, not something this run changes unilaterally — and changing it after
  seeing results would be exactly the tuning the pre-registration exists to
  prevent. If he wants a different gate, it gets pre-registered for Round 6
  before any retest.
- The stop question now has data from both sides: 1% (Round 4) and structural
  (Round 5) both fail for fib on daily bars. Keeping or dropping the 1% stop
  remains Destin's Dec 16 decision, but it no longer hinges on rescuing fib.
- No backtest days count as paper days. The 30 logged paper days still start
  only when the live paper runner trades, which still waits on the rotated
  Alpaca paper keys (scheduled Wed Dec 16 with the desk decisions) and on a
  strategy actually passing a gate.
