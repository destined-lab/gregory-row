# Round 5 strategy cards (pre-registered Dec 14, 2026, from Destin's game intake)

Written before any backtest. Gate applies unchanged. No tuning after results.

## Card 1: volume_profile_zone
- Market: SPY, QQQ daily (desk standard); intraday adaptation is a later card.
- Thesis (source: KJ panel, Dec 14, 2026): volume profile shows where the most participation actually traded; price returning to a high-volume node is where setups form. "Wait for price to get to that volume area, then look for setup in that area."
- Entry: compute trailing 60-day volume profile by price bucket; high-volume node (HVN) = top decile bucket. When price closes back into an HVN from above/below after being away 10+ sessions, enter next open in the direction of the 200-day trend.
- Exit: 1% stop (pending Destin's stop decision) or structural variant below swing low as Card 3; target = next HVN or prior swing high; time stop 20 days.

## Card 2: support_resistance_flip
- Thesis: support is the floor, resistance is the roof; a broken roof that holds on retest becomes a floor.
- Entry: level = swing high/low touched 3+ times in 120 days; breakout close through resistance, retest holds within 0.5%, enter next open.
- Exit: stop below the flipped level; target next resistance; time stop 20 days.

## Card 3: fib_pullback_structural_stop
- Same entries as Round 4 fib_pullback_trend; only change: stop below the impulse swing low instead of 1%. Exists to answer Destin's stop decision with data: Round 4 showed the 1% stop sits inside fib-zone noise.

## Backtesting doctrine (from the same session)
Backtesting is the skill gate: "if you can't backtest, you won't get good at day trading in the time span you want." FX Replay is the reference UX (replay with win-rate visibility); the desk reverse-engineers that capability in-house (replay mode + per-trade stats) instead of subscribing. TradingView replay is insufficient per source; desk uses its own engine regardless.
