# Round 5 implementation notes — fixed BEFORE running any Round 5 result

Written before `round5_backtest.py` was run. No parameter was changed after seeing
any Round 5 number. Choices below exist only to make the pre-registered cards in
`strategy-cards-round5.md` executable; where a card is silent, the choice is stated
here and flagged as an implementation choice, not part of the original card.

## Conventions shared by all three cards (inherited from Round 4 / Round 3)

- Data: local desk CSVs in `data/`. SPY/QQQ: `spy.us.csv`, `qqq.us.csv`
  (2011-12-14.. , split-adjusted, dividends excluded — same caveat as Rounds 3–4).
  GBPJPY: `gbpjpy.csv` (Yahoo daily, same file as Round 4).
- Columns checked before writing this file: SPY and QQQ CSVs **do** contain a real
  `Volume` column (e.g. SPY 2011-12-14 volume 238,618,800). GBPJPY volume is 0
  throughout (Yahoo FX placeholder) — GBPJPY is not used by Card 1, so this is not
  a blocker and no volume is invented anywhere.
- Long only. One position at a time per market (desk runner convention, as in
  Round 4's `run()`). No new entry while a position is open.
- Entry: signal evaluated at a bar's close; entry is the **next bar's open**.
  A signal on the last bar is discarded.
- Costs: 0.05% per side (2 × COST deducted per round trip), same as Round 4.
- Exit ordering within a bar: **stop checked before target** (conservative,
  mirrors Round 4). Time stop checked after stop and target.
- Stop/target fills: exit at the stop or target price exactly when the bar's
  low/high touches it (same daily-bar approximation as Round 4).
- Gate (identical to Round 3 / Round 4 / original desk): a market×strategy passes
  only if ALL hold — 30+ trades; total return > 0; profitable in both halves of
  history (halves split at the midpoint date of the data, trades assigned by
  entry date, compounded per half, exactly as Round 4); return per unit of max
  drawdown (total / |max DD| of the strategy equity curve) at least buy-and-hold's
  (buy-and-hold total / |max DD| of the raw close series) over the same period.
- Swing points (Cards 2 and 3, and Card 1's swing-high target candidate):
  5-bar fractals confirmed with a 2-bar lag, exactly as Round 4 — a swing high at
  bar j (high[j] is the max of highs j−2..j+2) is only known at bar j+2. Nothing
  centered or future is ever used at bar i beyond confirmations dated ≤ i.

## Card 3 — fib_pullback_structural_stop (GBPJPY, SPY, QQQ)

- Signals: **identical** to Round 4 `fib_signals()` — same regime (close > 200-day
  SMA), same 5-bar fractal swings, same impulse-leg tracking (most recent confirmed
  swing low L0 followed by confirmed swing high H0 > L0, one entry per leg, leg
  ends on close above H0 or below L0), same fib zone
  [H0 − 0.618·(H0−L0), H0 − 0.382·(H0−L0)], same bullish-reversal entry condition
  (low ≤ zone top, close inside zone, close > open and close > prior close).
  The Round 4 code is copied and the signal function additionally records, for
  each signal bar, the leg's L0.
- **Only change vs Round 4:** the stop is structural, not 1%. Stop price = the
  signal leg's L0. Exit at L0 on the first bar whose low ≤ L0, checked before the
  target. (Card text says "below the impulse swing low"; the fill convention here
  is exit AT L0 on touch — the same touch-fill convention Round 4 used for its
  stop price. This is slightly conservative vs. a buffer below L0 and is fixed
  here in advance.)
- Target: prior swing high H0 of the leg (exit at H0 if high ≥ H0), unchanged.
- Time stop: 20 trading days, exit at close, unchanged.
- Direct comparison owed in the report: same market, same entries as Round 4's
  fib_pullback_trend — only the stop moved.

## Card 2 — support_resistance_flip (SPY, QQQ daily)

Implementation choices (card gives the concept; these make it executable):

- Resistance level: a price P taken from a **confirmed** swing high. P qualifies
  as a tested level at bar i if, among confirmed swing highs whose confirmation
  bars fall in the trailing 120 bars [i−119, i], at least **3** have prices within
  ±0.5% of P (P itself counts as one). "Touched 3+ times in 120 days" is thus
  counted in confirmed swing highs near one price, not in raw bars — fixed here.
- Candidate tracking: the active resistance is the **most recently confirmed**
  qualifying swing-high price that price has not yet closed above. A new
  qualifying confirmed swing high replaces the candidate.
- Breakout: a bar closes **strictly above** P (close > P) while flat. That arms
  exactly one setup for that breakout.
- Retest window (implementation choice — card is silent): the retest must occur
  within **20 bars after the breakout bar**, otherwise the setup expires and a
  fresh breakout is required.
- Retest hold, precisely: a bar after the breakout bar (and after any bar that
  already closed below P — a close below P at any point after breakout cancels
  the setup) where **all** of:
  - low ≤ P × 1.005 (price actually came back to within 0.5% above the level),
  - low ≥ P × 0.995 (intraday dip did not break more than 0.5% below the level),
  - close ≥ P (the level held on a closing basis).
  First bar satisfying this is the signal; enter next open.
- Stop: the flipped level itself — exit at P on the first bar whose low ≤ P,
  checked before target. (Card: "stop below the flipped level"; fill at P on
  touch, same convention as Cards 1/3 stops.)
- Target: the next resistance above — the lowest confirmed swing-high price
  known at the signal bar that is > P × 1.005 (distinct from P, not just another
  touch of the same level) and above the entry price. If none exists at entry,
  the trade has **no target** and exits only on stop or the time stop
  (card's fallback as specified in the task brief).
- Time stop: 20 trading days, exit at close.
- No 200-day regime filter: the card does not state one, so none is added.
- One entry per breakout; no re-entry on the same breakout after an exit.

## Card 1 — volume_profile_zone (SPY, QQQ daily)

- Volume data: present and real in both CSVs (see Conventions). The card runs
  **as written** — no proxy, no blocked status.
- Profile window: trailing **60 bars ending at the signal bar i** (bars
  i−59..i, all known at close i). Requires i ≥ 199 anyway because of the
  200-day trend rule below, so the window is always full.
- Buckets (fixed, not swept): the window's price range [min low, max high] is
  split into **20 equal-width buckets**.
- Volume allocation (implementation choice for daily bars): each bar's full
  daily volume is assigned to the single bucket containing that bar's **close**.
- HVN: top decile of 20 buckets = the **2 buckets with the highest total
  volume** in the window. Ties: lower bucket index wins (deterministic,
  arbitrary, fixed here).
- "Inside an HVN" at bar i: close[i] lies inside either of bar i's own two HVN
  bucket intervals (each day's membership uses that day's own trailing profile —
  implementation choice; it avoids tracking bucket identity across daily
  recomputation, at the cost of the HVN zones moving day to day).
- Away counter: number of consecutive bars immediately before i whose closes
  were **outside** that bar's HVN (each evaluated on its own profile).
- Entry signal at close i, all required:
  - close[i] inside bar i's HVN,
  - close[i−1] outside bar i−1's HVN (today is the return bar),
  - away counter ≥ 10 (price was away at least 10 consecutive sessions),
  - trend: close[i] > 200-day SMA[i]. The card says "in the direction of the
    200-day trend"; the desk is long-only, so only uptrend (long) entries are
    taken. Downtrend returns-to-HVN are **not** shorted and are simply skipped —
    this restriction is part of the desk's locked rules, documented here.
- Stop: **1% below entry price** (the card's stated stop for Card 1; the
  structural variant is Card 3 and is not conflated into this card). Exit at the
  stop price if low ≤ stop, checked before target.
- Target: nearest level above the entry price among two candidates computed at
  the signal bar:
  - the bottom edge of the next HVN bucket (from bar i's profile) whose bottom
    edge is strictly above close[i];
  - the most recent confirmed swing high (Round 4 fractal convention) that is
    above close[i].
  Whichever candidate is **nearer above the entry price** (next open) is the
  target. If a candidate is ≤ the entry price it is discarded. If neither
  survives, the trade has no target and exits on stop or time stop only.
  Exit at target if high ≥ target.
- Time stop: 20 trading days, exit at close.

## What a pass would mean

A gate pass is a backtest result only. Per Destin's instruction it gets written
up for his approval decision; it does not start live paper trading and
`paper_state.json` is not modified by this run.
