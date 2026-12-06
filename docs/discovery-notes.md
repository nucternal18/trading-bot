# Discovery Notes — drforex-trading-bot

> Consolidated output of the discovery interview held 2026-12-01 → 2026-12-03 between Adewoyin (owner/developer) and Claude.
> Every other planning document derives from this file. Strategy rules are cited in detail in [strategy-source-notes.md](strategy-source-notes.md).

## Confirmed

### Problem, users, job-to-be-done
- **Product:** an automated MetaTrader 5 Expert Advisor (EA) that trades a *simplified* version of the manual forex method taught by **Giovanni ("Dr Forex")**.
- **Core JTBD:** "Find and execute Giovanni's trend → Fibonacci Golden zone → slow retracement → shift-in-momentum setups automatically, so we don't need to be at the screen during London/New York sessions."
- **Users (v1):** Adewoyin (owner) plus ~5 trusted people, each running the EA on **their own** account. v1 is **free**.
- **Later:** paying customers once the bot is proven (Phase 3).
- **Roles:**
  | Person | Role |
  |---|---|
  | Adewoyin | Owner, sole developer (with Claude Code) |
  | Giovanni ("Dr Forex") | Strategy authority; signs off calibration and backtest gates |
  | Simona | Giovanni's student; assists with labelling setups |
  | ~5 trusted people | Run the EA on their own accounts |
- A previous bot (built with Maurizio, MQL4) worked with only the core concepts; its code no longer exists. This is a fresh build.

### Strategy (v1 scope, simplified funnel)
1. **H4 structural trend:** 2 highs + 2 lows in the trend direction (L1 → H1 → L2 → H2, H2 breaks H1 by body close). Swings use the whole candle (wicks included).
2. **Swing detection:** fractal (N bars each side, input) + ATR-based minimum swing size; calibrated against Giovanni's markings (≥ 90 % agreement).
3. **Fibonacci** drawn wick-to-wick on the second push (L2 → H2); re-anchored while the impulse keeps extending.
4. **Golden zone** = 0.71 / 0.786 / 0.886 treated as one zone; must be touched with a candle body.
5. **Retracement must be deep and slow:** measured by (a) time ratio retracement/impulse ≥ 1.0, (b) no retracement candle body > 1.5×ATR, (c) ≥ 1 M15 counter-swing. Calibrated on ~30 Giovanni-labelled examples, ≥ 90 % agreement.
6. **Entry trigger (M15):** conservative shift in momentum — body-close break of the retracement's last swing high, then 2 highs + 2 lows in trend direction.
   - **Mode A (default):** market order at close of the confirming M15 candle.
   - **Mode B (selectable):** pending limit order after confirmation.
   - No entry if price is beyond the 0.5 Fib level.
7. **Invalidation:** price beyond Fib 1 (L2) or impulsive retracement → setup cancelled. One active setup per symbol.
8. **Exits:** SL below Fib 1 (+ spread + buffer). TP1 = 0 level (full exit default). Selectable modes: 50 % partial at TP1 + SL to breakeven, runner to TP2 (−0.27) or TP3 (−0.618).
9. **Elliott Wave:** **shadow mode** in v1 — H4 wave-labelling module checks the 5 hard rules and logs a verdict per setup; does not block trades. Enforcement decided in v1.1 from data.
10. **Excluded from v1:** FVG, moving average, RSI convergence/divergence, key/psychological levels, last candle, liquidity manipulation, "entry level" candle pattern (Morning/Evening Star), body/colour-change swing reading, wick-ignoring.

### Markets & schedule
- **Symbols:** EURUSD first (calibrate + prove), then EURGBP, GBPAUD, EURCAD, AUDUSD one at a time with individual sign-off.
- **Timeframes:** H4 trend/swings/Fib; M15 entry. Both inputs.
- **Sessions:** London and New York — entries 09:00–11:00 and 14:00–16:00 Italian time.
- **Days:** Tuesday → Friday; Monday off; no new entries Friday after 11:00 Italian time; no weekend holding (close Friday 21:00 server time).
- **News filter:** no new entries ±30 min around high-impact news for the pair's currencies.

### Risk management (all inputs)
| Rule | Default |
|---|---|
| Risk per trade | 1.0 % of balance, lot sized from SL distance |
| Minimum R:R to TP1 | 1.5 |
| Open positions | max 1 per symbol, max 3 total |
| Daily loss guard | halt at −3 % equity for the day |
| Overall loss guard | halt at −8 % from starting balance |

### Platform, stack, distribution
- **MetaTrader 5 / MQL5 only.** Pure MQL5 EA (no Python brain in the trading path).
- **Hosting:** MetaQuotes built-in VPS (per user).
- **Access control:** compiled `.ex5` locked to an MT5 account-number whitelist + expiry date; source never distributed. Per-symbol `.set` presets managed by Adewoyin/Giovanni.
- **Accounts:** both personal and prop-firm. **Prop firm: FTMO.**
- **Reference broker:** **Ultima Markets** (Giovanni's broker).

### Observability & reporting
- v1: on-chart visuals, MT5 push notifications (per-event toggles), journal CSV (every setup incl. rejections with reason), structured logs. Journals shared manually.
- **v1.1:** EA emails journal rows (MT5 SMTP) to a dedicated reports mailbox → scheduled Claude cloud task parses, **computes stats in code**, writes narrative → sends **weekly** per-account reports via **Resend**; each person sees only their own account; owner + Giovanni get a combined report.
- Phase 3: replace email transport with an authenticated ingestion API (shared with licence server).

### Dev environment & delivery
- Code on macOS (Claude Code); compile/backtest on a **self-hosted Windows VM** (Proxmox, x86_64), driven from the Mac over SSH ([ADR-0016](adr/0016-proxmox-vm-git-sync-ssh-only.md)).
- Strategy logic in pure, terminal-independent MQL5 classes with a unit-test runner; Strategy Tester for integration/acceptance.
- GitHub Actions Windows runner compiles (spike first). Branches: `main` ← `staging` ← feature branches.
- Release: tagged builds per whitelist (whitelist = CI secret).

### Success gates
| Gate | Threshold |
|---|---|
| Fidelity vs Giovanni | ≥ 90 % agreement on swings, trend, retracement labels |
| Sample size | ≥ 100 trades (2020–2026, real ticks) |
| Method | Tune 2020–2023; validate unchanged on 2024–2026 (out-of-sample) |
| Profit factor | ≥ 1.3 (OOS) |
| Expectancy | ≥ +0.2 R after costs (OOS) |
| Max drawdown | ≤ 10 % at 1 % risk |
| Return | ≥ +1.5 % per month average (OOS, 1 % risk) |
| Win rate | monitored, not gated |
| Demo forward test | 4 weeks, no execution bugs, behaviour consistent with backtest |
- **Rollout:** backtest → 4-week demo → small live (0.25 % risk) → full risk → FTMO.

### Compliance
- Jurisdictions: **UK and Italy**. v1 free; signed acknowledgement per user; disclaimers in reports; never trade on anyone else's account; no public performance claims.
- **Hard gate:** FCA (UK) + CONSOB (Italy) financial-promotion / fintech legal review before Phase 3.

### Timeline
- Capacity ~15 h/week, sole developer. No hard deadline.
- Estimate given in interview: ~4–5 months to small live accounts. After task sizing this is the *optimistic* case; nominal is ~8 months (see [ROADMAP](../ROADMAP.md)). Giovanni's review availability is the main schedule risk.

## Assumptions
*(Inferred by Claude; not explicitly stated by the user. Each needs confirmation during implementation.)*
- A1. "Golden zone touched with a candle body" = at least one M15 candle whose body (open–close range) overlaps the 0.71–0.886 band.
- A2. Momentum-shift sequence (long): R = lowest M15 swing low in the zone; first evidence = M15 body close above the retracement's last swing high; then a higher low > R; entry on the M15 body close above the first breakout high (2 highs + 2 lows). Mirror for shorts. To be validated with Giovanni.
- A3. Entry signals outside the session windows are rejected (logged), not queued. Mode-B pending orders expire at session end.
- A4. Session times are interpreted in Europe/Rome time with EU DST, converted to broker server time.
- A5. Broker server timezone is GMT+2/GMT+3 with US DST (common MT5 convention) — must be verified for Ultima Markets and FTMO.
- A6. A maximum-spread filter (input) is prudent for GBPAUD/EURCAD; not discussed explicitly.
- A7. SL buffer default = current spread + 2 pips (input).
- A8. Mode-B limit price default = most recent M15 higher low; alternative = 50 % of last M15 leg (input).
- A9. 1.5 % return target is **monthly**.
- A10. ~~Adewoyin's Mac may be Apple Silicon → Windows 11 ARM VM with MT5 under x64 emulation.~~ *Superseded 2026-12-06:* the dev VM runs on the owner's Proxmox server (x86_64), so there's no emulation ([ADR-0016](adr/0016-proxmox-vm-git-sync-ssh-only.md)).
- A11. MQL5 economic-calendar functions are unavailable in the Strategy Tester; backtests need an exported historical news file.
- A12. Files written on the MetaQuotes VPS are not retrievable by the user; data must be pushed out by the EA.
- A13. Offline tooling (gate evaluation, calibration scoring, v1.1 reports) is written in Python managed with `uv`.
- A14. Starting balance for the overall loss guard is captured on first run per account and persisted.

## Open Questions
- OQ1. **Elliott Wave session with Giovanni:** the "extension" tool, the market-maker (W-M) cycle, and which wave degree the setup's retracement represents. A Golden-zone retracement of L2→H2 often breaks the wave-4 "no entry into wave-1 territory" rule if read at the same degree.
- OQ2. **Ultima Markets:** regulatory entity serving UK/Italy clients; real-tick history quality/depth back to 2020; server timezone; symbol suffixes; account type (hedging/netting); commission model.
- OQ3. **FTMO:** current rules for EAs (allowed behaviours, news-trading restrictions, weekend holding, minimum trading days); FTMO MT5 server timezone.
- OQ4. Can MetaEditor compile headless on a GitHub Actions Windows runner? (spike)
- ~~OQ5. Does the MT5 Strategy Tester run reliably and deterministically on the Proxmox Windows VM for 6-year real-tick runs, including when launched over SSH?~~ **Resolved 2026-12-06:** yes for a 1-year run. Three runs were identical event for event, launching over SSH works, and the 30-pass optimisation was clean. See [env.md](env.md). A 6-year run is still to be timed when T-050 exists.
- OQ6. Does MT5 `SendMail` work from the MetaQuotes VPS, and what are its body-size limits? (v1.1)
- OQ7. Does EURUSD alone yield ≥ 100 qualifying trades 2020–2026? If not: pool symbols or extend history.
- OQ8. Is "Simo" in the team meeting notes Simona (the student)?
- OQ9. Does Giovanni accept assumption A2 (exact momentum-shift sequence) and A1 (body-touch definition)?
- OQ10. IP/licensing agreement between Adewoyin and Giovanni for the strategy (required before Phase 3).
- OQ11. MT5 build 6380 doesn't save the `Report=` file in `/config` tester runs ([env.md, Known issues](env.md#known-issues)). Does a later build fix it? If not, T-051 works from EA-written output (journal CSV + `OnTester()` summary) and the tester agent log. Decide before T-050/T-051.
