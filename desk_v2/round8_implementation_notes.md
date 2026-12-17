# Round 8 implementation notes — fixed BEFORE running any Round 8 result

Written before `round8_backtest.py` was run. No parameter may be changed
after seeing any Round 8 number. Choices below exist only to make the
pre-registered card in `strategy-cards-round8.md` (approved Dec 15, 2026
by Destin) executable; where the card is silent, the choice is stated
here and flagged as an implementation choice, not part of the card.

## Gate (allocation gate, unchanged from Rounds 6–7)

Passes only if ALL hold: both halves positive (equity-curve halves);
max drawdown magnitude ≤ 20% (|DD| ≤ 0.20); CAGR / |max DD| at least
**QQQ buy-and-hold's** CAGR / |max DD| for the same period; switches and
exposure reported. No 30-trade rule. NO 1% stop. GLD buy-and-hold is
reported for context only.

## Shared conventions (identical to Round 7 unless stated)

- Data: local desk CSVs `data/qqq.us.csv`, `data/gld.us.csv` — 3,771 bars
  each, 2011-12-14..2026-12-14, identical calendars, no nulls in OHLC.
  Split-adjusted, dividends excluded (same caveat as Rounds 3–7).
- Evaluation period: the full CSV range for both assets; the strategy
  sits in cash during indicator warm-up; buy-and-hold measured over the
  same full range.
- CAGR: `(1 + total) ^ (1 / years) − 1`, `years = (last − first).days /
  365.25` (≈15.00). `total` = final equity-curve value − 1.
- Costs: 0.05% per switch leg (COST = 0.0005), long only, no leverage.
- Max drawdown from the daily equity curve; buy-and-hold DD from raw
  closes the same way.
- Position accounting: the Round 6/7 shares model, unchanged. Equity
  starts at 1.0 in cash. Buy at open p: `shares = cash × (1 − COST) / p`.
  Sell at open p: `cash = shares × p × (1 − COST)`. A rotation is a sell
  leg plus a buy leg at the same open (≈0.10% total).
- Switch: any change of held state executed at an open, counted once per
  execution bar. Reported split: `switches_monthly` +
  `switches_weekly_exit` = `switches` (see interaction rules).
- Spells / win rate: Round 6/7 convention — a spell is one continuous
  invested period (buy open to sell open), spell return measured on
  equity including both cost legs; win rate = share of CLOSED spells
  with return > 0; a spell open at the end is flagged `open_spell` and
  not counted in spell count or win rate, but its mark-to-market value
  is inside the equity curve.
- Exposure: share of all bars whose close finds the strategy invested,
  reported for QQQ, GLD, and cash separately.
- Halves: allocation convention — m = len // 2; Half 1 = curve[m−1] − 1;
  Half 2 = curve[−1] / curve[m−1] − 1, on the strategy equity curve.
- Decision timing: every decision is made at a bar's close and executed
  at the next trading bar's open; a decision on the final bar has no
  effect. No lookahead: any average at bar i uses closes up to and
  including bar i only.
- Month-end: last available trading bar of each calendar year-month
  (Round 6/7 definition). Week-end: last available trading bar of each
  ISO calendar week (Round 7 faber_weekly definition).

## The trend line — documented choice (made BEFORE running)

**Chosen:** for each asset, the trend line at any bar i is the
**10-month SMA of month-end closes computed from the most recent
month-end at or before bar i** — the mean of that month-end close and
the previous 9 month-end closes. It is a step function within a month
(it only changes when a new month-end close arrives). This is
byte-for-byte the reference construction of Round 7's `faber_weekly`,
which is the desk's only gate pass (SPY: +192.09%, DD −19.48%).

**Explicitly NOT chosen:** the 200-day SMA of daily closes checked
weekly. Reasons, fixed in advance:
1. Consistency: Round 7 isolated cadence by holding the trend reference
   fixed on the Faber cards (weekly and monthly checks both used the
   10-month month-end SMA line; only the daily card used the 200-day
   line, as a different construction). Round 8's question is "weekly
   exit vs daily exit on dual momentum" — using the winning weekly
   construction's line keeps the comparison about cadence, not about
   swapping two variables at once.
2. Evidence: the 200-day line is the one Round 7's daily overlay already
   used on this exact book, and it whipsawed (65 switches, win 63%,
   still −25.08% DD). Re-checking that same line weekly would mostly
   test a slower sampling of a line already shown twitchy on this book.
3. The 10-month month-end SMA is smoother by construction (10 monthly
   points, changes once a month), which is the property the weekly
   hypothesis is actually about: fewer false exits.

If the 200-day-checked-weekly variant is ever wanted, it is a separate
future card, not a variant of this run.

## Card 1 — dual_momentum_weekly_exit (QQQ vs GLD, one combined book)

- **Monthly selection — byte-for-byte the Round 6 Card 3 rule.**
  Trailing 12-month return at a month-end, per asset: month-end close ÷
  month-end close 12 month-ends earlier − 1. First eligible decision:
  the month-end at which 13 month-end closes exist. Target from the next
  open: the asset with the higher return **only if that return > 0**,
  else cash. Exact tie → QQQ (Round 6/7 tie-break).
- **Weekly exit overlay**: evaluated ONLY at week-end closes. If an
  asset was held through a week-end bar i's close and that asset's
  close[i] ≤ its trend line at bar i (construction above), the target
  for the next open is cash. "At or below" mirrors faber_weekly's hold
  condition (hold only if close > line), so the overlay fires exactly
  when faber_weekly would be out. If the trend line is not yet defined
  (fewer than 10 month-end closes at or before bar i), the overlay
  cannot fire. On non-week-end bars the overlay is NOT evaluated — a
  mid-week dip below the line does nothing.
- **Interaction rules (fixed here, before any result; adapted from
  Round 7 Card 1 with "daily" replaced by the weekly check):**
  1. The overlay is **exit-only**. It never selects an asset and never
     blocks an entry.
  2. A monthly decision to **enter an asset not currently held**, or to
     **rotate to a different asset**, is executed at the next open
     **regardless of that asset's position vs its trend line** — entry
     is NOT filtered by the overlay. From the next week-end close
     onward, the overlay can exit that position like any other.
  3. If the monthly rule would **continue holding the same asset** that
     is currently held, but that asset fails the weekly overlay check
     on the month-end bar itself (possible only when the month-end bar
     is also a week-end bar), the **overlay wins**: exit to cash at the
     next open, counted as a weekly-exit switch.
  4. If the monthly rule targets **cash** (best 12-month return ≤ 0),
     the exit is a monthly switch, whatever the overlay says.
  5. If a weekly overlay exit and a monthly rotation to a **different**
     asset would both take effect at the same open, only the rotation
     is executed (one switch, counted as monthly).
  6. After a weekly overlay exit, the book stays in cash until the next
     month-end decision takes effect — **no intra-month re-entry**,
     even if the asset closes back above its line the next week.
- **Benchmarks**: QQQ buy-and-hold (gate) and GLD buy-and-hold
  (context), full period. Reference numbers for the 3-way comparison:
  - R6 monthly-only: total +537.35%, CAGR 13.14%, DD −29.61%,
    CAGR/DD 0.44, halves +88.85% / +237.50%, spells 20, switches 25,
    win 75%, exposure 87% (QQQ 62% / GLD 26% / cash 13%).
  - R7 +daily exit: total +486.76%, CAGR 12.52%, DD −25.08%,
    CAGR/DD 0.50 (0.4991 vs B&H 0.4980), halves +60.76% / +264.99%,
    spells 38, switches 65 (39 monthly / 26 daily-exit), win 63%,
    exposure 76% (QQQ 55% / GLD 22% / cash 24%).

## What a pass would mean

A gate pass here is a backtest result only, flagged "eligible, written
up for Destin." This run does NOT modify `paper_state.json` or
`OPERATING_MODEL.md`, and live paper eligibility is a separate decision
chain owned elsewhere. Backtest days never count as paper days.
