# Gregory Row desk v2 (paper only) — Dec 14, 2026

## What existed (audit)
- Repo: github.com/destined-lab/gregory-row, alive on GitHub Actions (last run Dec 14, 2026 04:57 UTC): stock scan every 15 min in market hours, crypto hourly, backtest Sundays.
- Design: 7 markets, one pre-registered rule each (Rounds 1-2), locked hash-checked risk.py (1% stop, 20% sleeves of a $50 virtual book, long only, correlated-group cap, -10% book halt, market pause rule), and a hard gate: 30+ trades, profitable in both halves, return per unit of drawdown at least buy-and-hold's.
- State: all 7 markets FAILED the gate (Dec 14, 2026 backtest), so the desk has never placed a trade. No ledger or trades file exists. That is the gate working, not a bug.
- The Hold: $10 paper positions in VOO, QQQM, IAU, BNO, ETH/USD placed Oct 21, 2026. Benchmark $50 buy-and-hold book now about $40.81 (down since inception).
- Alpaca paper keys exist as GitHub Actions secrets. They are not connected on the Muse side.

## What v2 adds
1. Round 3 strategies, written before results were seen, untuned:
   - liquidity_grab (daily): low sweeps the prior 20-day low, closes back above it inside a 200-day uptrend; exit on close above the 5-day average, 10 days max, or the 1% stop.
   - swing_donchian (daily): close above the prior 20-day high inside a 200-day uptrend; exit on close below the prior 10-day low or the 1% stop.
2. Agent activity log (agent_log.py): append-only JSONL with roles scanner / signal / risk / execution / review. Every scan, signal, gate block, order, and exit is logged. The mock run produced 1,316 entries including 28 gate blocks.
3. Paper runner (run_paper.py): `mock` mode walks local daily bars with simulated fills; `live` mode runs the same loop on the Alpaca paper API. Only gate-approved markets can open positions. Risk rules unchanged from v1.
4. Dashboard (dashboard.html): Kingsman-green desk view — book state, benchmark curve, all gate verdicts, agent log, proof standard.

## Round 3 backtest results (daily bars, 2011-2026 stocks / 2014-2026 BTC, costs and 1% stop included)
| Market | Strategy | Gate | Trades | Total | Max DD | Halves | Win | Buy-hold |
|---|---|---|---|---|---|---|---|---|
| SPY | liquidity_grab | FAIL | 77 | +2.6% | -9.6% | +5.2% / -2.5% | 57% | +475% |
| SPY | swing_donchian | FAIL | 82 | +25.1% | -12.4% | +9.0% / +14.7% | 33% | +475% |
| QQQ | liquidity_grab | FAIL | 75 | +12.2% | -10.0% | +2.7% / +9.3% | 56% | +1,058% |
| QQQ | swing_donchian | FAIL | 102 | +41.8% | -25.8% | +11.5% / +27.2% | 26% | +1,058% |
| DIA | liquidity_grab | FAIL | 75 | +7.6% | -9.5% | +6.8% / +0.8% | 57% | +311% |
| IWM | liquidity_grab | FAIL | 86 | -20.0% | -20.0% | -9.5% / -11.5% | 42% | +269% |
| IWM | swing_donchian | FAIL | 103 | -37.5% | -40.7% | -15.2% / -26.3% | 14% | +269% |
| GLD | swing_donchian | FAIL | 63 | +43.3% | -18.1% | +11.1% / +28.9% | 24% | +120% |
| USO | swing_donchian | FAIL | 88 | -7.3% | -30.8% | -18.0% / +13.0% | 15% | -56% |
| BTC/USD | swing_donchian | PASS | 97 | +6,982% | -33.2% | +4,649% / +49% | 19% | +10,084% |

Honest read: in a 15-year bull market almost nothing beats buy-and-hold per unit of drawdown with a 1% stop choking every swing. BTC's pass is real under the gate math but fragile: nearly all of it came from BTC's early years, second half only +49% with a 19% win rate. Treat it as a paper experiment, not an edge. Mock 90-day run: 2 BTC paper trades (+8.56%, -1.60%), book $50.70.

Caveats: daily bars approximate the 1% stop (exit at stop when the day's low touches it); Yahoo split-adjusted prices exclude dividends, slightly understating buy-and-hold; paper fills are optimistic; GitHub schedules can run late. Same limits the v1 README already names.

## Proof standard (real money stays locked until all four)
1. Feb 16, 2027 reached (18th birthday; real brokerage is age-blocked before it).
2. 30+ trading days of logged paper trades from `run_paper.py live`.
3. Max drawdown, win rate, and return vs the $50 benchmark reported from agent_log.jsonl and paper_state.json.
4. Destin reviews the full log and decides. No leverage, no margin, no options at any stage of this system.

## Connect Alpaca paper keys on the Muse side (Destin's steps, ~3 minutes)
Keys already exist in GitHub Actions; the Muse side needs its own connection so the desk can run and report here.
1. In Muse, open the Secure Vault custom-connector flow for Alpaca (main chat can send the card; say "connect Alpaca paper").
2. The flow registers provider `alpaca` with hosts paper-api.alpaca.markets and data.alpaca.markets, API-key auth with two headers (APCA-API-KEY-ID, APCA-API-SECRET-KEY). Generate a fresh paper key pair at app.alpaca.markets (Paper Trading -> API Keys) and paste both values only into the secure page. Never paste keys in chat or files.
3. First verification: account read on the paper API (equity + status), then one `run_paper.py live` pass. If a 401/403 comes back, check placement before re-entering anything.
Until then, `mock` mode runs the full loop on local data.

## 7-day test plan (starts on Destin's go)
- Day 1: connect Alpaca paper keys (above); verify account read; run `run_paper.py live` once; confirm the log matches Alpaca's order history (expect zero orders unless BTC signals).
- Days 2-3: daily live runs after market close; check every log entry against Alpaca positions; confirm gate blocks fire on SPY/QQQ signals.
- Day 4: mid-test review: log integrity, stop behavior on any open BTC position, benchmark comparison.
- Days 5-6: continue daily runs; no rule changes mid-test (changes start a new round, pre-registered).
- Day 7: report: trades, win rate, max drawdown, equity vs benchmark, log completeness. Decision: continue to the 30-day proof clock, or write Round 4 rules.

## Deploy path
v2 files are ready to push to destined-lab/gregory-row as a new folder (desk_v2/) plus a workflow job for the daily live run. Pushing needs Destin's approval; nothing has been pushed.
