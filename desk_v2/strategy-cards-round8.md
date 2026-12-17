# Round 8 — FINAL pre-registration (Dec 15, 2026)
Status: APPROVED Dec 15, 2026 by Destin (background testing approved) — run
exactly as written. No tuning after any run. Implementation choices fixed
before running: `round8_implementation_notes.md`.
ONE card only this round.

## Why this card exists
Dual momentum (QQQ vs GLD) is the strongest family the desk has tested and
it has failed on ONE gate term twice, in two different ways:
- Round 6, monthly only: +537.35%, CAGR 13.14%, max DD −29.61%, CAGR/DD
  0.44 vs QQQ buy-and-hold 0.50 — failed drawdown cap AND CAGR/DD.
- Round 7, + daily 200-day-SMA exit: +486.76%, CAGR 12.52%, max DD
  −25.08%, CAGR/DD 0.50 — CAGR/DD crossed the benchmark; failed ONLY the
  20% drawdown cap. Cost of the daily overlay: switches 25 → 65, win rate
  75% → 63% (whipsaw).
Round 7's other finding: on Faber, WEEKLY checking beat daily checking —
faber_weekly SPY is the desk's only gate pass (+192.09%, DD −19.48%),
while faber_daily whipsawed (82 switches, 29% win). Round 8 asks the one
remaining cadence question for dual momentum: does a WEEKLY exit overlay
keep most of the daily overlay's drawdown relief with less whipsaw?

## Gate — allocation gate, unchanged from Rounds 6–7
Passes only if ALL hold: both halves positive (equity-curve halves);
|max DD| ≤ 20%; CAGR / |max DD| ≥ QQQ buy-and-hold CAGR / |max DD| same
period (QQQ is the gate benchmark, as in Rounds 6–7; GLD buy-and-hold
reported for context); switches and exposure reported. No 30-trade rule.
No 1% stop. Costs 0.05% per switch leg, long only, daily bars
2011-12-14..2026-12-14. The drawdown cap is NOT moved.

## Card 1: dual_momentum_weekly_exit (Antonacci rotation + weekly trend exit)
- Book: QQQ vs GLD, one position at a time, monthly selection EXACTLY as
  Round 6 Card 3: at month-end, hold the asset with the higher trailing
  12-month return, only if that return > 0, else cash; effective next open.
- Exit overlay (the only change from Round 6; the cadence change from
  Round 7): at each WEEK-END close (last trading bar of the ISO week), if
  the held asset's week-end close is at or below its trend line, exit to
  cash at the next open.
- Trend line: the SAME line that produced the Round 7 faber_weekly pass —
  the 10-month SMA of month-end closes from the most recent month-end,
  computed for the held asset. NOT the 200-day SMA (see implementation
  notes for the documented choice).
- Re-entry ONLY at the next monthly rotation check, which re-applies the
  monthly selection rule. The overlay is an exit rule, not an entry
  filter (interaction rules fixed in the implementation notes).
- Report: spells, switches split into monthly rotations vs weekly exits,
  win rate, total, CAGR, max DD, CAGR/DD, halves, exposure QQQ/GLD/cash,
  and the full 3-way comparison (Round 6 monthly-only, Round 7 +daily
  exit, Round 8 +weekly exit) in the report.

## Run protocol (approved Dec 15, 2026)
Implementation notes written before results (`round8_implementation_notes.md`),
engine and conventions copied from Round 7 so numbers are comparable.
`paper_state.json` and `OPERATING_MODEL.md` are NOT modified by this run.
A pass is flagged "eligible, written up for Destin"; live paper
eligibility is a separate decision chain. Backtest days never count as
paper days.
