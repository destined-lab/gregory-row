# Round 6 implementation notes — fixed BEFORE running any Round 6 result

Written before `round6_backtest.py` was run. No parameter may be changed after
seeing any Round 6 number. Choices below exist only to make the pre-registered
cards in `strategy-cards-round6.md` (approved Dec 15, 2026 by Destin, gate split
applied) executable; where a card is silent, the choice is stated here and flagged
as an implementation choice, not part of the original card.

## Gate split (approved Dec 15, 2026, before this run)

- **Trade cards** (Card 1, rsi2_pullback): OLD gate unchanged — passes only if ALL
  hold: 30+ trades; total return > 0; profitable in both halves; return per unit
  of max drawdown (total / |max DD|) at least buy-and-hold's over the same period.
- **Allocation cards** (Card 2 faber_trend, Card 3 dual_momentum): passes only if
  ALL hold: both halves positive (equity-curve halves, see below); max drawdown
  magnitude ≤ 20% (|DD| ≤ 0.20); CAGR / |max DD| at least buy-and-hold's
  CAGR / |max DD| for the same market and period; switches and exposure reported.
  The 30-trade rule does NOT apply. NO 1% stop on allocation cards.
- For Card 3 the gate is judged against **QQQ buy-and-hold** (the stronger of the
  two benchmarks); GLD buy-and-hold is reported alongside for context.

## Conventions shared by all cards

- Data: local desk CSVs in `data/` — `spy.us.csv`, `qqq.us.csv`, `gld.us.csv`.
  Verified before writing this file: each has 3,771 bars, 2011-12-14..2026-12-14,
  identical date calendars, no nulls, columns Date/Open/High/Low/Close/Volume.
  Split-adjusted, dividends excluded (same caveat as Rounds 3–5; buy-and-hold is
  slightly understated).
- Evaluation period for every test: the **full CSV range**
  2011-12-14..2026-12-14. Strategies sit in cash during indicator warm-up;
  buy-and-hold is measured over the same full range. This matches the gate math
  in the Round 6 pre-registration.
- CAGR: `(1 + total) ^ (1 / years) − 1` with `years = (last_date − first_date).days
  / 365.25` (≈15.00 years here). For trade cards `total` is the compounded
  closed-trade return (Round 3–5 convention); for allocation cards `total` is the
  final equity-curve value − 1 (mark-to-market, see below).
- Costs: 0.05% per side / per switch leg (COST = 0.0005), long only, no leverage.
- Max drawdown: from the daily equity curve, `(curve / curve.cummax() − 1).min()`,
  same as prior rounds. Buy-and-hold DD from the raw close series the same way.
- A position still open at the last bar is never force-closed into the trade
  count (Rounds 3–5 convention for trade cards; allocation handling below).

## Card 1 — rsi2_pullback (TRADE card; SPY, QQQ separately, daily)

- RSI(2): standard **Wilder RSI** on closes with period 2. First average gain /
  average loss are the simple means of the gains / losses of the first 2 close
  differences (so the first RSI value is at bar index 2); thereafter Wilder
  smoothing `avg = (avg * (2 − 1) + current) / 2`. RSI = 100 − 100 / (1 + RS),
  RS = avg_gain / avg_loss; if avg_loss = 0 and avg_gain > 0, RSI = 100; if both
  are 0, RSI = 50.
- SMA200 and SMA5: simple rolling means of closes requiring a full window
  (no partial windows). Entry is impossible before bar 200 in practice.
- Entry signal at close i (all required): close[i] > SMA200[i] and RSI(2)[i] < 10.
  Enter at the **next bar's open** (Rounds 3–5 convention). One position at a
  time; signals while a position is open are ignored; a signal on the last bar
  is discarded.
- Exit ordering within a bar while a position is open (mirrors the Round 3
  engine, which used this exact "close > 5-day average" exit, and Round 4/5's
  conservative stop-first rule):
  1. **1% stop first**: if low[i] ≤ entry × (1 − 0.01), exit at the stop price
     that bar, reason `stop`.
  2. **Signal exit**: else if close[i] > SMA5[i], exit **at close[i]**, reason
     `signal`. (Convention chosen: Round 3's engine evaluated this exit at the
     close and filled at that close — entries are next-open, signal/time exits
     fill at the signalling bar's close, exactly as in Rounds 3–5.)
  3. **Time stop**: else if i − entry_bar ≥ 10, exit at close[i], reason `time`.
     If the signal exit and the time stop both fire on the same bar, the exit is
     labelled `signal` (Round 3 labelling).
  The stop may fire on the entry bar itself; the signal/time exits are also
  evaluated on the entry bar (Round 3 behaviour).
- Trade return: exit_price / entry_price − 1 − 2 × COST.
- Equity curve (for DD): compounded closed-trade equity, marked to market at
  each bar's close while a position is open (Round 3–5 construction).
- Halves (trade-card convention, as Rounds 3–5): split at the midpoint date of
  the data (the date of the middle bar); trades assigned by **entry date** and
  compounded within each half.
- Gate: the OLD gate (above). CAGR is reported but is not itself a gate input
  for this card beyond the total/DD term.

## Allocation engine (Cards 2 and 3, shared)

- **Month-end**: the last available trading bar of each calendar year-month in
  the series. A decision is made at that bar's **close** and takes effect at the
  **next trading bar's open**; a decision on the final bar of the series has no
  effect.
- **Position accounting (shares model)**: equity starts at 1.0 in cash. Buying
  asset A at open price p: `shares = cash × (1 − COST) / p`, cash → 0. Selling
  at open price p: `cash = shares × p × (1 − COST)`, shares → 0. A rotation
  A → B is a sell leg plus a buy leg at the same bar's opens, so it pays COST
  twice (≈0.10% total) — "0.05% per switch leg" as the card brief states.
  Equity at each bar's close = cash + shares × close of the held asset
  (cash days earn 0%). No stop of any kind.
- **Switch**: any change of held state at an effective bar (cash→asset,
  asset→cash, or asset→asset). Counted once per effective bar where the target
  state differs from the current state.
- **Spells / win rate**: a spell is one continuous invested period, from the buy
  open to the sell open. Spell return is measured on equity (equity just after
  the sell ÷ equity just before the buy − 1), so it includes both cost legs.
  Win rate = share of **closed** spells with return > 0. A spell still open at
  the end is NOT counted in the spell count or win rate; it is flagged in the
  results (`open_spell: true`) and its mark-to-market value is inside the equity
  curve, total, CAGR and DD.
- **Exposure**: share of **all bars in the full period** whose close finds the
  strategy invested (shares > 0). Card 3 additionally reports the share of bars
  in QQQ, in GLD, and in cash separately.
- **Halves (allocation convention)**: let m = the middle bar index
  (len // 2). Half 1 = curve[m−1] / 1.0 − 1 (equity from the start through the
  bar before the midpoint bar); Half 2 = curve[−1] / curve[m−1] − 1. Both are
  computed on the strategy equity curve (costs included). Buy-and-hold halves
  are reported with the same split applied to the raw close series
  (c[m−1]/c[0] − 1 and c[−1]/c[m−1] − 1) for context; the gate's both-halves
  test applies to the strategy.

## Card 2 — faber_trend (ALLOCATION card; SPY, QQQ, GLD separately, monthly)

- Month-end close series: the closes of the month-end bars defined above, in
  chronological order.
- 10-month SMA at a month-end: the simple mean of that month-end close and the
  previous 9 month-end closes. First eligible decision: the month-end at which
  10 month-end closes exist (the 10th month-end of the series). Before that,
  cash.
- Rule at each eligible month-end: if month-end close > its 10-month SMA, the
  target state from the next bar's open is **invested in that market**; else
  **cash**. Re-checked monthly only; nothing intra-month can change the state.
- No stop. Risk control is outside the card (20% sleeve + −10% book halt at the
  desk level) and is not simulated here, as in prior rounds.
- Benchmark: buy-and-hold of the same market over the full period.

## Card 3 — dual_momentum (ALLOCATION card; QQQ vs GLD, one combined book)

- One position at a time across the two assets; QQQ and GLD share an identical
  trading calendar (verified above), so no alignment or forward-filling is
  needed.
- Trailing 12-month return at a month-end, per asset: that asset's month-end
  close ÷ its month-end close **12 month-ends earlier** − 1. First eligible
  decision: the month-end at which 13 month-end closes exist (the 13th
  month-end). Before that, cash.
- Rule at each eligible month-end: compute both 12-month returns; the target
  state from the next bar's open is the asset with the higher return **only if
  that higher return > 0**; otherwise cash. Exact tie (measure-zero): QQQ is
  chosen (deterministic, fixed here).
- No stop. Costs per the shared allocation engine.
- Benchmarks: buy-and-hold QQQ and buy-and-hold GLD, each over the full period.
  **Gate judged against QQQ buy-and-hold** (the stronger benchmark, as fixed in
  the task brief); the GLD comparison is reported for context.

## What a pass would mean

A gate pass in this run is a backtest result only. It gets flagged as
"eligible, written up for Destin" — `paper_state.json` is NOT modified by this
run, and live paper eligibility still needs the Dec 16 cash-split decision and
the rotated Alpaca paper keys. Backtest days never count as paper days.
