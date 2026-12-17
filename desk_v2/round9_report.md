# Round 9 Report — Fib, both versions, intraday (Dec 17, 2026)

Cards locked before the run (`strategy-cards-round9.md`); implementation
choices fixed in advance (`round9_implementation_notes.md`). Full window
2011–2026, GBPJPY, real bid/ask costs (entries at ask, exits at bid — no
flat fee proxy), locked 1% stop on both cards. One run, no tuning.

## CARD A — fib_touch_extension (KJ's version, 4H touch + extension target)

**VERDICT: FAILED the gate.** −69.07% total over the full window.
**EVIDENCE:** 1,172 trades · CAGR −7.09% · max drawdown −70.49% ·
win rate 53.2% · average trade −0.10% · exits: 415 stops, 383 full
extension runs (80% at −27% extension + runner to −61.8%), 223 time
stops, 128 partial-then-time, 22 partial-then-stop.
**Gate table:**

| Criterion | Needed | Got | Pass? |
|---|---|---|---|
| Trades | 30+ | 1,172 | ✅ |
| Total return | > 0 | −69.07% | ❌ |
| Profitable in both halves | both > 0 | −52.17% / −35.33% | ❌ |
| Return per unit of drawdown | ≥ buy-and-hold's 1.80 | −0.98 | ❌ |

**What it means:** his entry and target, tested his way on his pair,
lose steadily in both halves of 16 years. The extension target does get
hit often (383 full runs) — the problem is the other 789 trades bleed
more than the runners pay. This is not a trade-count problem (Round 4's
excuse); with 1,172 trades the sample is large and the average trade is
negative.

## CARD B — fib_pullback_hybrid (the desk hybrid, 5M + reversal close + 200-day filter)

**VERDICT: FAILED the gate.** −58.71% total over the full window.
**EVIDENCE:** 5,519 trades · CAGR −5.40% · max drawdown −61.69% ·
win rate 89.1% · average trade −0.02% · exits: 4,948 targets, 486 stops,
85 time stops.
**Gate table:**

| Criterion | Needed | Got | Pass? |
|---|---|---|---|
| Trades | 30+ | 5,519 | ✅ |
| Total return | > 0 | −58.71% | ❌ |
| Profitable in both halves | both > 0 | −37.52% / −33.92% | ❌ |
| Return per unit of drawdown | ≥ buy-and-hold's 1.80 | −0.95 | ❌ |

**What it means:** the desk's confirmation rules produce a strategy that
wins 9 times out of 10 and still loses money. The wins are small (price
only has to climb back to the old swing high), the 1% stops are rare but
full-size, and the real bid/ask spread is charged on all 5,519 round
trips. Winning often is not the same as having an edge.

## Head-to-head

| | Card A (his) | Card B (desk hybrid) |
|---|---|---|
| Timeframe | 4H | 5M |
| Trades | 1,172 | 5,519 |
| Total | −69.07% | −58.71% |
| Max drawdown | −70.49% | −61.69% |
| Win rate | 53.2% | 89.1% |
| Average trade | −0.10% | −0.02% |
| Gate | FAIL (3 of 4) | FAIL (3 of 4) |

Comparator, same for both: GBPJPY buy-and-hold +64.54%, max drawdown
−35.78%, return/drawdown 1.80. Doing nothing beat both fib versions by
over 120 points.

## Against Rounds 4–5 (daily fib, same gate language)

Round 4 GBPJPY fib: 15 trades, −1.95%, failed on count AND profit.
Round 5 (structural stop): 14 trades, −2.15%, same. The open question
after those rounds was whether fib only failed because daily bars
starved it of trades. Round 9 removes that excuse: at 1,172 and 5,519
trades, in his version and in ours, with real spread costs, it still
loses in both halves.

## Standing term — fib is closed

Both cards failed, so per the term set before the run: **fib is closed
for good on this desk.** No third version, no retest with a friendlier
stop, no new timeframe. KJ McLaurin's method was tested three ways
across three rounds (daily desk version, 4H his version, 5M desk
hybrid) and failed the same gate every time.

**DELTA:** Rounds 4–5 left one honest question open; Round 9 answers it.
Nothing about the live desk changes — faber_weekly SPY remains the only
gate-approved strategy and stays first in line for the paper proof.
**BLOCKER:** None for this round. (The desk's standing blockers —
GitHub write access and the fresh Alpaca keys — are unchanged and
unrelated to this result.)
**NEXT:** Destin's call on where the study bench points next. This
desk's recommendation: nothing new enters testing until the
faber_weekly paper proof is running — the one strategy that passed
is still waiting on keys, and it outranks any new card.
