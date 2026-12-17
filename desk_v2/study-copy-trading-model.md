# Study: The Copy-Trading Model — How It Works, The Catch, Paper-Only Fit for Gregory Row

Prepared for the Gregory Row desk (paper only). Researched Dec 16, 2026.
Every platform claim is labeled with its source. Where a number comes from a third-party
review or dataset rather than the platform itself, that is stated. Anything not verified
is marked **unverified**.

Desk rules this study is judged against: paper only (Alpaca paper); no real money until
Feb 16, 2027 + 30 logged paper days + owner's full-log review; no leverage, no options;
a strategy trades only after it passes a pre-registered backtest gate.

---

## 1. How the model actually works, platform by platform

The shared shape: a **lead trader** trades their own account. A **follower** links an
allocation; the platform mirrors the lead's positions into the follower's account,
sized proportionally (lead risks 10% of equity → copy risks 10% of the copy allocation)
or at a fixed amount per trade. The lead is paid either a **share of follower profit**
(usually with a high-water mark, so the same profit is never charged twice), a **share
of assets under copy**, a **fee commission rebate**, a **subscription**, or some mix.
The follower always still pays normal trading fees/spreads on top.

### eToro — CopyTrader / Popular Investor Program
- Follower side: pick an investor on the Copy Discover page, set an amount, hit COPY.
  Minimum **$200 per trader**, minimum **$1 per copied position** (smaller positions
  are skipped), max $2,000,000 per trader, up to 100 traders at once. Copying mirrors
  the trader's whole portfolio in proportion, including their stop-loss/take-profit
  changes and closes. A Copy Stop-Loss closes the whole copy if it falls by a set
  percentage — default **40%**, adjustable 5%–95%. Trades "typically executed in less
  than a second" after the copied trader's. No extra charge for copying; normal
  spreads/fees still apply. *(Source: eToro, https://www.etoro.com/copytrader/ and
  https://www.etoro.com/copytrader/how-it-works/)*
- Lead pay — **NOT a profit share.** eToro pays Popular Investors itself, as a
  percentage of **assets under copy (AUC)**, monthly. The follower pays the lead
  nothing directly. *(Source: eToro, https://www.etoro.com/copytrader/)*
- Lead eligibility (program now also branded "Pro Investor"): at least $2,000 equity,
  2 months of trading history on eToro, max daily **risk score ≤ 7**, worst weekly
  drawdown no deeper than −25%, no single position over 50% of portfolio, ≥30%
  profitable months, ≥3 instruments traded in the last 12 months. Tiers: Cadet (no
  payment) → Champion (1.5%/yr of AUC, min $250 / max $500 per month; needs $50K avg
  AUC, $10K equity, 5 copiers) → Elite (1.5%/yr of AUC up to $10M; $400K AUC, $50K
  equity, 10 copiers) → Elite Pro (1.5% up to $20M–$30M AUC, 0.5% above; $10M AUC,
  $100K equity). *(Source: eToro, https://www.etoro.com/copytrader/popular-investor/)*
- US note: secondary coverage reports Popular Investors are **not paid by eToro in the
  USA** and CopyTrader is not available in all US states. *(Source: Blockchaincenter
  review of eToro, https://www.blockchaincenter.net/product/etoro-broker/etoro-copy-trading/
  — third-party, treat as indicative.)*
- Stats followers see: public profile with monthly returns, portfolio composition,
  copier count, assets under copy, max drawdown, trading history, and a **risk score
  (1–10)** based on portfolio volatility. History shown month-by-month; 12+ months is
  visible where it exists. *(Source: eToro profile/discover pages via
  https://www.etoro.com/copytrader/; profile detail per CopyTraderCerno review,
  https://copytradecerno.com/en/reviews/etoro-copytrader/)*

### Bybit — Copy Trading (Classic / Pro / TradFi)
- Classic copies **USDT perpetual contracts only** — i.e., leveraged crypto futures.
  Follower chooses **Smart Copy** (proportional to both balances) or **Advanced Copy**
  (fixed margin per trade, own leverage settings). Minimum to follow: **100 USDT**
  (a Master Trader can set a higher minimum). Followers copy only trades placed
  *after* they start following. *(Source: Bybit, https://www.bybit.com/en/learn/read-to-earn/futures-copy-trading)*
- Lead pay — **profit share of follower net profit**, ratio set by the master's rank:
  Cadet 10%, Bronze 10%, Silver 12%, Gold 15%. Net profit = position P&L minus open
  and close fees. Bybit pre-deducts the share from daily profits and settles weekly
  (settlement 3AM UTC Mondays; cycle Sat 00:00 UTC – Fri 23:59:59 UTC); the master is
  paid only if the follower's closed positions are net profitable over the cycle, and
  over-deductions are refunded. *(Source: Bybit Help Center, mirrored at
  https://testnet.bybit.com/en/help-center/article/Copy-Trading-Profit-Sharing-Explained)*
- TradFi copy trading (gold/FX/indices) uses higher ratios — 15%/20%/25%/30% by rank —
  and an explicit **high-water mark**: profit share is charged only on cumulative net
  profit above the previous peak; losses must be fully recovered before the master
  earns again. *(Source: Bybit Help Center, https://www.bybit.com/help-center/article/Copy-Trading-Gold-FX-Profit-Sharing-Explained)*
- Lead eligibility: for Classic, Bybit's help material indicates **no performance
  requirements to apply** — any user can apply via a subaccount; rank (Cadet→Gold) is
  then driven by balance, 7-day cumulative profit and 7-day max drawdown. *(Source:
  Bybit Help Center summarized at https://top.plonex.trade/guides/how-to-become-master-trader-bybit/;
  the "no performance requirements" point is third-party reporting of Bybit's help
  center — treat exact thresholds as in-app only.)*
- Stats followers see: profile with ROI, P&L, max drawdown, win rate, AUM, follower
  count, trading history; leaderboard categories include 7-day and 90-day ROI boards.
  *(Source: Bybit, https://www.bybit.com/en/learn/copy-trading/how-to-choose-master-trader;
  profile fields per CopyTraderCerno review, https://copytradecerno.com/en/reviews/bybit/)*

### Bitget — Copy Trading (Elite Traders)
- Follower moves funds into a dedicated copy account (minimum **50 USDT**), picks an
  elite trader, chooses a mode: proportional/fixed-ratio, fixed amount, or multiplier
  of the trader's size ("smart copy" mirrors the same % of funds the trader uses).
  Up to 10 elite traders at once in separate sub-accounts (per third-party guide).
  *(Sources: Bitget Support — Spot Copy Trading Guide for Elite Traders,
  https://www.bitget.com/support/articles/12560603844617; BitCopy review,
  https://bitcopy.io/exchanges/bitget/)*
- Lead pay — **profit share set by the trader within a tier cap**: futures tiers
  Bronze 10%, Silver 11%, Gold 12%, Platinum 14%, Extraordinary 15%, Legend 20%
  (spot elite traders capped at 10%). Bitget's own fees material elsewhere describes
  follower profit share as "typically 10% to 20%." Profit share runs on a
  **high-water mark** — charged only on profit above the highest previously settled
  point — and settles daily (00:00 UTC+8) once positions are closed; share is
  pre-deducted at close and any over-deduction refunded. *(Sources: Bitget Support —
  Copy Trading: Profit-Sharing for Traders, https://www.bitget.com/en-CA/support/articles/9083311039641;
  Bitget Elite Trader Tiers, https://www.bitget.com/ru/support/articles/12560603792251;
  HWM mechanics summarized from Bitget Support at https://bitqed.com/bitget-copy-trading-guide/)*
- Lead eligibility: KYC-verified account, apply as elite trader, set a profit-share
  ratio; tier advancement is evaluated weekly on 7-day futures volume plus copier
  assets or copier count; copier caps rise by tier (500 → 1,000). *(Source: Bitget
  Support, tier article above.)*
- Stats followers see: trader profile with ROI, win rate, drawdown, follower count,
  copier assets, and the trader's profit-share ratio before following. *(Source:
  Bitget Support, spot elite trader guide above.)*

### Binance — Copy Trading (Spot + Futures)
- Follower picks a lead **portfolio**, sets **Fixed Ratio** (proportional) or
  **Fixed Amount** (set cost per order). Copy amount range **10 to 300,000 USDT**
  (default minimum 10 USDT). Futures followers can set a max entry slippage
  (0.1%–3%; copy is cancelled if price moved beyond it) and a portfolio stop loss.
  *(Sources: Binance Support — Spot Copy Trading Guide,
  https://www.binance.com/en/support/faq/detail/abc27f5949cf46d9801d31b5e33d0b38;
  futures settings per https://bnaiai.com/en/copy-trading-guide.html, third-party
  summary of Binance's rules.)*
- Lead pay — **10% profit share + 10% of followers' trading fees**, settled weekly
  (cycle Mon 00:00 UTC – Sun 23:59:59 UTC, paid by end of Monday, only when no open
  orders remain). Spot copy trading: flat 10% profit share. Futures: public
  portfolios default to 10%; leads can earn **up to 30%** profit share depending on
  their badge/tier. The settlement formula — max[(total realized + unrealized P&L)
  × share % − already-shared profit, 0] — is effectively a high-water mark: weeks
  that don't exceed prior shared profit pay zero. *(Sources: Binance Support spot
  guide above; Binance — Lead Trader Benefits in Futures Copy Trading,
  https://www.binance.bh/en/support/faq/detail/ea9bacf82b9e4ddfae50ebc98565241b)*
- Lead eligibility: KYC with proof of address, and a lead portfolio funded with at
  least **500 USDT** (max 250,000 USDT); public portfolios capped at 200 copier
  slots by default, expandable to 800. *(Source: Binance Support — How to Lead
  Trade on Binance Futures, https://www.binance.com/en/support/faq/detail/6acfb4c1f50c4db1b9e915181ff31a4c)*
- Stats followers see: portfolio ROI, P&L, max drawdown (MDD), Sharpe ratio
  (added as a selection metric), copier count, and portfolio history.
  *(Sources: Binance blog, https://www.binance.com/en/blog/markets/5572340705500650969;
  Binance Square "Discover" announcement, https://www.binance.com/en/square/post/6491600535849)*

### Darwinex — DARWINs (the regulated, index-style variant)
- Not trade-by-trade copying: a trader's strategy is wrapped into a **DARWIN**, a
  risk-managed index. Darwinex's own risk engine re-sizes the strategy to a target
  risk band (3.25%–6.5% monthly VaR at 95%), independent of the trader's own
  leverage — investors buy the index, and the underlying live trades are not
  exposed. Minimum investment **200 units** (EUR/USD/GBP). *(Sources: Darwinex Help —
  DARWIN Investment Conditions, https://help.darwinex.com/investments-costs;
  Performance Fees for DARWIN Providers, https://help.darwinex.com/performance-fees-darwin-provider)*
- Fees: **1.2%/yr management fee** to Darwinex plus a **20% performance fee on
  third-party profit above the high-water mark**, calculated quarterly — **15% to
  the trader, 5% to Darwinex**. Darwinex discloses "divergence": the gap between
  the DARWIN's theoretical return and what investors actually get. *(Sources:
  Darwinex Help, https://help.darwinex.com/investments-costs and
  https://help.darwinex.com/performance-fees)*
- This is the closest any platform gets to a "gate": a third party (Darwinex)
  normalizes risk before anyone can allocate. Still not a backtest gate — the
  track record is live-only and the provider's raw strategy is not disclosed.

### ZuluTrade — the multi-broker middleware variant
- ZuluTrade is not a broker: it bridges a follower's own account at a partner broker
  (MT4/MT5/ActTrader/X Open Hub) to independent **Leaders**. Anyone can sign up as
  a Leader, trading a real *or demo* account (demo leaders are badged as such);
  every leader action is broadcast and auto-executed in followers' broker accounts.
  Followers set allocation/lot sizing per leader and can arm **ZuluGuard**, which
  closes trades and unfollows a leader if floating drawdown hits a preset limit.
  *(Source: ZuluTrade User Guide, https://www.zulutrade.com/user-guide)*
- Pay: two account models — **Classic** (leader/ZuluTrade compensated via broker
  spread markup/rebates, i.e., paid on volume, win or lose) and **Profit Sharing**
  (monthly subscription plus a performance fee on net monthly profit above each
  provider's high-water mark). Third-party reviews put the profit-sharing account
  at ~$30/month + **25%** performance fee, and typical leader profit share at
  20–25%. *(Sources: ZuluTrade User Guide, payments section, above; fee figures per
  https://hnlgrowth.com/blog/zulutrade-review and https://top30forexbrokers.com/broker/zulutrade-review/
  — third-party, exact current pricing unverified on ZuluTrade's own pages.)*
- Ranking is by **ZuluRank**, a proprietary algorithm (history, drawdown,
  consistency, followers) — an opaque score, not an audited gate. *(Source:
  https://copytraderscout.com/reviews/zulutrade-review/)*

**Pattern across all six:** the lead's pay is almost never aligned the way a follower
would design it. Only Darwinex and the HWM profit-share models (Bybit TradFi, Bitget,
Binance formula) pay strictly on *new* follower profit. eToro pays on assets gathered
(regardless of follower outcome), ZuluTrade Classic pays on volume, and crypto
leaderboards rank on short-window ROI (7-day boards exist on Bybit).

---

## 2. The catch — what the disclosures and data actually show

**Follower outcomes are far worse than lead outcomes.** A 90-day multi-exchange study
of 100,236 copy outcomes across Binance, Bybit and MEXC (1,486 lead traders) found
**97.04% of lead traders were profitable on their own accounts, but only 48.48% of
follower outcomes were profitable, and only 43.61% of leads delivered positive
returns to their copiers.** *(Source: study as reported by Fittyx,
https://fittyx.com/blog/detail/copy-trading-explained-a-practical-guide-to-following-lead-traders-costs-and-risks-2026,
and KuCoin's reporting of the same study — secondary reporting of a third-party study;
the underlying study was not independently reviewed here.)*

**Independent Bybit data tells the same story.** A dataset of 8,455 Bybit master
traders (Nov 2026) found followers in profit for only **18.8% of masters** (median
follower result **−$96**), and among masters with positive all-time ROI, **52.4%
still had followers in the red**. Even the strictest filtered group (no liquidation
days, max drawdown under 30%, 180+ days history) put only **33% of followers in
profit**. Median max drawdown for masters with 180+ days of history was **69.8%**.
*(Source: Plonex dataset analysis, https://top.plonex.trade/guides/how-to-choose/
— third-party dataset, not Bybit-published.)*

**Structural problems, itemized:**

1. **The lead's number is not the follower's number.** Copies execute after the
   lead's fill, at a worse price (slippage); Binance's own rules make limit-order
   copies wait until the lead's order is *fully filled*, and slippage-capped copy
   orders are cancelled if price ran too far — systematically skipping the
   fastest-moving (often best) trades. *(Sources: Binance copy trading rules via
   https://bnaiai.com/en/copy-trading-guide.html; slippage mechanics per Fittyx
   guide above.)*
2. **Survivorship on leaderboards.** Boards show current winners; blown-up
   portfolios disappear. Ranking windows are short (Bybit runs 7-day ROI boards),
   so a lucky streak on leverage tops the board — with hundreds of no-skill
   traders, the top of any board is expected to look brilliant by chance alone.
   *(Sources: Bybit leaderboard categories, https://www.bybit.com/en/learn/copy-trading/how-to-choose-master-trader;
   survivorship/leaderboard-luck analysis, https://signalcheckerhq.org/copy-trading-calculator/)*
3. **Popularity, not performance, drives copying.** In an eToro study of 164,634
   traders (Joseph, Riedl, Pentland, Moro 2025, as reported), existing copier count
   predicted new copiers ~46× more strongly than past performance, and copied
   trades averaged **−0.61%** each vs +0.01% for self-directed trades.
   *(Source: reported at https://signalcheckerhq.org/copy-trading-calculator/
   — secondary reporting of the academic study.)*
4. **Incentive drift.** Where pay scales with assets or volume (eToro AUC,
   ZuluTrade Classic spreads, leaderboard-driven follower growth everywhere),
   the lead earns by *gathering and keeping followers*, not by follower profit.
   Academic work cited in the sources found leads can earn the majority of their
   total profit from copier-related payments once they reach a leaderboard's
   first page — the incentive flips from trading well to staying visible.
   *(Source: Fittyx guide above, citing academic research.)*
5. **Risk transfer.** Followers inherit the lead's leverage (Bybit Classic is
   perpetual futures only; Bitget copy can follow the trader's leverage). A
   smaller follower account on shared margin can be liquidated on a move the
   lead survives. Platforms disclose this as a risk; the desk's no-leverage rule
   would be violated by construction on Bybit/Bitget futures copy. *(Sources:
   Bybit learn page above; Bitget copier guide per https://bitcopy.io/exchanges/bitget/;
   liquidation-gap mechanics per Fittyx guide above.)*
6. **Platforms' own guardrails are thin.** eToro is the most explicit: risk score
   cap (≤7 to be paid; new copiers blocked at 8), weekly drawdown limit (−25%),
   position-size cap (50%) — but those are *eligibility* rules for the payment
   program, not a profitability test, and Cadet entry needs only $2,000 equity
   and 2 months of history. Bybit Classic has no performance requirement to
   become a master at all. **No platform backtests a lead's strategy or requires
   it to beat buy-and-hold per unit of drawdown — the desk's gate has no
   equivalent anywhere in this market.** *(Sources: eToro Popular Investor page;
   Bybit help summary — see §1.)*

---

## 3. Paper-only fit for Gregory Row

### Can the desk copy an external lead into a paper account today?

**Partially — on the platforms' own demo systems, not into Alpaca.**

- **eToro Virtual Portfolio (demo copy): YES.** Every eToro account includes a free
  **$100,000 virtual portfolio**, and CopyTrader works inside it: you can copy a
  real Popular Investor with virtual funds, in real time, same minimums ($200 per
  trader). This is the only major demo that replicates the full copy feature.
  Caveats from eToro itself: CopyTrader is not available in all US states, and US
  Popular Investors are not paid (program availability varies by region).
  *(Source: eToro, https://www.etoro.com/en-us/copytrader/ — "Take it for a test
  drive… Every eToro account includes a free $100,000 virtual portfolio.")*
- **Binance Mock Copy Trading: YES (futures).** Binance offers **Mock Copy** on
  futures lead portfolios — follow up to **10 portfolios simultaneously** with
  virtual funds, no real money. Stopping a mock copy deletes its data, so results
  must be logged externally as they go. Note: Binance has since folded general
  mock trading into "Binance Demo Trading"; the mock-copy feature is documented on
  Binance's own Square/blog posts. *(Sources: Binance,
  https://www.binance.com/en/square/post/3134450815842 and
  https://www.binance.com/en/blog/markets/5572340705500650969)*
- **Bybit demo: NO for copy trading.** Bybit's Demo Trading is a simulated UTA for
  spot and derivatives self-trading (50,000 USDT + 50,000 USDC + 1 BTC + 1 ETH
  virtual). Third-party comparison of Bybit's own help pages confirms **Bybit's
  demo does not extend to copy trading** — you cannot demo-follow a Master Trader.
  *(Sources: Bybit Help Center, https://www.bybit.com/en/help-center/article/Demo-Trading;
  demo/copy gap per https://invezz.com/news/2026/07/03/blofin-vs-bybit-copy-trading-head-to-head-comparison/)*
- **Bitget / Darwinex / ZuluTrade demo copy:** Bitget demo copy mode and a
  Darwinex investor demo were **not verified** in this research — do not assume
  they exist. ZuluTrade leaders can trade demo accounts and be followed, but
  following executes in a *real* broker account, so it is not a paper route.
  *(Source: ZuluTrade User Guide, above.)*
- **Into the desk's Alpaca paper account: NO native route.** Alpaca paper executes
  orders the account holder (or their code) submits via API; no copy-trading
  product that mirrors an external platform's lead traders into Alpaca was found
  in this research. Building one would mean ingesting a third party's live trade
  feed and auto-ordering from it — that is live signal-following with the desk's
  own execution, i.e., a strategy, and it would have to pass the gate like any
  other (see §4). *(No Alpaca copy product found in sources checked — stated as
  absence of evidence, not proof of nonexistence.)*

**Region reality check:** Destin is US-based. Bybit and Bitget do not serve US
residents (Bybit's restricted list includes the United States), and Binance's
copy trading is region-restricted — so even the demo routes above may be
geo-blocked in practice. eToro's virtual portfolio is the most plausible US
route, subject to state availability. *(Sources: Bybit restricted regions per
https://satovela.com/en/blog/bybit-copy-trading-tutorial/; Binance region
restrictions per its blog above; eToro state limits per its CopyTrader page.)*

### The internal version — what the copy model adds to a desk that already has a "lead"

Gregory Row already runs the honest core of this model: a strategy earns the
right to trade by passing a pre-registered gate, then trades the paper book
autonomously. The copy-trading world adds three ideas worth taking — none of
them is "follow a stranger":

1. **A public-results benchmark ("shadow lead").** Track one or two *public*
   live track records (e.g., an eToro Popular Investor profile, a Darwinex
   DARWIN quote) as a paper-only comparison series next to the desk's own
   results: same start date, same notional, log their published returns and
   drawdowns monthly. This tests the desk's gate verdicts against the market's
   verdicts — if the gate keeps rejecting strategies that then compound live
   for 12 months, the gate may be too strict; if leaderboard leads keep
   blowing up, the gate is doing its job. Cost: zero orders, zero accounts
   beyond reading public pages.
2. **High-water-mark accounting as a reporting standard.** The one genuinely
   follower-friendly invention of this market: only count "performance" on new
   equity highs. The desk can adopt HWM in its own paper log reporting (profit
   share is meaningless on paper, but HWM-based performance reporting stops a
   strategy from looking good by re-winning money it already lost once).
3. **ZuluGuard-style kill rules, pre-registered.** A follower-side automatic
   cutoff (unfollow + flatten if the copied stream draws down past X%) is
   exactly a risk overlay. If the desk ever paper-tests an external stream,
   the cutoff belongs in the pre-registered card, not improvised mid-run.

What the copy model does **not** add: signal quality. Every dataset above says
the median copied stream loses money for followers after slippage and fees.
The desk's edge, such as it is, is the gate — the one component no copy
platform has.

---

## 4. Verdict

### Testable on paper NOW (exact tests)

1. **eToro demo copy audit (if accessible from the US/state).** Open the free
   virtual portfolio, pre-register the pick *before* copying: one Popular
   Investor with ≥12 months history, risk score ≤6, worst weekly drawdown
   inside −25%. Copy with a fixed virtual allocation for 30+ days, log weekly.
   **What it proves:** the follower-vs-lead gap on a real stream — compare the
   virtual copy's return/drawdown against the lead's own profile stats over
   the identical window. This measures slippage + proportional-sizing drag,
   the exact effect the studies in §2 quantify. It places no orders anywhere
   near Alpaca and risks nothing.
2. **Binance mock-copy parallel run (if accessible).** Mock-copy up to 10
   futures portfolios for 30 days, screenshotting/logging weekly (mock data is
   deleted when stopped). **What it proves:** leaderboard decay — how many of
   today's top-ROI portfolios are still positive after 30 days of being
   followed. Direct, cheap evidence on survivorship before trusting any board.
   (Futures/leverage are being *observed*, not traded by the desk — the desk
   itself still never uses leverage.)
3. **Shadow-lead benchmark (no account needed anywhere).** Pick 1–2 public
   track records (eToro profile / DARWIN quote), log their published monthly
   return and drawdown in the desk's log alongside faber_weekly's paper
   results, starting now. **What it proves:** over the 30+ paper days, whether
   the desk's gate-passed tortoise is actually competitive with the market's
   most-copied humans — the comparison the whole copy industry is priced on.
4. **HWM reporting adoption.** Re-report the existing paper log on a
   high-water-mark basis. **What it proves:** whether any desk strategy's
   headline return survives honest accounting (no double-counted recoveries).

### NOT possible paper-only
- Copying a Bybit/Bitget master with virtual funds (no demo copy mode —
  Bybit verified; Bitget **unverified**).
- Mirroring any external lead into the Alpaca paper account natively.
- Receiving (or paying) any real profit share — all demo modes are free and
  pay nothing; the desk cannot test the *economics of being a lead* (AUC pay,
  profit share) without a real account, real copiers, and real money.
- Testing follower slippage at real scale: demo fills are simulated (Bybit
  states demo orders never enter the real order book), so demo copy results
  *understate* the follower gap documented in §2.

### What would break the desk's hard limits
- **Mirroring a stranger's live trades — on any account, paper included — is
  gate-incompatible as a trading activity.** The desk's rule is that nothing
  trades without passing a pre-registered backtest gate. A live lead stream
  has no backtestable strategy (the rules are in the lead's head), no
  pre-registration, and no way to verify the published history is the full
  history. The only compliant way an external stream ever trades the book:
  treat the stream itself as a pre-registered card — fixed lead, fixed
  sizing, fixed kill rule, fixed test window — and, where the lead's trade
  history is exportable, backtest that history against the gate first. If it
  can't be backtested, it can't trade. Observation (tests 1–3 above) is
  research; execution is trading, and trading needs the gate.
- **Bybit/Bitget futures copy violates the no-leverage rule by construction**
  (perpetuals, copied leverage), even before the gate question.
- **Any real-account copy arrangement before Feb 16, 2027** breaks the real-
  money lock outright, and the 30-paper-day + review conditions after it.
- **Becoming a lead to earn profit share/AUC pay** requires a real funded
  account and real copiers — same lock, plus it would pay Destin on other
  people's outcomes, the exact incentive structure §2 shows corrupting leads.

**Bottom line:** copy trading is a distribution business wearing a strategy
costume. Its useful exports for Gregory Row are accounting (high-water mark),
risk design (pre-registered kill rules), and a free reality check (shadow-lead
benchmarks and demo-copy audits). Its core offer — skip the work, follow the
winner — is precisely what the gate exists to refuse.
