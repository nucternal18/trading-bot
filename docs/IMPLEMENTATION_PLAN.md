# Implementation Plan — drforex-trading-bot

Derives from the [PRD](PRD.md), [TRD](TRD.md), [ARCHITECTURE](../ARCHITECTURE.md), [BACKEND_SCHEMA](BACKEND_SCHEMA.md), [APP_FLOW](APP_FLOW.md), [UI_UX_BRIEF](UI_UX_BRIEF.md) and [DECISIONS](../DECISIONS.md).

Capacity: one developer at about 15 hours a week. Size: **S** ≤ 4 h, **M** ≈ 4–12 h, **L** ≈ 12–25 h. Calendar estimates are in [ROADMAP.md](../ROADMAP.md).

## 1. Phases / Milestones

| Phase | Goal | Exit gate |
|---|---|---|
| **M0 Foundations** | VM, repo, test runner, CI, broker accounts | Hello-EA compiles in CI; MQL5 and Python tests run; server timezone verified |
| **M1 Structure engine** | Swings, trend, Fib, H4 overlay, calibration tooling | G1 fidelity ≥ 90 % on swings and trend |
| **M2 Setup engine** | Zone, retracement grading, M15 shift, state machine | G1 fidelity ≥ 90 % on retracement labels; entries visually correct |
| **M3 Risk & execution** | Sizing, orders, schedule, guards, news, journal, notifications, licence, recovery | Unit tests and Strategy Tester integration checks pass |
| **M4 Backtest & tune (EURUSD)** | Tuning 2020–23, OOS 2024–26 | Gate report PASS (G2, G3), or a documented no-go |
| **M5 Elliott shadow** | Wave labelling, 5 rules, verdict logging | Verdict on 100 % of setups; Giovanni has reviewed sample labels |
| **M6 Demo forward test** | Licensed builds, VPS, 4 weeks on demo | G4 |
| **M7 Trusted rollout** | Small live accounts, then the 5 users | G5 clean operation |
| **v1.1** | Reports, EW enforcement decision, other 4 symbols | Per-symbol gate PASS |
| **Phase 3** | Paid product | Legal gate first (out of scope for this plan) |

## 2. Task Breakdown

### M0 Foundations
| Task ID | Description | FR/NFR refs | Depends on | Size | Definition of Done |
|---|---|---|---|---|---|
| T-001 | Set up the Windows VM (Proxmox, x86_64), install MT5 portable (pin the build), junction the VM's pull-only clone `mql5/` into the terminal data folder, SSH from the Mac; test Strategy Tester stability and determinism ([guide](setup/windows-vm-mt5.md), ADR-0016) | NFR-002 | — | M | 1-year EURUSD real-tick test of a sample EA runs; build number noted in `docs/env.md` |
| T-002 | Repo layout per ARCHITECTURE §3; `.gitignore` (licence, generated files, `.ex5`, tester output); `schemas/journal_row.v1.json`; `config/licence.example.json` | NFR-005 | — | S | Tree matches; nothing sensitive tracked |
| T-003 | MQL5 assertion library and `RunTests.mq5` runner (CSV fixture loader, pass/fail summary, non-zero result flag) | NFR-008 | T-001 | M | Sample tests pass/fail correctly |
| T-004 | Python `tools/` project (uv, ruff, pytest, pydantic `JournalRow` model generated from the schema) | NFR-008 | T-002 | S | `uv run pytest` green in CI |
| T-005 | **Spike:** headless MetaEditor compile (and if possible `RunTests`) on a GitHub Actions Windows runner | — | T-003 | M | Go/no-go note recorded; fallback = compile locally and check in the build log |
| T-006 | CI workflow: compile, MQL5 tests (if T-005 allows), pytest, secret scan; branch protection on `main`/`staging` | NFR-005 | T-004, T-005 | M | PR checks required |
| T-007 | Open Ultima Markets demo and FTMO free-trial accounts; record server timezone, symbol suffixes, hedging/netting, commission, tick-history depth | FR-023, NFR-012 | — | S | `docs/env.md` broker table; OQ2 partly closed |
| T-008 | `ExportNews.mq5` dumps MQL5 calendar high-impact events 2020→now to CSV for tester use | FR-016 | T-001 | M | CSV committed to private data folder; count sanity-checked |

### M1 Structure engine
| Task ID | Description | FR/NFR refs | Depends on | Size | Definition of Done |
|---|---|---|---|---|---|
| T-010 | `IBarSeries` interface, array implementation, fixture builder; incremental ATR | NFR-001, NFR-008 | T-003 | M | Unit tests for indexing and ATR parity with MT5 iATR |
| T-011 | Swing detection: fractal N + k×ATR, wick-based, confirm-only | FR-001 | T-010 | M | Tests: equal highs, inside bars, gaps, no-repaint property |
| T-012 | Trend detection L1→H1→L2→H2 with body-close break; mirror for shorts | FR-002 | T-011 | M | Tests for valid/invalid sequences both directions |
| T-013 | Fib anchoring, level math, re-anchoring while the impulse extends | FR-003 | T-012 | S | Tests incl. re-anchor count |
| T-014 | Chart adapter + theme tokens; H4 overlay (swings, labels, legs, Fib, zone) | FR-018, NFR-011 | T-013 | M | Objects prefixed, cleaned on removal, readable light/dark |
| T-015 | Calibration tooling: `ExportSwings.mq5` + label CSV template + Python scorer | FR-027 | T-011, T-004 | M | Scorer outputs agreement % per label kind |
| T-016 | **Calibration round 1** with Giovanni/Simona: swings and trend legs on EURUSD sample; tune N/k | FR-001, FR-002 | T-014, T-015 | M | ≥ 90 % agreement; sign-off recorded in DECISIONS |

### M2 Setup engine
| Task ID | Description | FR/NFR refs | Depends on | Size | Definition of Done |
|---|---|---|---|---|---|
| T-020 | Golden zone + M15 body-touch detection | FR-004 | T-013 | S | Wick-only touches rejected in tests |
| T-021 | Retracement grader (time ratio, max body ATR, M15 counter-swings) | FR-005 | T-011, T-020 | M | Each metric logged; tests for slow/fast fixtures |
| T-022 | Invalidation rules + single active setup per symbol | FR-006 | T-021 | S | Tests: beyond Fib 1, fast grade, new trend replaces |
| T-023 | M15 conservative momentum shift (A2 sequence), long and short | FR-007 | T-011 | L | Tests for break-first and failure-first variants that end in 2H+2L |
| T-024 | `SetupStateMachine` per APP_FLOW §2 with reason-coded transitions | FR-006, FR-008 | T-022, T-023 | L | Transition table fully unit-tested |
| T-025 | Entry cap (beyond 0.5 → reject) | FR-009 | T-024 | S | Test + reason code |
| T-026 | M15 overlay: shift points, grade tag, state tag, invalidated fade | FR-018 | T-014, T-024 | M | Visual check on 10 historical setups |
| T-027 | **Calibration round 2:** ~30 Giovanni-labelled retracements (slow/fast) + setup validity; tune thresholds | FR-005, FR-007 | T-026, T-015 | M | ≥ 90 % agreement; Giovanni confirms A1/A2 (OQ9) |

### M3 Risk & execution
| Task ID | Description | FR/NFR refs | Depends on | Size | Definition of Done |
|---|---|---|---|---|---|
| T-030 | Risk calc: lot from risk % and SL distance via tick value; volume step rounding; R:R check | FR-011 | T-010 | M | Tests across JPY-less/quote-currency cases, min/max volume |
| T-031 | Execution adapter: mode A market, mode B limit + expiry, SL/TP, partial at TP1 + BE, TP2/TP3 runner; retries | FR-008, FR-010 | T-030, T-024 | L | Tester run exercises every mode |
| T-032 | `Clock`/`Session`: Europe/Rome DST, server-tz model, live verification vs `TimeGMT()`, sessions, trading days, Friday last entry | FR-012, FR-023 | T-007 | M | Tests across EU/US DST transition weeks |
| T-033 | Friday cut-off close-all + delete pendings | FR-013 | T-031, T-032 | S | Tester: every Friday flat after cut-off |
| T-034 | Exposure limits by magic-prefix count | FR-014 | T-031 | S | Tester multi-symbol run never exceeds 1/3 |
| T-035 | `GuardState` persistence + daily/overall loss guards (fail closed) | FR-015, NFR-004 | T-032 | M | Guard tests; restart keeps halts |
| T-036 | News filter: live calendar adapter + tester CSV adapter, fail closed | FR-016, NFR-004 | T-008, T-032 | M | Blocks ±30 min in tester on known NFP/CPI dates |
| T-037 | Max-spread filter | FR-028 | T-024 | S | Reason code `spread_too_wide` |
| T-038 | Journal writer (schema v1) + contract round-trip test with Python | FR-020, NFR-010 | T-024, T-004 | M | 100 % tester rows validate |
| T-039 | Structured logger with levels; no secrets | FR-021 | T-002 | S | Format matches TRD §7 |
| T-040 | Notifier: events, toggles, de-dup, heartbeat | FR-019, NFR-010 | T-024 | M | Each event fires once in demo smoke test |
| T-041 | Licence module + build-time generator script (JSON → `Licence.generated.mqh`), tester bypass, expiry warning | FR-022, NFR-005 | T-002 | M | Non-whitelisted demo account blocked |
| T-042 | Restart recovery per APP_FLOW §4.2 | FR-024, NFR-003 | T-031, T-035, T-038 | L | Kill/restart in each state on demo → no orphan/duplicate orders |
| T-043 | `Config::Validate()`, symbol suffix handling, broker property checks | NFR-009, FR-023, NFR-012 | T-032 | S | Invalid inputs → init fails with field message |
| T-044 | Tester integration checks script (journal-based assertions: session, Friday flat, exposure, guard behaviour) | FR-026, NFR-001 | T-038 | M | Checks pass on 2020–2023 run |
| T-045 | Profiling: per-bar processing time; tester run duration | NFR-002 | T-044 | S | < 50 ms/bar; 6-year run duration recorded |

### M4 Backtest & tune (EURUSD)
| Task ID | Description | FR/NFR refs | Depends on | Size | Definition of Done |
|---|---|---|---|---|---|
| T-050 | Tester `.ini` configs: tune 2020-01→2023-12, OOS 2024-01→2026-11, real ticks, Ultima Markets commission | FR-026 | T-044 | S | Reproducible runs from repo configs |
| T-051 | Gate evaluator (tester report + journal → PF, expectancy R, DD, monthly %, trade count, rejection split, EW split) → S-07 report | FR-026 | T-038 | M | Evaluator unit-tested on synthetic journals |
| T-052 | Tuning on 2020–23 with a small parameter grid (≤ 4 inputs varied) | FR-005, FR-001 | T-050, T-051, T-027 | L | Chosen parameters + rationale recorded |
| T-053 | OOS validation run + gate report + Giovanni review | — | T-052 | M | PASS → proceed; FAIL → documented no-go/rework decision |
| T-054 | EURUSD `.set` preset from validated parameters | FR-025, NFR-009 | T-053 | S | Preset versioned |
| T-055 | If < 100 trades: decide pooled-symbol or extended-history approach | — | T-053 | S | Decision ADR (closes OQ7) |

### M5 Elliott shadow
| Task ID | Description | FR/NFR refs | Depends on | Size | Definition of Done |
|---|---|---|---|---|---|
| T-056 | Elliott session with Giovanni (extension tool, market-maker cycle, wave degree of the setup) | FR-017 | — | S | Notes added to strategy-source-notes; OQ1 closed or narrowed |
| T-057 | H4 wave labelling from swings (from lowest minimum; candidate counts) | FR-017 | T-011, T-056 | L | Labels drawn; Giovanni reviews 10 samples |
| T-058 | 5-rule evaluator + verdict per setup → journal + overlay; `ElliottEnforce` input (default off) | FR-017, FR-018, FR-020 | T-057, T-038 | M | Verdict on 100 % of setups; enforce-off has zero trade impact (tester diff) |

### M6 Demo forward test
| Task ID | Description | FR/NFR refs | Depends on | Size | Definition of Done |
|---|---|---|---|---|---|
| T-060 | Release workflow: per-user licensed builds from secret, private artefacts, presets, build IDs | FR-022, FR-025, NFR-005 | T-041, T-006, T-054 | M | Tag → artefacts; no whitelist in logs |
| T-061 | FTMO rules checklist (EA policy, news, weekend, daily-loss computation, min days) → preset/inputs adjustments | NFR-007 | T-007 | S | Checklist in `docs/ftmo.md`; OQ3 closed |
| T-062 | Deploy to MetaQuotes VPS on Ultima Markets demo + FTMO demo | NFR-003 | T-060, T-061 | S | Heartbeats received daily |
| T-063 | Recovery and disconnect drills on demo VPS | FR-024, NFR-003 | T-062 | S | Drill log; no defects open |
| T-064 | 4-week forward test review vs backtest expectations | — | T-062 | M | G4 PASS signed by owner + Giovanni |

### M7 Trusted rollout
| Task ID | Description | FR/NFR refs | Depends on | Size | Definition of Done |
|---|---|---|---|---|---|
| T-070 | User acknowledgement template + install guide (APP_FLOW §4.1) + disclaimer copy | NFR-007 | — | S | Signed by each user before receiving a build |
| T-071 | Owner live account at 0.25 % risk for ≥ 2 weeks | — | T-064 | S | No execution defects |
| T-072 | Builds to ~5 users; onboarding; full-risk switch after owner sign-off | FR-022 | T-070, T-071 | M | All accounts running; G5 tracked |
| T-073 | Privacy note: data held, retention, erasure path (BACKEND_SCHEMA §7) | NFR-006 | — | S | Shared with users alongside acknowledgement |

### v1.1
| Task ID | Description | FR/NFR refs | Depends on | Size | Definition of Done |
|---|---|---|---|---|---|
| T-080 | Spike: `SendMail` from MetaQuotes VPS, size limits (OQ6); EA email exporter with fenced, checksummed rows | FR-029 | T-038 | M | Round-trip parse 100 % |
| T-081 | Reports mailbox, parser, account registry secret, validation | FR-030, NFR-006 | T-080 | M | Malformed/unknown-account messages rejected |
| T-082 | Stats engine + HTML/plain-text report templates (WCAG AA) | FR-030, NFR-011 | T-051, T-081 | M | Isolation test: no foreign account data |
| T-083 | Resend integration (domain SPF/DKIM/DMARC) + weekly Claude scheduled task | FR-030 | T-082 | M | Week's reports delivered; numbers traceable |
| T-084 | EW enforcement decision from shadow data (PASS vs FAIL expectancy) | FR-017 | T-058, T-072 | S | ADR superseding/confirming 0006 |
| T-085 | Per-symbol calibration + tune/OOS + preset for EURGBP, GBPAUD, EURCAD, AUDUSD (sequential) | FR-025, FR-026 | T-053 | L ×4 | Gate PASS per symbol before release |

## 3. Critical Path

```mermaid
flowchart LR
    T001[T-001 VM] --> T003[T-003 Test runner] --> T010[T-010 BarSeries] --> T011[T-011 Swings] --> T012[T-012 Trend] --> T013[T-013 Fib]
    T013 --> T014[T-014 Overlay] --> T016[T-016 Calib 1]
    T011 --> T023[T-023 M15 shift] --> T024[T-024 State machine]
    T016 --> T027[T-027 Calib 2]
    T024 --> T031[T-031 Execution] --> T042[T-042 Recovery]
    T024 --> T038[T-038 Journal] --> T044[T-044 Integration] --> T050[T-050 Tester configs] --> T052[T-052 Tune]
    T027 --> T052 --> T053[T-053 OOS gates] --> T054[T-054 Preset] --> T060[T-060 Release] --> T062[T-062 Demo VPS] --> T064[T-064 4-week review] --> T072[T-072 Rollout]
```

Giovanni-dependent nodes (T-016, T-027, T-053, T-056, T-064) are the schedule risk. Book his sessions early.

## 4. Testing & QA Gates per Phase

| Phase | Gate |
|---|---|
| M0 | CI green; tester runs on VM; broker timezone recorded |
| M1 | Unit tests ≥ 90 % decision branches for Swing/Trend/Fib; calibration ≥ 90 % |
| M2 | State-machine transition table fully covered; calibration ≥ 90 %; Giovanni confirms A1/A2 |
| M3 | All integration checks (T-044) pass; recovery tests pass on demo; perf targets met |
| M4 | Gate report PASS on OOS (G2, G3) |
| M5 | Enforce-off produces identical trades (tester diff) |
| M6 | G4 signed off |
| M7 | G5: zero missed weekend closes and zero guard failures over first 4 live weeks |

## 5. Security Checklist (before first live deploy, T-071)

- [ ] No whitelist, account numbers, emails or keys in tracked files (secret scan clean, history checked)
- [ ] `Licence.generated.mqh` produced only in CI or locally from a gitignored file
- [ ] No DLL imports; no `WebRequest` in v1 build
- [ ] EA touches only orders with its magic number (test)
- [ ] Broker-side SL/TP set on every order at placement (test)
- [ ] All guards fail closed (tests for calendar error, licence error, invalid broker data)
- [ ] Notifications exclude balances by default
- [ ] Inputs validated; invalid config refuses to start
- [ ] Private GitHub repo; branch protection; 2FA on GitHub, broker and MQL5 accounts
- [ ] Release artefacts private; per-user build IDs logged in the journal
- [ ] Acknowledgement and privacy note signed by each user (T-070, T-073)
- [ ] FTMO checklist applied to FTMO presets (T-061)

## 6. Risks & Mitigations

| # | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R1 | Simplified bot (no extra confirmations) has no edge | Med | High | Pre-agreed gates; documented no-go; v2 adds confirmations ranked by Giovanni's priority |
| R2 | EW theory conflict (wave 4 vs Golden depth) unresolved | Med | Med | Shadow mode; T-056 session; v1 not blocked |
| R3 | Overfitting during tuning | Med | High | ≤ 4 tuned inputs, strict OOS, fidelity-first calibration |
| R4 | Too few trades on EURUSD (< 100) | Med | Med | T-055 pooled-symbol or extended-history decision |
| R5 | Giovanni availability delays calibration | High | Med | Batch labelling sessions; Simona labels first pass |
| R6 | Broker timezone/DST mismatch → wrong session trades | Low | High | Clock tests across DST; live offset self-check |
| R7 | Strategy Tester unreliable when launched over SSH; CI compile infeasible | Med | Low | Early spikes T-001/T-005; fallback: Scheduled Task launch, local compile + log |
| R8 | FTMO rule breach (daily loss computation differs) | Low | High | T-061 checklist; guard margins below FTMO limits |
| R9 | EA leak before Phase 3 | Low | Med | Whitelist + expiry + build IDs |
| R10 | Regulatory exposure (UK/Italy) | Low (v1 free) | High | ADR-0015 posture; legal gate before Phase 3 |
| R11 | Ultima Markets tick data poor before 2022 | Med | Med | T-007 check; fallback to another broker's ticks for tuning, with spread adjustment |

## 7. Traceability Matrix

| Requirement | Task IDs |
|---|---|
| FR-001 | T-011, T-016, T-052 |
| FR-002 | T-012, T-016 |
| FR-003 | T-013 |
| FR-004 | T-020 |
| FR-005 | T-021, T-027, T-052 |
| FR-006 | T-022, T-024 |
| FR-007 | T-023, T-027 |
| FR-008 | T-024, T-031 |
| FR-009 | T-025 |
| FR-010 | T-031 |
| FR-011 | T-030 |
| FR-012 | T-032 |
| FR-013 | T-033 |
| FR-014 | T-034 |
| FR-015 | T-035 |
| FR-016 | T-008, T-036 |
| FR-017 | T-056, T-057, T-058, T-084 |
| FR-018 | T-014, T-026, T-058 |
| FR-019 | T-040 |
| FR-020 | T-038, T-058 |
| FR-021 | T-039 |
| FR-022 | T-041, T-060, T-072 |
| FR-023 | T-007, T-032, T-043 |
| FR-024 | T-042, T-063 |
| FR-025 | T-054, T-060, T-085 |
| FR-026 | T-044, T-050, T-051, T-085 |
| FR-027 | T-015 |
| FR-028 | T-037 |
| FR-029 | T-080 |
| FR-030 | T-081, T-082, T-083 |
| NFR-001 | T-010, T-044 |
| NFR-002 | T-001, T-045 |
| NFR-003 | T-042, T-062, T-063 |
| NFR-004 | T-035, T-036, T-043 |
| NFR-005 | T-002, T-006, T-041, T-060 |
| NFR-006 | T-073, T-081 |
| NFR-007 | T-061, T-070 |
| NFR-008 | T-003, T-004, T-010 |
| NFR-009 | T-043, T-054 |
| NFR-010 | T-038, T-040 |
| NFR-011 | T-014, T-082 |
| NFR-012 | T-007, T-043 |
