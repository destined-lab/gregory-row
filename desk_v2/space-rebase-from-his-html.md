# Gregory Row Space — rebase onto Destin's own HTML (Dec 17, 2026)

Destin's direction (via main chat, Dec 17 ~12:03 AM): the Space pulls from
the HTML build HE made — his HTML is the base, reverse-engineer and make
better, do not replace his work with a foreign design.

## His base (source of truth for design)
- ~/workspace/trading-desk/original/hub_template.html (32 KB, his repo build)
- Design system, keep EXACTLY: deep green #07140F ground, cream #E9DFC6
  text, gold #B69145 accents/rules, Bodoni Moda italic serif display type,
  glass panels (frosted, gold hairline borders), monospace micro-labels,
  the SVG scene: SEVEN glass bots — Chairman, Sterling, Bishop,
  Carrington, Professor, Whitfield, Windsor — plus the diamond crawler,
  each bot lights up when it handles the last real run. Subtitle is his:
  "Paper desk. Each bot lights up as it handles the last real run."
- Layout: stat tiles row (equity / return / drawdown / clock), bot scene,
  panels grid (positions, benchmark). hub/benchmark_panel.html is his
  benchmark panel, meant to sit on the same hub.
- Data: the template takes ONE injected payload (__DATA__) — it renders
  whatever the desk feeds it. That is the seam the Space should use.

## What his HTML NEEDS (gaps vs the desk as it stands Dec 17)
1. DATA SHAPE IS STALE. His payload describes the v1 desk (5-7 markets,
   old single gate, $50 undifferentiated book). The desk now runs:
   Hold $25 / desk $25, ONE gate-approved strategy (SPY faber_weekly),
   BTC benched, split gates (trade vs allocation), Rounds 3-9 history.
   The __DATA__ payload must be regenerated from v2/paper_state.json +
   agent_log.jsonl + round reports, in his field layout, not a new one.
2. NO SEAT FOR THE WINNER. Nothing in the scene/panels shows an
   allocation strategy or a weekly signal state (CASH / $705.29 vs
   $732.36 line). The runner's weekly check needs a visible home —
   e.g. one bot (Sterling, the green one) owns the faber_weekly signal,
   lit = in market, dim = cash, with close-vs-line in his tile style.
3. BOT ROSTER = OLD SCRIPT ROLES. His seven bots map to v1 scripts.
   Keep the seven characters and names; re-map duties to the real
   pipeline: Chairman = gate verdicts, Sterling = live runner signal,
   Professor = backtests/rounds, Bishop = benchmark book, Carrington =
   the Hold, Whitfield = risk/brake, Windsor = log/reports. Crawler =
   data pulls (it just hauled 11.9M intraday minutes — it earned it).
4. BENCHMARK PANEL IS A SEPARATE FILE. benchmark_panel.html + the live
   $40.81 benchmark book (separate from backtest buy-and-hold figures)
   should render inside the hub as his panel design intends, fed by
   current numbers.
5. PLAIN-WORDS LABELS. His standing Gregory Row standard: beginner
   words, still detailed. Tile/panel micro-labels stay his style, but
   every number gets a plain caption (what it is, why it matters) —
   the v2 fleet build failed this with chart/pie overload (his words
   on the current Space v2: too many different charts/graphs).
6. STATUS HONESTY. Awaiting-keys, push-blocked, and Round 9
   awaiting-timeframe states must show as desk states in his HUD
   style, not as chat text the Space can't see.

## Improve, don't replace — allowed upgrades
- Feed the template real current state (above) instead of v1 leftovers.
- One chart only if any: the SPY price vs trend line (the one picture
  the strategy actually is). No pie charts, no graph zoo.
- Mobile: his template already collapses tiles 4->2 and hides .hm
  under 700px; keep that behavior.
- Everything else visual: HIS. If a panel doesn't exist in his build,
  build it in his glass/gold/Bodoni language or don't build it.
