# Product Requirements Document — drforex-trading-bot

| | |
|---|---|
| Status | Draft v0.1 — 2026-12-03 |
| Owner | Adewoyin |
| Strategy authority | Giovanni ("Dr Forex") |
| Source | [discovery-notes.md](discovery-notes.md), [strategy-source-notes.md](strategy-source-notes.md) |

The PRD owns **what** and **why**. **How** lives in the [TRD](TRD.md); **structure** in [ARCHITECTURE.md](../ARCHITECTURE.md).

## 1. Overview

**Problem.** Giovanni's manual forex method (structural trend → Fibonacci Golden zone → slow retracement → shift in momentum) works, but requires a trained eye and being at the screen during narrow London/New York windows. Trusted people who want to trade it can't reliably be present, and the method's rules are applied inconsistently by hand.

**Vision.** A MetaTrader 5 Expert Advisor that applies a simplified, rule-exact version of the method unattended on a VPS, proves (or disproves) its edge with honest out-of-sample backtests, and runs safely on personal and FTMO accounts for a small trusted group — before ever being offered to paying customers.

## 2. Target Users & Personas

| Persona | Context | Pain points |
|---|---|---|
| **Owner-operator** (Adewoyin) | Developer and trader; runs the bot, builds releases, reviews journals | Can't watch sessions; needs evidence the bot matches Giovanni before risking money |
| **Strategy authority** (Giovanni) | Professional discretionary trader; trades prop accounts | Needs to verify the bot "sees" what he sees; protective of his method's integrity |
| **Trusted user** (~5 people) | Non-developers with personal/FTMO MT5 accounts; follow Giovanni's teaching | Limited screen time; need set-and-forget operation with clear notifications |
| **Labeller** (Simona) | Giovanni's student | Needs a simple way to mark swings/setups for calibration |
| *Future: paying customer* | Out of scope until Phase 3 | — |

## 3. Goals & Success Metrics

| ID | Goal | Metric / threshold |
|---|---|---|
| G1 | Bot reproduces Giovanni's reading | ≥ 90 % agreement on swings, trend legs and slow/fast retracement labels on a Giovanni-labelled sample |
| G2 | Statistically meaningful evidence | ≥ 100 trades over 2020–2026 real-tick backtest |
| G3 | Edge survives out-of-sample | Tuned on 2020–2023; on unchanged 2024–2026 run: profit factor ≥ 1.3, expectancy ≥ +0.2 R after costs, max drawdown ≤ 10 %, ≥ +1.5 % per month average at 1 % risk |
| G4 | Live behaviour matches backtest | 4-week demo forward test with zero execution bugs and rejection/entry behaviour consistent with backtest |
| G5 | Safe unattended operation | 0 missed weekend closes, 0 loss-guard failures across all 5 accounts |
| G6 | Evidence on Elliott Wave filter | Shadow verdicts on every setup → go/no-go decision for enforcement in v1.1 |

Win rate is monitored, not gated (≈ 35–40 % is sufficient at ~1:2 R:R).

## 4. Scope

### MVP (v1) in scope
- H4 swing/trend detection, Fibonacci anchoring, Golden zone, retracement grading, M15 momentum-shift entry (modes A/B).
- Risk sizing, SL/TP (+ partial modes), session/day rules, weekend close, exposure limits, loss guards, news filter.
- Elliott Wave **shadow** module (log-only).
- On-chart visuals, push notifications, journal CSV, logs.
- Account-whitelisted, expiring builds; per-symbol presets.
- Backtest/calibration tooling and gate evaluation.
- EURUSD first; other 4 symbols sequentially.

### v1.1
- Email journal export + weekly per-account reports via Resend.
- Elliott Wave enforcement (if data supports it).
- Rollout to EURGBP, GBPAUD, EURCAD, AUDUSD.

### Non-Goals (v1)
- Extra confirmations: FVG, moving averages, RSI, key/psychological levels, last candle, liquidity manipulation, Morning/Evening Star entry level.
- MT4 support.
- Python/off-terminal trading logic.
- Any web app, dashboard, customer portal, licence server, or payments.
- Signals, copy-trading, or trading on anyone else's account.
- Gold, indices, crypto.
- Scalping / sub-M15 entries.
- Public marketing or performance claims.

## 5. User Stories

- **US-01** As the owner, I want the EA to detect H4 trend structure exactly as Giovanni marks it so that automated trades reflect his method.
- **US-02** As Giovanni, I want to see the bot's swings, Fib and zone drawn on the chart so that I can approve or correct its reading.
- **US-03** As the owner, I want slow vs fast retracements graded by measurable rules so that impulsive pullbacks are skipped.
- **US-04** As a trusted user, I want the EA to enter only on the M15 conservative confirmation inside session hours so that I don't need to watch the screen.
- **US-05** As a trusted user, I want every trade's risk fixed at a % of my balance with SL below Fib 1 so that one loss can't hurt my account.
- **US-06** As an FTMO trader, I want daily/overall loss guards, weekend close and news avoidance so that I never breach prop rules.
- **US-07** As a trusted user, I want push notifications for setups, entries, exits and errors so that I know what the bot is doing.
- **US-08** As the owner, I want a journal of every setup — including rejected ones and why — so that I can tune and audit the strategy.
- **US-09** As the owner, I want Elliott Wave verdicts logged without blocking trades so that we can measure whether the filter helps.
- **US-10** As the owner, I want builds to work only on whitelisted accounts until an expiry date so that the EA can't leak before launch.
- **US-11** As the owner, I want repeatable backtests with an out-of-sample split and automatic gate evaluation so that go-live decisions are objective.
- **US-12** As Simona/Giovanni, I want to label historical swings and setups in a simple format so that the bot's fidelity can be scored.
- **US-13** As a trusted user, I want a weekly report of my own account so that I can review performance without exporting files. *(v1.1)*
- **US-14** As the owner, I want the EA to recover cleanly after a VPS restart so that open trades and guards are never lost.

## 6. Functional Requirements

Priority: **M**ust / **S**hould / **C**ould / **W**on't (v1).

| ID | Requirement | Pri | Acceptance criteria |
|---|---|---|---|
| FR-001 | Detect swing highs/lows on a timeframe using a fractal of N bars each side **plus** a minimum swing size of k×ATR(14), using full candle range (wicks) | M | Confirmed swings never change after confirmation (no repaint); N and k are inputs per TF; unit tests cover equal highs, inside bars, gaps |
| FR-002 | Identify H4 trend: sequence L1→H1→L2→H2 with L2 > L1 and H2 > H1, where H2 breaks H1 by **body close** (mirror for downtrend) | M | Unit-tested on fixtures; fidelity ≥ 90 % vs Giovanni's labels (G1) |
| FR-003 | Anchor Fibonacci wick-to-wick from L2 to H2; re-anchor H2 while the impulse extends before a zone touch | M | Re-anchoring tested; Fib levels exposed to chart and journal |
| FR-004 | Define Golden zone 0.71–0.886 (levels 0.71, 0.786, 0.886 drawn); register a touch only when an M15 candle **body** overlaps the zone | M | Wick-only touches don't qualify (A1) |
| FR-005 | Grade the retracement as slow/corrective vs fast/impulsive using: time ratio ≥ R (default 1.0), no candle body > B×ATR (default 1.5), ≥ C M15 counter-swings (default 1) | M | Each criterion individually logged; fidelity ≥ 90 % vs Giovanni's ~30 labelled examples |
| FR-006 | Invalidate a setup if price trades beyond Fib 1 (L2) before entry, or the retracement is graded impulsive; allow one active setup per symbol | M | Invalidations journaled with reason code |
| FR-007 | Detect M15 conservative shift in momentum after a zone touch: body-close break of the retracement's last swing high, then a higher low and a body-close higher high (2 highs + 2 lows) — mirror for shorts | M | Sequence per assumption A2; unit-tested; visualised on chart |
| FR-008 | Entry mode A: market order at close of the confirming M15 candle. Entry mode B (selectable): limit at most recent M15 higher low (or 50 % of last leg), expiring at session end | M (A) / S (B) | Mode selectable by input; both modes backtestable |
| FR-009 | Skip entry if price is beyond the 0.5 Fib level at trigger time | M | Rejection reason `beyond_entry_cap` |
| FR-010 | Place SL beyond Fib 1 + spread + buffer; TP1 at Fib 0. TP modes: full at TP1 (default) / 50 % partial at TP1 + SL to breakeven + runner to TP2 (−0.27) or TP3 (−0.618) | M | All modes tested in Strategy Tester |
| FR-011 | Size position from risk % (default 1.0) and SL distance, respecting volume min/max/step and tick value; skip if R:R to TP1 < minimum (default 1.5) | M | Lot within 1 volume step of exact risk; rejection `rr_below_min` |
| FR-012 | Allow entries only in session windows (default 09:00–11:00 and 14:00–16:00 Europe/Rome, DST-aware) on Tue–Fri; no new entries Friday after 11:00 Rome | M | Server-time conversion tested across DST transitions |
| FR-013 | Close all EA positions and delete pending orders at Friday cut-off (default 21:00 server time) | M | Verified in tester on every Friday |
| FR-014 | Enforce exposure limits: max 1 position per symbol, max 3 total across EA instances on the account | M | Cross-chart coordination via shared account state |
| FR-015 | Loss guards: halt new entries for the day at −3 % daily equity; halt all trading at −8 % from recorded starting balance; guard state persists across restarts | M | Guard triggers tested; notification sent |
| FR-016 | News filter: block new entries ±30 min around high-impact events for the pair's currencies (live: MQL5 Calendar; tester: historical news file) | M | Fails **closed** (no entries) if calendar unavailable live |
| FR-017 | Elliott Wave shadow module: label H4 waves from swing data, evaluate the 5 hard rules, record verdict + wave context per setup; enforcement switch (default off) | S | Verdict present on every journal row; enforcement off has zero effect on trades |
| FR-018 | Draw on chart: swings, L1/H1/L2/H2 labels, Fib + Golden zone, M15 structure points, setup state, EW verdict | M | Objects namespaced and cleaned up on removal |
| FR-019 | Send MT5 push notifications for: setup detected, zone entered, trade opened, TP/SL hit, guard triggered, error, licence expiring; per-event toggles | M | Each event fires once per occurrence |
| FR-020 | Write a versioned journal CSV row per setup lifecycle (detected → traded/rejected/invalidated → closed) with reason codes; identical format in tester and live | M | Schema per [BACKEND_SCHEMA](BACKEND_SCHEMA.md); schema version column |
| FR-021 | Structured logging with levels; never log credentials | M | Log format per TRD §7 |
| FR-022 | Licence: refuse to trade unless account number is in the compiled whitelist and date < expiry; warn 14 days before expiry | M | Non-whitelisted account → EA shows error, places no orders |
| FR-023 | Broker-agnostic: symbol suffix input, broker server timezone model input verified against `TimeGMT()` live; respect symbol trade/stops levels | M | Runs on Ultima Markets and FTMO demo |
| FR-024 | Recover after restart: re-attach to own positions by magic number, restore guard state, rebuild setup state from history | M | Kill/restart tests during each lifecycle state |
| FR-025 | Ship per-symbol `.set` presets versioned in repo | M | Preset per released symbol |
| FR-026 | Backtest tooling: tester configurations for tuning (2020–23) and OOS (2024–26) windows; evaluator computes all G2/G3 metrics from tester output + journal | M | One command produces a gate pass/fail report |
| FR-027 | Calibration tooling: export bot-detected swings/legs/labels; import Giovanni/Simona labels; compute agreement score | M | Fidelity report per symbol |
| FR-028 | Optional max-spread filter (input) rejecting entries when spread exceeds threshold | S | Rejection `spread_too_wide` (A6) |
| FR-029 | *(v1.1)* EA emails closed-setup journal rows and a daily summary via MT5 SMTP in a machine-readable block tagged with account number | S | Parser round-trips 100 % of rows |
| FR-030 | *(v1.1)* Scheduled weekly job parses the reports mailbox, computes stats in code, generates narrative, sends each person only their account's report via Resend; owner/Giovanni get combined | S | No report contains another person's data; all numbers traceable to rows |

## 7. Non-Functional Requirements

| ID | Category | Requirement |
|---|---|---|
| NFR-001 | Determinism | Decisions are evaluated on closed bars only; identical inputs produce identical decisions in tester and live (no repainting, no look-ahead) |
| NFR-002 | Performance | Per-tick work is O(1) except on new-bar events; new-bar processing < 50 ms per symbol; a 6-year real-tick EURUSD backtest completes in < 60 min on the dev VM *(estimate)* |
| NFR-003 | Availability | Runs 24/5 on MetaQuotes VPS; recovers full state within one M15 bar after restart |
| NFR-004 | Safety | Fail closed: any error in risk calculation, state, licence, calendar or guard evaluation blocks **new** entries but never abandons protective SL/TP on open positions; EA only touches orders with its own magic number |
| NFR-005 | Security | Source never distributed; whitelist and email/API secrets never committed; no credentials in logs; no DLL imports |
| NFR-006 | Privacy | Account numbers, balances and trade history are personal data under UK GDPR / EU GDPR: minimised, per-person report isolation, documented retention ([BACKEND_SCHEMA §7](BACKEND_SCHEMA.md)) |
| NFR-007 | Compliance | v1 free; signed user acknowledgement; disclaimers; no performance claims; FTMO rules respected; legal review gate before Phase 3 |
| NFR-008 | Maintainability | Strategy logic lives in terminal-independent classes; ≥ 90 % of decision branches covered by unit tests |
| NFR-009 | Configurability | Every threshold is an input with a documented default; presets versioned; inputs validated on init (invalid → EA refuses to start) |
| NFR-010 | Observability | Every setup has a complete, reason-coded journal trail; every guard/error triggers a notification |
| NFR-011 | Accessibility | On-chart colours colour-blind safe and readable on light/dark chart themes; v1.1 reports meet WCAG 2.2 AA (contrast, semantic HTML, plain-text alternative) |
| NFR-012 | Portability | No hard-coded broker, symbol suffix, server timezone or account currency |

## 8. Assumptions & Constraints

- **Constraints:** MT5/MQL5 only; Strategy Tester is the source of truth for validation; MetaQuotes VPS (no DLLs, no file retrieval); sole developer at ~15 h/week; Giovanni's availability gates calibration.
- **Assumptions:** see A1–A14 in [discovery-notes.md](discovery-notes.md#assumptions).

## 9. Open Questions

See OQ1–OQ9 in [discovery-notes.md](discovery-notes.md#open-questions). Most product-relevant:
- OQ1 — Elliott Wave degree/labelling (blocks v1.1 enforcement, not v1).
- OQ2/OQ3 — Ultima Markets and FTMO specifics (timezone, rules).
- OQ7 — whether EURUSD alone yields ≥ 100 trades.
- OQ9 — Giovanni's sign-off on the exact touch and momentum-shift definitions.
