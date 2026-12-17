# Round 6 prep — DRAFT pre-registration (Dec 15, 2026)
Status: NOT run. Awaits Destin's Dec 16 gate + stop decisions. No tuning after any run.
Bench widened per Dec 14 directive: three different families, none canonized.

## Why this round is shaped differently (gate math, 2011-2026, 15y)
Round 5 "near-misses" are weaker than they look in annual terms:
- S/R flip QQQ +45.38% = 2.53% CAGR, DD -9.95%, CAGR/DD 0.25
- Volume profile QQQ +18.71% = 1.15% CAGR, DD -7.09%, CAGR/DD 0.16
- QQQ buy-hold +1,057.98% = 17.74% CAGR, DD -35.62%, CAGR/DD 0.50
- SPY buy-hold +475.18% = 12.37% CAGR, DD -34.10%, CAGR/DD 0.36
Old gate (total/DD >= buy-hold) needs, at 10% DD, +297% on QQQ / +139% on SPY.
Short-hold cards (10-20d time stops, 1% stop) have produced 1.5-2.5% CAGR
across Rounds 3-5. They cannot clear that bar; the exposure is too low.
Conclusion: keep hunting short-hold only if the gate changes, AND test
long-exposure allocation families, which are the only ones that can
plausibly beat buy-hold per unit of drawdown without leverage.

## Proposed gate split (Destin decides Dec 16, before any Round 6 run)
- Trade cards (short-hold): old gate unchanged (30+ trades, both halves
  positive, total/DD >= buy-hold).
- Allocation cards (trend/momentum, months-long holds): both halves
  positive, max DD <= 20%, CAGR/DD >= buy-hold CAGR/DD same period,
  switches + exposure reported (30-trade rule replaced: these switch
  rarely by design). Note: Round 5 near-misses would still FAIL this
  (0.25 and 0.16 vs 0.50), so this is not a retroactive pass.

## Card 1: rsi2_pullback (Connors mean-reversion family)
- Markets: SPY, QQQ daily, tested separately. Fits current rules as-is.
- Entry: close > 200d SMA and RSI(2) < 10; enter next open.
- Exit: close > 5d SMA, or 10 trading days, or locked 1% stop. Costs 0.05%/side.
- Thesis: short-term oversold inside an uptrend snaps back. Different
  family from breakout/fib/S-R, all of which failed Rounds 3-5.

## Card 2: faber_trend (Meb Faber trend-allocation family)
- Markets: SPY, QQQ, GLD daily data, monthly decision, tested separately.
- Rule: at month-end, if close > 10-month SMA of month-end closes, hold
  from next open; else cash. Re-check monthly only.
- Exit is the trend rule itself; NO 1% stop (a 1% stop destroys a
  months-long hold). Risk control = 20% sleeve + -10% book halt.
- Needs Destin's stop decision to allow a no-1%-stop allocation card.

## Card 3: dual_momentum (Antonacci rotation family)
- Markets: QQQ vs GLD (growth vs metal, low correlation), monthly.
- Rule: at month-end, hold whichever had the higher trailing 12-month
  return, only if that return > 0; else cash. Switch at next open.
- No 1% stop, same rationale as Card 2. One position at a time.
- Thesis: relative + absolute momentum; "whatever works towards the
  strategy" applied — market chosen per card, named before the run.

## Run protocol once Destin picks gate + stop
Implementation notes written before results, same engine/costs/halves as
Round 5, report trades/switches, win rate, CAGR, max DD, halves, exposure,
buy-hold same period. paper_state.json untouched unless a card passes
the gate Destin chose in advance. Backtest days never count as paper days.
