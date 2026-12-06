# Technical Requirements Document — drforex-trading-bot

| | |
|---|---|
| Status | Draft v0.1 — 2026-12-03 |
| Derives from | [PRD](PRD.md) |
| Decisions | [DECISIONS.md](../DECISIONS.md) |

The TRD owns **how**. Requirement IDs (`FR-*`, `NFR-*`) refer to the [PRD](PRD.md).

## 1. Tech Stack

| Layer | Choice | Version | Rationale |
|---|---|---|---|
| Trading platform | MetaTrader 5 | Latest stable build at M0 (pin build number in `docs/env.md`) | [ADR-0001](adr/0001-mt5-mql5-only.md) |
| EA language | MQL5 | Compiler of pinned MT5 build | Native Strategy Tester parity — [ADR-0002](adr/0002-pure-mql5-ea.md) |
| Unit tests | Custom MQL5 test runner script (`Scripts/DrForex/RunTests.mq5`) | — | No mature MQL5 test framework; small assertion lib is sufficient |
| Offline tooling | Python + `uv`, pandas, pytest, pydantic | Python 3.12 | Gate evaluation, calibration scoring, v1.1 reporting — [ADR-0012](adr/0012-dev-environment-and-ci.md) |
| Hosting (EA) | MetaQuotes built-in VPS | — | [ADR-0009](adr/0009-metaquotes-vps-hosting.md) |
| Dev compile/backtest | Windows VM on the owner's Proxmox server (x86_64), driven over SSH | Windows (x64) | [ADR-0012](adr/0012-dev-environment-and-ci.md), [ADR-0016](adr/0016-proxmox-vm-git-sync-ssh-only.md) |
| CI | GitHub Actions `windows-latest` + `ubuntu-latest` | — | Compile EA, run Python tests |
| Email out (v1.1) | MT5 built-in SMTP (`SendMail`) | — | [ADR-0011](adr/0011-v1-1-email-reporting-pipeline.md) |
| Report delivery (v1.1) | Resend API | Current | [ADR-0011](adr/0011-v1-1-email-reporting-pipeline.md) |
| Report scheduling (v1.1) | Claude Code scheduled cloud task | — | [ADR-0011](adr/0011-v1-1-email-reporting-pipeline.md) |

## 2. System Components

| Component | Responsibility | FR refs |
|---|---|---|
| **Core / Swing** | Fractal + ATR swing detection on a bar series | FR-001 |
| **Core / Trend** | L1/H1/L2/H2 sequence, body-close break check | FR-002 |
| **Core / Fib** | Anchoring, re-anchoring, level prices, zone membership | FR-003, FR-004, FR-009 |
| **Core / Retracement** | Slow/fast grading (time ratio, big-candle cap, counter-swings) | FR-005 |
| **Core / MomentumShift** | M15 conservative 2H+2L confirmation | FR-007 |
| **Core / Elliott** | Wave labelling + 5-rule verdict (shadow) | FR-017 |
| **Core / Risk** | Lot sizing, R:R, SL/TP prices | FR-010, FR-011 |
| **Core / Session** | Europe/Rome ↔ server time, windows, day rules, Friday cut-off | FR-012, FR-013 |
| **App / SetupStateMachine** | Per-symbol lifecycle (see [APP_FLOW](APP_FLOW.md)) | FR-006, FR-008 |
| **App / Guards** | Exposure limits, loss guards, news block, spread filter, licence | FR-014, FR-015, FR-016, FR-022, FR-028 |
| **Adapters** | Market data, execution (`CTrade`), calendar, notifier, journal, chart, clock, state store | FR-016, FR-018–FR-021, FR-023, FR-024 |
| **Tools / backtest** | Tester `.ini` configs, report parser, gate evaluator | FR-026 |
| **Tools / calibration** | Label import, bot export comparison, fidelity score | FR-027 |
| **Tools / reports** *(v1.1)* | Mailbox parser, stats engine, narrative, Resend sender | FR-029, FR-030 |

Core classes take a `IBarSeries` interface and plain values — they never call terminal functions — so they run identically in the test runner, Strategy Tester and live (NFR-001, NFR-008).

## 3. API Design

**v1 has no network API.** Interfaces are:

| Interface | Direction | Format | FR refs |
|---|---|---|---|
| EA inputs / `.set` presets | Operator → EA | MT5 input parameters (see [BACKEND_SCHEMA §2.8](BACKEND_SCHEMA.md)) | FR-025 |
| Journal CSV | EA → file (`MQL5/Files/DrForex/journal_<account>_<symbol>.csv`) | UTF-8 CSV, header row, `schema_version` column | FR-020 |
| Push notification | EA → MetaQuotes push → MT5 mobile | Plain text ≤ 255 chars | FR-019 |
| Label files | Giovanni/Simona → tools | CSV (see [BACKEND_SCHEMA §2.9](BACKEND_SCHEMA.md)) | FR-027 |

**v1.1 — email "API"** (FR-029): `SendMail(subject, body)`.
- Subject: `DRFX|v1|<account>|<symbol>|<kind>` where kind ∈ `trade`, `daily`.
- Body: a fenced block `---DRFX-BEGIN---` … `---DRFX-END---` of journal CSV rows (same schema as file), plus a SHA-256 checksum line of the block for integrity.
- Parser rejects messages that fail schema validation (pydantic) or checksum, or whose sender/account pair is not in the registry.

**Phase 3 — ingestion API (sketch, not built in v1):**

| Method | Path | Auth | Request | Response | FR refs |
|---|---|---|---|---|---|
| POST | `/v1/journal-rows` | Per-account API key (HMAC-signed body) | `JournalRow[]` | 202 | FR-029 successor |
| POST | `/v1/licence/validate` | Per-account licence key | `{account, build_id}` | `{valid, expires_at}` | FR-022 successor |

## 4. Authentication & Authorization

There are no end-user logins in v1. "Auth" means **who can run what**.

- **Licence (FR-022):** each release build compiles a generated `Licence.mqh` containing a whitelist of MT5 account numbers (and optionally server names) and an expiry date. On `OnInit` and on each new day the EA checks `AccountInfoInteger(ACCOUNT_LOGIN)` and `TimeCurrent()`; failure → no trading, error comment on chart, notification. In Strategy Tester the licence check is bypassed (tester accounts are synthetic) — guarded by `MQLInfoInteger(MQL_TESTER)`.
- **Source of truth for whitelist:** GitHub Actions secret `LICENCE_ACCOUNTS` (JSON) → generated at build time; never committed ([ADR-0008](adr/0008-licensing-whitelist-expiry.md)).
- **Tamper resistance:** `.ex5` is compiled bytecode; this deters casual sharing, not determined reverse-engineering. Accepted for v1 (free, trusted group).
- **v1.1 secrets:** Resend API key, mailbox credentials, account→email registry — stored as scheduled-task / CI secrets only.

**Permission matrix (v1):**

| Asset | Owner | Giovanni | Trusted user | Simona |
|---|---|---|---|---|
| Source repo | read/write | read (on request) | — | — |
| Licence whitelist | write | — | — | — |
| Release `.ex5` | build/distribute | receive | receive own build | — |
| `.set` presets | write | approve | read/use | — |
| Own account journal | read | read (shared voluntarily) | read own | — |
| Label files | read | write | — | write |
| v1.1 per-account report | combined | combined | own only | — |

## 5. Validation

- **EA inputs (NFR-009):** `Config::Validate()` in `OnInit` checks ranges and cross-field rules (e.g. `RiskPct ∈ (0, 2]`, `FractalN ∈ [1, 10]`, `Session1Start < Session1End`, `MaxPositionsTotal ≥ MaxPositionsPerSymbol`, TP mode vs partial %). Invalid → `INIT_PARAMETERS_INCORRECT`, EA does not start.
- **Broker data at runtime:** validate `SYMBOL_VOLUME_MIN/MAX/STEP`, `SYMBOL_TRADE_TICK_VALUE > 0`, `SYMBOL_TRADE_STOPS_LEVEL`, trade mode allowed; failure → fail closed (NFR-004).
- **Order results:** every `CTrade` result code checked; retries only for requotes/price-changed (max 3, journaled).
- **Python side:** pydantic models for journal rows, label files and email payloads; the same JSON schema (`schemas/journal_row.v1.json`) is the contract between MQL5 writer and Python reader, enforced by a round-trip test.

## 6. Security Controls

Web-centric controls (CSRF, CORS, CSP/HSTS, rate limiting) are **not applicable in v1** — there is no HTTP surface. They become mandatory in Phase 3 (ingestion/licence API): HMAC-signed requests, explicit CORS allow-list (none needed for EA→API), rate limiting per account key, HSTS, Cloudflare Full-Strict.

v1 controls:
- **Secrets:** `.gitignore` covers `config/licence.json`, generated `Licence.mqh`, `.env*`; GitHub secret scanning + push protection enabled; CI fails if a whitelist pattern appears in tracked files.
- **No DLLs, no `WebRequest` in v1** (smaller attack surface; also VPS-compatible).
- **Order safety:** EA only modifies/closes orders with its magic number (`MAGIC = 2026xxxx` per symbol).
- **Least data:** journal stores account number (needed for routing) but no names/emails; notifications contain no balances unless `NotifyIncludeBalance=true`.
- **Dependency scanning (Python tools):** `uv lock` + Dependabot; `pip-audit` in CI.
- **Distribution:** builds sent over a private channel; each build is unique per whitelist (build ID in journal) so leaks are attributable.
- **v1.1:** reports mailbox is dedicated, 2FA-protected; Resend domain with SPF/DKIM/DMARC; parser treats email content as untrusted data (strict schema, account registry check, checksum).

## 7. Error Handling & Logging

- **Log line format** (`Print`): `DRFX|<level>|<symbol>|<setup_id or ->|<event>|k1=v1;k2=v2`. Levels: `DEBUG` (input `LogLevel`), `INFO`, `WARN`, `ERROR`.
- **Errors:** every terminal call returning an error logs `GetLastError()` with context and the decision it affected. No silent catches.
- **Fail-closed policy (NFR-004):** errors in guards/risk/licence/calendar → set `entries_blocked` with reason; existing positions keep their broker-side SL/TP.
- **PII redaction:** logs never include passwords, licence secrets or email addresses; account number appears only in the journal filename/rows.
- **Journal reason codes** (single enum, also used in reports): `trend_invalid`, `retracement_fast`, `beyond_fib1`, `no_zone_touch`, `beyond_entry_cap`, `rr_below_min`, `outside_session`, `day_blocked`, `news_block`, `spread_too_wide`, `exposure_limit`, `daily_guard`, `overall_guard`, `licence_invalid`, `broker_reject`, `ew_fail` (shadow only in v1).

## 8. Observability

| Signal | Mechanism | FR/NFR |
|---|---|---|
| Visual state | Chart objects + `Comment()` status panel (state, guards, licence days left) | FR-018 |
| Events | Push notifications (per-event toggles, de-duplicated per setup) | FR-019 |
| Audit trail | Journal CSV per account+symbol | FR-020, NFR-010 |
| Diagnostics | Structured `Print` logs (MT5 Experts tab / VPS journal) | FR-021 |
| Heartbeat | Daily 08:00 Rome "alive" notification (optional input) so silence = problem | NFR-003 |
| Aggregation *(v1.1)* | Weekly report includes per-account trade stats, rejection breakdown, EW shadow comparison | FR-030 |

## 9. Testing Strategy

| Level | Tool | Scope | Target |
|---|---|---|---|
| Unit (MQL5) | `RunTests.mq5` + assertion lib; fixtures from CSV bar data | All Core classes; edge cases (gaps, equal highs/lows, DST weeks, tiny SL, volume step rounding) | ≥ 90 % of decision branches (NFR-008) |
| Unit (Python) | pytest | Gate evaluator, calibration scorer, v1.1 parser/stats | ≥ 85 % line coverage |
| Contract | pytest round-trip | Journal CSV written by EA (fixture from tester) parses against schema | 100 % rows valid |
| Integration | Strategy Tester (real ticks) | Full EA on known periods; asserts via journal (e.g. every Friday flat, no entry outside session) | Scripted checks pass |
| Calibration | Tools/calibration | Bot vs Giovanni labels | ≥ 90 % agreement (G1) |
| Acceptance | Tuning + OOS backtests | Gates G2/G3 | Gate report "PASS" |
| Forward | 4-week demo (Ultima Markets + FTMO demo) | Live behaviour, restarts, news, DST | G4 |
| Recovery | Manual kill/restart in each state on demo | FR-024 | No orphaned/duplicated orders |

## 10. Environments & Deployment

| Env | Where | Purpose |
|---|---|---|
| Local | Mac (editing, only place code is written) + Proxmox Windows VM (pull-only clone, MetaEditor, tester; SSH from the Mac) | Development, unit tests, backtests |
| CI | GitHub Actions | Compile EA (Windows), run MQL5 unit tests if headless-feasible (OQ4), Python tests, secret scan |
| Demo | MetaQuotes VPS ← Ultima Markets demo + FTMO demo/free trial | Forward test |
| Live-small | MetaQuotes VPS ← owner's live account, 0.25 % risk | First real money |
| Live | Each trusted user's VPS | Rollout |

**Pipeline:**
1. PR → `staging`: compile + tests + secret scan must pass.
2. `staging` → `main`: requires backtest gate report attached for strategy-affecting changes.
3. Tag `vX.Y.Z` on `main` → release workflow generates `Licence.mqh` from secret, compiles one `.ex5` per user (build ID embedded), attaches artefacts to a **private** release (or uploads to private storage), plus `.set` presets.
4. Manual distribution; users install and migrate to their MetaQuotes VPS.
5. **Rollback:** previous tagged `.ex5` retained; user replaces file and re-migrates. Positions are protected by broker-side SL/TP during swap.

## 11. NFR Mapping

| NFR | How it's met |
|---|---|
| NFR-001 | New-bar-only evaluation; Core classes pure; tester/live share code; no `iCustom` repainting indicators |
| NFR-002 | Incremental swing updates on new bar; ring buffers; profiling run in M3 |
| NFR-003 | MetaQuotes VPS; `StateStore` persistence; recovery routine in `OnInit` |
| NFR-004 | Central `entries_blocked` flag; broker-side SL/TP set at order placement; magic-number filtering |
| NFR-005 | Generated licence, secret scanning, no DLL/WebRequest |
| NFR-006 | Data minimisation; per-person report routing; retention policy |
| NFR-007 | Acknowledgement template, disclaimers in notifications/reports, FTMO rule checklist (T-061), Phase 3 legal gate |
| NFR-008 | Core/Adapter split; unit-test coverage check |
| NFR-009 | `Config::Validate()`; presets in repo |
| NFR-010 | Reason-coded journal on every state transition |
| NFR-011 | Okabe-Ito palette for chart objects; report HTML template + plain-text part |
| NFR-012 | Inputs for suffix/timezone; account-currency-agnostic risk maths via tick value |

## 12. Open Questions

- OQ2/OQ3 — server timezone, symbol suffixes and EA rules for Ultima Markets and FTMO.
- OQ4 — headless MetaEditor compile and MQL5 test execution in GitHub Actions.
- ~~OQ5 — Strategy Tester reliability and determinism on the Proxmox Windows VM~~ — resolved 2026-12-06 ([env.md](env.md)).
- OQ11 — the tester `Report=` file isn't saved in `/config` runs on build 6380; the gate evaluator may need EA-written results instead.
- OQ6 — `SendMail` availability/limits on MetaQuotes VPS.
- Historical news source for backtests (export from MQL5 Calendar via a live-terminal script vs third-party dataset) — licence/terms to check.
- Cross-chart exposure coordination mechanism: terminal global variables vs counting open positions by magic-number prefix (prefer the latter — stateless).
