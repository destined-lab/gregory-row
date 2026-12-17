# Gregory Row — Decision Queue for Dec 16, 2026
Prepared Dec 15, 2026. Each item: the question, why it matters, what each answer does, and the Gregory Row recommendation. Answer by number.

## Q1. Feb 2027 real deposit — exact number?
Real money unlocks Feb 16, 2027 (18th birthday) ONLY if the other proof terms are also met. The deposit is the first real stake the desk trades after the paper proof.
- Why it matters: position sizing, the Hold vs desk split in real dollars, and whether the number is even available depends on operating cash that week — Destin has said he does not know the amount yet and Liquidity has to help set it from what he actually has.
- Options: name an exact dollar figure now (the Space used a $200-$300 placeholder range — that was never his decision), or set a rule instead (e.g. "X% of operating above the $1,000 floor on Feb 15").
- Recommendation: set the rule now, lock the exact dollar on Feb 15 from the liquidity log. Do not pull from reserve, ever.

## Q2. Hold vs desk split of the $50 paper book?
The Hold holds all $50 (VOO/QQQM/IAU/BNO/ETH, $10 each). Desk cash is $0. SPY faber_weekly passed but cannot place a paper trade until desk cash exists.
- Options: (a) Hold $40 / desk $10, (b) Hold $25 / desk $25, (c) Hold $0 / desk $50 (liquidate the Hold legs on paper), (d) another split.
- Why it matters: the split IS the paper book the proof is measured on, and it sets the real-money template for Q1's deposit.
- Recommendation: (b) 25/25 — the Hold keeps doing its job as the slow benchmark-adjacent book, the desk gets enough to make the proof real.

## Q3. Allocation sizing — 20% sleeve or 100% of desk cash?
Desk risk.py locks sleeves at 20% (built for trade cards holding several positions). faber_weekly holds ONE asset at a time and its backtest equity curve assumes the allocation book is fully invested when the signal is on.
- If 20% sleeve: paper returns and drawdowns come in at roughly 1/5 scale vs the backtest — the proof will not match the gate numbers.
- If 100% of desk cash: paper proof matches the backtest construction; risk control is the trend exit itself + the gate's 20% DD cap.
- Recommendation: allocation cards = 100% of desk cash (one position max). Trade cards keep the 20% sleeve. This is a sizing rule change for allocation only, recorded before any live paper trade.

## Q4. Does the -10% book halt bind the allocation position?
risk.py halts the book at -10%. faber_weekly's backtested max drawdown is -19.48% — it passes BECAUSE it rides through -10% weeks and exits on the weekly trend check.
- If the halt force-exits at -10%: the live strategy is no longer the backtested strategy; the proof is invalid.
- If the halt only pauses NEW entries and alerts Destin (no forced exit of an allocation position): the strategy runs as tested, and Destin still gets a hard alarm at -10%.
- Recommendation: halt = pause new entries + immediate alert, never a forced exit of an allocation position. Trade cards keep the hard halt as written.

## Q5. BTC swing_donchian — live paper too, or benched?
It passed the Round 3 gate (+6,982%, 97 trades) and sits in paper_state.json as gate-approved, but the pass is fragile: +4,649% first half vs +49% second, 19% win rate, -33% max DD.
- If it trades live paper alongside faber_weekly: two proof tracks at once, but desk cash splits further and the fragile strategy can poison the book's drawdown and the -10% alert.
- If benched: the desk's first proof is the clean allocation pass only; BTC stays a backtest artifact until a future round re-tests it under the gate split.
- Recommendation: bench it. One clean proof first.

## Q6. Approve the v2 push to GitHub?
v2 (runner, agent log, dashboard data, Rounds 3-7) is built locally and never pushed. The autonomous runner needs to live on GitHub Actions (daily/weekly schedule) so it executes whether or not a chat is open.
- Question: approve pushing v2 to destined-lab/gregory-row as desk_v2/ with its workflow, yes or no?
- Recommendation: yes — without it, "autonomous" depends on this chat being awake.

## Q7. Execution alerts — every switch, or Sunday report only?
Under the autonomous spec there is NO per-trade approval — that is already decided and does not come back. This question is only about how he HEARS about executions.
- faber_weekly switches ~2-3 times a year (40 switches in 15 years), checks every Friday close, executes next open.
- Options: (a) a message on every execution + the Sunday report, (b) Sunday report only.
- Recommendation: (a) — at 2-3 a year it is signal, not noise.

## Q8. Round 8 in parallel — draft it now or park it?
dual_momentum_daily_exit failed on ONE term (DD -25.08% vs 20% cap) and now beats QQQ on CAGR/DD. Round 7's cadence evidence says weekly beat daily on Faber. The natural next card is dual_momentum_weekly_exit: monthly selection, weekly trend exit, written fresh — not a tweak of the Round 7 card.
- Options: (a) draft/pre-register Round 8 now and run it while the paper clock starts, (b) park all new rounds until the 30 paper days are logged.
- Recommendation: (a) — backtests cost nothing and do not touch the live paper proof.

## Not a question — the Wednesday action
Rotate the Alpaca paper keys in Alpaca and bring the fresh pair through the Secure Vault flow only. The pasted pair is exposed and dead. First weekly check after keys land: Friday close, execute Monday open if the signal is on. Whether the first paper action is buy or stay-cash depends on that Friday's SPY trend check — the runner reports it, nobody guesses it now.

## The honest frame on "printing cash"
Everything above is PAPER. The autonomous spec starts the 30-day proof clock; it does not print real money. Real cash waits for: Feb 16, 2027 + 30 logged paper days + reported drawdown/win rate/benchmark + Destin's full-log review. That lock is his and it does not move.
