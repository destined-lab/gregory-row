# Round 7 — FINAL pre-registration (Dec 15, 2026)
Status: APPROVED Dec 15, 2026 by Destin — the exact design below, run exactly
as written. No tuning after any run. Implementation choices fixed before
running: `round7_implementation_notes.md`.

Design thesis (Destin's words in substance): give the allocation strategies
access to exit quicker — whenever the trend rule fires — instead of waiting
for month-end. Exit fast, re-enter slow. Round 6 showed every allocation
card breached the 20% drawdown cap (−26% to −31%) while making real money;
the common cause was monthly cadence. Round 7 tests cadence ONLY — no other
parameter changes, and the drawdown cap is NOT moved.

## Gate — allocation gate, unchanged from Round 6, for ALL Round 7 cards
Passes only if ALL hold: both halves positive (equity-curve halves);
|max DD| ≤ 20%; CAGR / |max DD| ≥ buy-and-hold CAGR / |max DD| for the same
market and period; switches and exposure reported. No 30-trade rule.
No 1% stop. Costs 0.05% per switch leg, long only, daily bars
2011-12-14..2026-12-14. Card 1 is judged against QQQ buy-and-hold
(the stronger benchmark, as in Round 6).

## Card 1: dual_momentum_daily_exit (Antonacci rotation + daily trend exit)
- Book: QQQ vs GLD, one position at a time, monthly selection EXACTLY as
  Round 6 Card 3: at month-end, hold the asset with the higher trailing
  12-month return, only if that return > 0, else cash; effective next open.
- NEW overlay (the only change from Round 6): every trading day, if the
  currently held asset closes below its own 200-day SMA, exit to cash at
  the next open.
- Re-entry ONLY at the next monthly rotation check, which re-applies the
  monthly selection rule. The overlay is an exit rule, not an entry filter
  (interaction rules fixed in the implementation notes).
- Report: spells, switches split into monthly rotations vs daily exits,
  win rate, total, CAGR, max DD, CAGR/DD, halves, exposure QQQ/GLD/cash,
  and Round 6 dual momentum's numbers alongside for direct comparison.

## Card 2: faber_weekly (Meb Faber trend, weekly check)
- Markets: SPY, QQQ separately.
- The trend reference does NOT change from Round 6: the 10-month SMA of
  month-end closes. What changes is the checking cadence: weekly.
- Rule: at each week-end close, hold from the next open if that close is
  above the 10-month SMA value from the most recent month-end; else cash.
  (Precise construction fixed in the implementation notes.)
- No stop. Risk control stays at desk level (20% sleeve + −10% book halt),
  not simulated, as in prior rounds.

## Card 3: faber_daily (Meb Faber trend, daily form)
- Markets: SPY, QQQ separately.
- Rule: checked every trading day — hold from the next open when the close
  is above the 200-day SMA; exit to cash at the next open when the close
  is at or below the 200-day SMA. (200 trading days ≈ 10 months: the
  standard daily equivalent of the Faber reference, fixed in the notes.)
- No stop beyond the trend rule itself.

## Run protocol (approved Dec 15, 2026)
Implementation notes written before results (`round7_implementation_notes.md`),
engine and conventions consistent with Round 6 so numbers are comparable,
report spells/switches, win rate, total, CAGR, max DD, CAGR/DD, halves,
exposure, buy-and-hold same period. `paper_state.json` is NOT modified by
this run even if a card passes; a pass is flagged "eligible, written up for
Destin" and live paper eligibility still needs the Dec 16 cash-split
decision and rotated keys. Backtest days never count as paper days.
