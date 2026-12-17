# Round 7 implementation notes — fixed BEFORE running any Round 7 result

Written before `round7_backtest.py` was run. No parameter may be changed after
seeing any Round 7 number. Choices below exist only to make the pre-registered
cards in `strategy-cards-round7.md` (approved Dec 15, 2026 by Destin) executable;
where a card is silent, the choice is stated here and flagged as an
implementation choice, not part of the original card.

## Gate (allocation gate for ALL Round 7 cards, unchanged from Round 6)

Passes only if ALL hold: both halves positive (equity-curve halves, see below);
max drawdown magnitude ≤ 20% (|DD| ≤ 0.20); CAGR / |max DD| at least
buy-and-hold's CAGR / |max DD| for the same market and period; switches and
exposure reported. The 30-trade rule does NOT apply. NO 1% stop on any card.
For Card 1 the gate is judged against **QQQ buy-and-hold** (stronger benchmark,
as fixed for Round 6 Card 3); GLD buy-and-hold is reported for context.

## Conventions shared by all cards (identical to Round 6 unless stated)

- Data: local desk CSVs in `data/` — `spy.us.csv`, `qqq.us.csv`, `gld.us.csv`.
  Verified before writing this file: each has 3,771 bars (3,772 lines incl.
  header), 2011-12-14..2026-12-14, identical date calendars, no nulls in
  OHLC, columns Date/Open/High/Low/Close/Volume. Split-adjusted, dividends
  excluded (same caveat as Rounds 3–6; buy-and-hold slightly understated).
- Evaluation period: the **full CSV range** 2011-12-14..2026-12-14 for every
  test. Strategies sit in cash during indicator warm-up; buy-and-hold is
  measured over the same full range. Same as Round 6.
- CAGR: `(1 + total) ^ (1 / years) − 1`, `years = (last − first).days / 365.25`
  (≈15.00). `total` = final equity-curve value − 1 (mark-to-market).
- Costs: 0.05% **per switch leg** (COST = 0.0005), long only, no leverage.
- Max drawdown: from the daily equity curve, `(curve / curve.cummax() − 1).min()`.
  Buy-and-hold DD from the raw close series the same way.
- **Position accounting (shares model, identical to Round 6)**: equity starts
  at 1.0 in cash. Buy asset A at open p: `shares = cash × (1 − COST) / p`.
  Sell at open p: `cash = shares × p × (1 − COST)`. A rotation A → B at the
  same open is a sell leg plus a buy leg (≈0.10% total). Equity at each bar's
  close = cash + shares × close of the held asset; cash days earn 0%.
- **Switch**: any change of held state executed at an open (cash→asset,
  asset→cash, asset→asset). Counted once per execution bar where the executed
  target differs from the state held into that bar.
- **Spells / win rate (identical to Round 6)**: a spell is one continuous
  invested period, buy open to sell open; spell return measured on equity
  (equity just after sell ÷ equity just before buy − 1), including both cost
  legs. Win rate = share of **closed** spells with return > 0. A spell open
  at the end is NOT counted in spell count or win rate; flagged
  `open_spell: true`; its mark-to-market value is inside the equity curve.
- **Exposure**: share of **all bars** whose close finds the strategy invested.
  Card 1 additionally reports QQQ / GLD / cash shares separately.
- **Halves (allocation convention, identical to Round 6)**: m = len // 2.
  Half 1 = curve[m−1] − 1; Half 2 = curve[−1] / curve[m−1] − 1, on the
  strategy equity curve. Buy-and-hold halves use the same split on closes.
- **Decision timing (all cards)**: every decision is made at a bar's **close**
  and executed at the **next trading bar's open**. A decision on the final
  bar has no effect. No lookahead: an SMA value at bar i uses closes up to
  and including bar i only.
- **SMA construction**: simple rolling mean of closes requiring a **full
  window** (no partial windows). The 200-day SMA at bar i is the mean of
  closes i−199..i, first defined at bar index 199. The 10-month SMA at a
  month-end is the mean of that month-end close and the previous 9 month-end
  closes (Round 6 construction).
- **Month-end**: the last available trading bar of each calendar year-month
  (Round 6 definition, reused unchanged).

## Card 1 — dual_momentum_daily_exit (QQQ vs GLD, one combined book)

- **Monthly selection — byte-for-byte the Round 6 Card 3 rule.** Trailing
  12-month return at a month-end, per asset: month-end close ÷ month-end
  close 12 month-ends earlier − 1. First eligible decision: the month-end at
  which 13 month-end closes exist. Target from the next open: the asset with
  the higher return **only if that return > 0**, else cash. Exact tie → QQQ
  (Round 6 deterministic tie-break).
- **Daily exit overlay**: on every trading day i, if an asset was held
  through day i's close and that asset's close[i] < its own 200-day SMA[i],
  the target for the next open is cash. The comparison is strict (<); a close
  exactly equal to the SMA does not fire the overlay. If the SMA is not yet
  defined (first 199 bars), the overlay cannot fire.
- **Interaction rules (fixed here, before any result):**
  1. The overlay is **exit-only**. It never selects an asset and never
     blocks an entry.
  2. A monthly decision to **enter an asset not currently held**, or to
     **rotate to a different asset**, is executed at the next open
     **regardless of that asset's position vs its 200-day SMA** — entry is
     NOT filtered by the overlay. From the next close onward, the overlay
     can exit that position like any other. (This is the recommended form
     in the run brief: enter anyway per the monthly rule; do not invent an
     entry filter.)
  3. If the monthly rule would **continue holding the same asset** that is
     currently held, but that asset's close on the month-end bar is below
     its 200-day SMA, the **overlay wins**: exit to cash at the next open
     (counted as a daily-exit switch, not a monthly one).
  4. If the monthly rule targets **cash** (best 12-month return ≤ 0), the
     exit is a monthly switch, whatever the overlay says.
  5. If a daily overlay exit and a monthly rotation to a **different** asset
     would both take effect at the same open, only the rotation is executed
     (one switch, counted as monthly): rotating out of the old asset already
     accomplishes the exit.
  6. After an overlay exit, the book stays in cash until the next month-end
     decision takes effect — **no intra-month re-entry**, even if the asset
     closes back above its SMA the next day.
- **Switch split reporting**: `switches` (total), `switches_monthly`
  (executions caused by a month-end decision, including rotations, monthly
  entries, and monthly exits to cash), `switches_daily_exit` (executions
  caused only by the overlay under rule 3 or on a non-month-end bar).
  switches_monthly + switches_daily_exit = switches.
- **Benchmarks**: QQQ buy-and-hold (gate) and GLD buy-and-hold (context),
  full period. Round 6 dual momentum reference numbers for the head-to-head:
  total +537.35%, CAGR 13.14%, max DD −29.61%, CAGR/DD 0.44, halves
  +88.85% / +237.50%, spells 20, switches 25, win rate 75%, exposure
  87% (QQQ 62% / GLD 26% / cash 13%).

## Card 2 — faber_weekly (SPY, QQQ separately)

- **Week-end**: the last available trading bar of each ISO calendar week
  (ISO year + ISO week number, via the date's ISO calendar). A short holiday
  week still has a week-end: its last trading bar.
- **Trend reference (unchanged from Round 6)**: at any bar i, the reference
  SMA is the 10-month SMA of month-end closes computed from the **most
  recent month-end at or before bar i** — i.e. the mean of that month-end
  close and the previous 9 month-end closes. It is a step function within a
  month: it only changes when a new month-end close arrives. If bar i is
  itself a month-end, that bar's close is included (same value Round 6
  would use for its decision that day). First eligible week-end: the first
  week-end at or after the month-end at which 10 month-end closes exist;
  before that, cash and no decisions.
- **Rule**: at each eligible week-end close, target from the next open is
  **invested** if close[i] > reference SMA, else **cash**. Strict >; a close
  exactly equal to the SMA means cash. Non-week-end closes change nothing.
- **Deviation note (flagged per the run brief)**: this is exactly the
  "simpler faithful form" sketched in the brief — the daily close at
  week-end is compared against the most recent month-end 10-month SMA
  *level*. The trend reference itself is NOT rebuilt from weekly closes;
  only the checking cadence changes from monthly to weekly, which is the
  variable Round 7 exists to test. No deviation beyond this construction.
- No stop. Benchmark: buy-and-hold of the same market, full period.

## Card 3 — faber_daily (SPY, QQQ separately)

- **Rule**: checked every trading day. At each close i where the 200-day
  SMA is defined (bar index ≥ 199), target from the next open is **invested**
  if close[i] > SMA200[i], else **cash**. Strict >; close exactly equal to
  the SMA means cash. Before the SMA is defined, cash.
- **Equivalence choice (documented per the brief)**: 200 trading days
  ≈ 10 months (10 × ~21 trading days = ~210; 200 is the standard daily
  equivalent used for the Faber rule and is also the desk's existing
  200-day convention from Rounds 3–6). The window is 200, fixed here;
  210 is NOT tested — testing both would be a parameter sweep.
- No stop beyond the trend rule. Benchmark: buy-and-hold of the same
  market, full period.

## What a pass would mean

A gate pass in this run is a backtest result only. It gets flagged as
"eligible, written up for Destin" — `paper_state.json` is NOT modified by
this run, and live paper eligibility still needs the Dec 16 cash-split
decision and the rotated Alpaca paper keys. Backtest days never count as
paper days.
