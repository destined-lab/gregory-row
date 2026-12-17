# Gregory Row — Operating Model
Updated: Dec 14, 2026 late (Destin's directives)

## Autonomous execution
- The paper runner executes any strategy that has PASSED the gate, on its schedule, with no per-trade approval.
- Locked risk rules apply to every execution: 1% stop unless Destin changes it on Dec 16, 20% sleeves, -10% book halt, long only, one position per correlated group.
- Every execution is written to agent_log.jsonl and included in the Gregory Row report.
- Nothing trades until a strategy passes the gate. Current candidates: Round 5 cards in strategy-cards-round5.md.
- Live desk state as of Dec 14, 2026: flat, 0 of 7 original rules approved, desk cash $0 (Hold holds $50), benchmark $40.81.
- Round 3 exception note: BTC/USD swing_donchian passed its Round 3 gate test (fragile, see README_V2.md). Mock paper_state.json reflects mock runs only, not live trades.

## Market selection
- Not locked to a fixed list. Destin, Dec 15, 2026: "Whatever works towards the strategy."
- Each strategy card names its market(s) before any backtest, chosen for fit to that strategy's thesis/source — e.g. GBPJPY for McLaurin's fib because that is his market, SPY/QQQ for daily equity cards, BTC/USD where the Round 3 pass lives.
- The original 7 desk markets (SPY, QQQ, BTC/USD, GLD, USO, DIA, IWM) are the default universe, not a ceiling. A market outside them enters only via a pre-registered card that names it and says why — never by expanding the universe after seeing results.

## Study bench
- McLaurin is one profitable trader, not the best and not canon.
- Bench is widened: multiple profitable traders and approaches, compared.
- Learnings enter only as pre-registered strategy cards. No live rule changes from study. Profitability claims are not proof — the gate is.

## Real-money lock
Unchanged. All four required before any real money:
1. Feb 16, 2027 reached
2. 30+ logged paper trading days
3. Drawdown / win rate / benchmark reported from the log
4. Destin reviews the full log and decides
No leverage, no options, at any stage.

## Alpaca keys
- The pair pasted in chat Dec 14, 2026 is EXPOSED. Do not use, do not store, do not record values.
- Destin is rotating in Alpaca. Fresh paper pair arrives only via Secure Vault flow.
- Never ask for keys in chat. Never accept pasted keys.

## Round 5 backtests — ran Dec 14, 2026

All three pre-registered Round 5 cards were backtested Dec 14, 2026
(`round5_backtest.py`, results `round5_results.json`, full report
`round5_report.md`, implementation choices fixed in advance in
`round5_implementation_notes.md`). **0 of 7 card×market tests passed the gate;
nothing was approved for paper trading and `paper_state.json` is unchanged.**

- fib_pullback_structural_stop: FAIL all — GBPJPY −2.15% (14 trades), SPY −5.66%, QQQ −2.11%. Structural stop raised win rates but widened losses; fib on daily bars fails under both stops.
- support_resistance_flip: FAIL — SPY −3.78%; QQQ +45.38% (failed only the return-per-drawdown vs buy-and-hold criterion).
- volume_profile_zone: FAIL — SPY −9.98%; QQQ +18.71% (failed only the return-per-drawdown vs buy-and-hold criterion). Volume data was present in the SPY/QQQ CSVs; the card ran as written.

## Gate split — APPROVED Dec 15, 2026 (Destin)
- Trade cards (short-hold): old gate unchanged — 30+ trades, both halves positive, total/DD >= buy-and-hold. 1% stop stays for trade cards.
- Allocation cards (trend/momentum, months-long holds): both halves positive, max DD <= 20%, CAGR/DD >= buy-and-hold CAGR/DD same period, switches + exposure reported (30-trade rule replaced). NO 1% stop on allocation cards.
- This split was approved before any Round 6 run. It is not a retroactive pass for Round 5 (near-misses would still fail it).
- Round 6 approved to run as written in strategy-cards-round6-draft.md on Dec 15, 2026.

## Round 6 backtests — ran Dec 15, 2026

All three pre-registered Round 6 cards were backtested Dec 15, 2026 under the
approved gate split (`round6_backtest.py`, results `round6_results.json`, full
report `round6_report.md`, implementation choices fixed in advance in
`round6_implementation_notes.md`). **0 of 6 card×market tests passed; nothing
became eligible for paper trading and `paper_state.json` is unchanged.**

- rsi2_pullback (trade gate): FAIL — SPY −7.49% (170 trades), QQQ −7.09% (193 trades). No edge; ~half of trades stopped out at −1.1%.
- faber_trend (allocation gate): FAIL — SPY +144.69% (CAGR 6.15%, DD −26.19%), QQQ +428.48% (CAGR 11.74%, DD −28.56%), GLD +66.32% (CAGR 3.45%, DD −31.37%). All breach the 20% drawdown cap and trail buy-and-hold on CAGR/DD; GLD also fails both-halves.
- dual_momentum QQQ–GLD (allocation gate, judged vs QQQ buy-and-hold): FAIL — +537.35% (CAGR 13.14%, DD −29.61%, CAGR/DD 0.44 vs 0.50). Strongest result in six rounds; fails the drawdown cap and CAGR/DD.

## Round 7 — APPROVED Dec 15, 2026 (Destin)
Design (proposed by Gregory Row Agent, approved as written): exit fast, re-enter slow.
1. dual_momentum_daily_exit — same monthly QQQ vs GLD selection as Round 6 Card 3, plus a daily exit overlay: held asset closes below its 200-day SMA -> exit to cash next open; re-entry only at the next monthly rotation check. Allocation gate unchanged, DD cap stays 20%.
2. faber_weekly — Faber trend checked weekly (week-end close vs 10-month SMA of month-end closes), SPY and QQQ separately. Allocation gate.
3. faber_daily — Faber trend in daily form (close vs 200-day SMA, checked daily), SPY and QQQ separately. Allocation gate.
No parameter changes after results. A pass is flagged for Destin; paper_state.json is not auto-updated.

## Round 7 backtests — ran Dec 15, 2026

All three pre-registered Round 7 cards were backtested Dec 15, 2026 under the
allocation gate, cap unmoved (`round7_backtest.py`, results
`round7_results.json`, full report `round7_report.md`, implementation choices
fixed in advance in `round7_implementation_notes.md`). **1 of 5 tests passed;
`paper_state.json` is unchanged.**

- faber_weekly SPY: **PASS — eligible, written up for Destin.** +192.09% (CAGR 7.41%, DD −19.48%, CAGR/DD 0.38 vs buy-and-hold 0.36, both halves positive, 20 spells, 40 switches, 80% exposure). First allocation-gate pass in seven rounds; independently reproduced before reporting. Live paper still needs the Dec 16 cash-split decision and rotated keys.
- faber_weekly QQQ: FAIL — +448.50% (CAGR 12.01%, DD −26.55% breaches cap, CAGR/DD 0.45 vs 0.50).
- faber_daily: FAIL — SPY +187.48% (DD −22.77%, CAGR/DD 0.32 vs 0.36); QQQ +444.43% (DD −24.58%, CAGR/DD 0.49 vs 0.50). Daily checking whipsaws (82/68 switches, win rates 29%/26%).
- dual_momentum_daily_exit QQQ–GLD: FAIL on the drawdown cap alone — +486.76% (CAGR 12.52%, DD −25.08%); CAGR/DD 0.50 now edges above QQQ buy-and-hold's 0.50, both halves pass. vs Round 6 monthly-only: DD improved −29.61% → −25.08% for −0.62pp CAGR.
- Cadence verdict: faster exits cut drawdown in every test; weekly beat daily (monthly too slow, daily twitchy).

## Pending decisions (Destin, due Dec 16) — full detail in decision-queue-dec16.md
Resolved: gate split (approved Dec 15), 1% stop stays for trade cards / waived for allocation cards, Round 7 ran with SPY faber_weekly passing.
ALL SETTLED Dec 15, 2026 (Destin: "go with your calls on the rest"):
1. Feb 2027 deposit RULE: on Feb 15, 2027, deposit = 20% of operating cash above the $1,000 floor, ONLY if the full paper proof passed (else $0), never from reserve. Exact dollar locks Feb 15.
2. Split: Hold $25 / desk $25 of the $50 paper book.
3. Allocation sizing: 100% of desk cash, one position max. Trade cards keep 20% sleeves.
4. -10% brake for allocation: pause new entries + alert Destin, NEVER a forced exit. Trade cards keep the hard halt.
5. BTC swing_donchian: BENCHED. No meme coins. One clean SPY proof first.
6. v2 push to GitHub: APPROVED (desk_v2/ + workflow).
7. Alerts: a message on every execution + the Sunday report.
8. Background testing: APPROVED — Round 8 (dual_momentum_weekly_exit) + intraday data groundwork for a future McLaurin day-trading round, in parallel with the paper proof.
Only remaining blocker for live paper: Wed — Destin rotates Alpaca paper keys, fresh pair via Secure Vault only.

## Live paper build — Dec 15, 2026
- Runner built: `faber_weekly_runner.py` — SPY faber_weekly exactly as Round 7 Card 2, signal logic imported from `round7_backtest.py`. Verified Dec 15: backtest reproduced exactly (20 spells, 40 switches, total +192.09%) and the runner's last 8 week-end signals match the backtest decisions map bar-for-bar. Modes: `mock` (local CSV, simulated, logs every check to `agent_log.jsonl`) and `live` (Alpaca paper via `alpaca_client.py`, env keys only; with no keys configured it fails cleanly with a "keys not connected" message and places NO orders — verified).
- Current signal (from data, Dec 15): **CASH.** Last completed week-end Fri Dec 11, 2026: SPY close $705.29 vs trend line $732.36 (10-month SMA through Nov 2026 month-end). SPY's last close in data is $700.22 (Mon Dec 14), also below the line. Staying in cash is the strategy working, not a failure to start.
- Settled decisions applied to `paper_state.json` Dec 15, 2026: book $50 = Hold $25 (legs unchanged, tracked separately) + desk cash $25 on SPY faber_weekly at 100% of desk cash, one position; BTC/USD swing_donchian marked BENCHED (Round 3 pass noted, not live-paper approved); -10% brake = pause new entries + alert flag, never a forced exit; pre-decision mock state preserved verbatim in `paper_state_mock_archive.json`. Mode stays "mock", `live_status: "awaiting_keys"`.
- Workflow ready: `desk_v2_workflow.yml` (lands at `.github/workflows/desk-v2.yml`) — Fridays 21:30 UTC after US close + manual dispatch; Alpaca paper keys referenced only as GitHub secrets (`APCA_API_KEY_ID` / `APCA_API_SECRET_KEY`, mapped to the `ALPACA_KEY` / `ALPACA_SECRET` env names `alpaca_client.py` reads).
- Push result: **BLOCKED Dec 15, 2026.** Destin approved the push and the snapshot was approved at the write prompt, but GitHub rejected it: `403 Resource not accessible by integration` on `POST /repos/destined-lab/gregory-row/git/trees` — the Muse GitHub App installation can read this repo (head verified `fd7b8d8` before and after; `desk_v2/` still absent remotely, no partial commit) but does not have write (Contents) access to it. Fix is on the GitHub side: grant the Muse GitHub App write access / include this repo with write permission in the installation. The staged snapshot is kept at `~/workspace/trading-desk/push_staging/` (49 files, manifest `push_paths.bin`) so the push can be re-run as-is once access is granted. No sync record was advanced (no confirmed success).
- `live_status: awaiting_keys` — live paper starts only when Destin's rotated Alpaca paper keys land via Secure Vault (scheduled Wed Dec 16).
- Staging refreshed Dec 16, 2026: `push_staging/` re-synced to current v2 state (52 payload files, ~3.5 MB, incl. Round 8 files, `intraday_data_spike.md`, `strategy-cards-round9-draft.md`, intraday sample CSV; `push_paths.bin` regenerated; see `push_staging/MANIFEST.md`). GitHub read access re-verified Dec 16 (remote head `9243116`, the repo's own v1 bot commits; `desk_v2/` still absent remotely). Write access NOT re-tested — no push was attempted; the Dec 15 403 stands until Destin grants the Muse GitHub App write (Contents) access.

## Dashboard Space
A Gregory Row Space is being built from main chat. Source of truth for it:
- v2/paper_state.json — book / mock state
- v2/agent_log.jsonl — executions and gate blocks
- v2/README_V2.md — desk audit, Round 3 results, proof standard
- v2/strategy-cards-round5.md — Round 5 candidates
- This file — operating model, locks, decision queue
Keep these current; do not invent state the files do not show.
