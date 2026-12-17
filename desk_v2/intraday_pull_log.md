# Intraday data pull log — GBPJPY 1m bid/ask, 2011-01-01 → 2026-12-14
Run Dec 16-17, 2026 (started 2026-12-17 05:03 UTC, finished 05:29 UTC, ~25 min wall clock).
Data only. No backtest was run. Companion to intraday_data_spike.md (Dec 15, 2026).

## Verdict: COMPLETE — cache is READY for a Round 9 backtest

Full window pulled and verified. The only remaining Round 9 blocker is the
pre-registered card (timeframe, regime-filter translation, session, time
stop, cost model, gate comparator — see the spike's homework list), which
is Destin's ruling, not a data problem.

## Where the data lives

`~/workspace/trading-desk/intraday-cache/` — OUTSIDE the git repo, as specified.
Layout (dukascopy-downloader store, Parquet by month):

```
intraday-cache/m1/Forex/Crosses/GBP-JPY/BID/YYYY-MM.parquet   (192 files)
intraday-cache/m1/Forex/Crosses/GBP-JPY/ASK/YYYY-MM.parquet   (192 files)
intraday-cache/_meta/, _logs/duka.log, pull_progress.log
```

Total size on disk: **250 MB** (spike estimated ~0.8 GB; Parquet compressed
better than the sample extrapolation). Columns: time (UTC), open, high, low,
close, volume (Dukascopy tick volume). BID and ASK are separate real series.

## Commands used

```bash
python3 -m venv /tmp/intraday-venv
/tmp/intraday-venv/bin/pip install dukascopy-downloader pandas pyarrow

# per year Y in 2011..2025, plus 2026-01-01..2026-12-14 (script: /tmp/pull_gbpjpy.sh):
/tmp/intraday-venv/bin/python -m dukascopy_downloader download GBPJPY \
  --tf m1 --side BOTH --from YYYY-01-01 --to YYYY-12-31 \
  --data-dir ~/workspace/trading-desk/intraday-cache --no-progress
# defaults: 6 workers, 8 req/s, 8 retries. Every year exited rc=0.
```

Note: the venv is in /tmp and is ephemeral. Recreate it with the two lines
above before any resume/export work; the cache itself is persistent.

## Coverage — verified by reading every Parquet file back

| Side | Total rows | First bar (UTC) | Last bar (UTC) |
|---|---|---|---|
| BID | 5,952,966 | 2011-01-02 22:00 | 2026-12-14 23:59 |
| ASK | 5,952,966 | 2011-01-02 22:00 | 2026-12-14 23:59 |

Combined: **11,905,932 rows**. BID and ASK row counts are identical in
every year. First bar is the Sunday-evening FX open (Jan 1-2, 2011 was a
weekend) — correct, not a gap. Last bar is exactly the ordered end date.

| Year | Rows (per side) | UTC dates present |
|---|---|---|
| 2011 | 374,396 | 312 |
| 2012 | 375,504 | 314 |
| 2013 | 373,190 | 313 |
| 2014 | 373,399 | 313 |
| 2015 | 373,310 | 313 |
| 2016 | 374,120 | 312 |
| 2017 | 373,171 | 312 |
| 2018 | 373,233 | 313 |
| 2019 | 372,881 | 313 |
| 2020 | 373,848 | 314 |
| 2021 | 372,762 | 312 |
| 2022 | 372,423 | 312 |
| 2023 | 371,570 | 311 |
| 2024 | 373,295 | 314 |
| 2025 | 371,652 | 313 |
| 2026 (to Dec 14) | 354,212 | 298 |

**Gap check:** ~311-314 UTC dates/year is the expected signature for FX
(each week contributes a Sunday-evening partial date plus Mon-Fri = ~6
UTC dates x 52 weeks). Every year sits in that band; 2026 is proportional
for a Dec 14 cutoff. **No year looks short; no missing months** (192/192
monthly files per side). Within a day, individual minutes with no ticks
are absent by construction (e.g. 2025-06-03 has 1,423 of 1,440 minutes) —
normal Dukascopy behavior, same as the spike's samples.

## Spot checks

- **2012-01-03 (BID):** 1,440 rows, 00:00-23:59 UTC — a complete minute
  grid, 14 years deep. Deep history serves, not just metadata.
- **2025-06-03 (BID):** 1,423 rows; resamples to **287 five-minute bars**
  (288 theoretical max, one 5m slot empty from missing minutes) —
  confirms the spike's resample claim at full-pull scale.
- **2025-06-03 (ASK):** 1,423 rows, timestamps match BID exactly.
- **Spread sanity (2025-06-03, close-to-close):** median ask-bid spread
  0.019 JPY (~1.9 pips at pip=0.01), min 0.006, ask >= bid on 100% of
  matched minutes. This is a real two-sided series, usable for
  spread-aware fills in place of the flat 0.05% proxy.

## Blockers / gaps

None for the data. Nothing was shrunk: the pull covers the exact window
ordered, both sides, at 1m.

## How to resume / extend (if ever needed)

The downloader is resumable — re-running the same `download` command
fetches only missing chunks (`cached=` count rises). To extend past
2026-12-14 later, run the same command with a later `--to` date, or
`duka update --data-dir ~/workspace/trading-desk/intraday-cache`.
To export a working slice for a backtest, use
`duka export GBPJPY --data-dir <cache> --from ... --to ... --resample 5min -o <file>`
(or read the monthly Parquet files directly with pandas/pyarrow).
Per the spike: do NOT export the whole history to CSV (~325 MB/side);
work from Parquet.
