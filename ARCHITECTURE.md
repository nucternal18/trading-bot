# Architecture — drforex-trading-bot

Derives from the [TRD](docs/TRD.md). Owns **structure**: components, boundaries, data flow, infrastructure.

## 1. System Context

```mermaid
flowchart LR
    owner["Owner / developer<br/>(Adewoyin)"]
    giovanni["Strategy authority<br/>(Giovanni)"]
    user["Trusted user (~5)"]
    subgraph system["drforex-trading-bot"]
        ea["DrForex EA<br/>(MQL5, per account)"]
        tools["Offline tools<br/>(Python)"]
    end
    broker["Broker MT5 server<br/>(Ultima Markets / FTMO)"]
    vps["MetaQuotes VPS"]
    push["MetaQuotes push service"]
    calendar["MQL5 economic calendar"]
    gh["GitHub<br/>(repo, Actions, private releases)"]
    reports["v1.1: reports mailbox<br/>+ Claude scheduled task + Resend"]

    owner -->|code, presets, builds| gh
    gh -->|whitelisted .ex5 + .set| user
    giovanni -->|labels, sign-offs| tools
    owner --> tools
    user -->|installs, migrates| vps
    vps -->|hosts| ea
    ea <-->|prices, orders| broker
    ea -->|notifications| push
    push --> user
    calendar --> ea
    ea -.->|v1.1 SMTP journal rows| reports
    reports -.->|weekly report| user
```

## 2. Container Diagram

```mermaid
flowchart TB
    subgraph terminal["MT5 terminal (per account, on MetaQuotes VPS)"]
        subgraph eaH4["EA instance per symbol chart (H4/M15 data)"]
            app["App layer<br/>SetupStateMachine, Guards, Config"]
            core["Core layer (pure)<br/>Swing, Trend, Fib, Retracement,<br/>MomentumShift, Elliott, Risk, Session"]
            adapters["Adapters<br/>MarketData, Execution, Calendar,<br/>Notifier, Journal, Chart, Clock,<br/>StateStore, Licence"]
            app --> core
            app --> adapters
        end
        files[("MQL5/Files/DrForex<br/>journal CSV, state")]
        gv[("Terminal global variables<br/>guard state")]
        adapters --> files
        adapters --> gv
    end
    subgraph dev["Developer environment"]
        mac["Mac: editor + Claude Code"]
        vm["Windows VM: MetaEditor + Strategy Tester"]
        py["Python tools (uv)<br/>backtest gates, calibration"]
    end
    subgraph ci["GitHub Actions"]
        win["windows-latest: compile EA, MQL5 tests"]
        lin["ubuntu-latest: pytest, secret scan"]
        rel["release: per-user licensed builds"]
    end
    subgraph v11["v1.1 reporting"]
        mbox[("Reports mailbox")]
        task["Claude scheduled task<br/>parse → stats (code) → narrative"]
        resend["Resend API"]
    end
    adapters -.->|SendMail| mbox
    mbox -.-> task --> resend
    mac --> vm
    vm --> py
    mac --> ci
```

## 3. Directory Structure

```
drforex-trading-bot/
├── mql5/                         # mirrors the MT5 data-folder layout (junction/symlink into the VM terminal)
│   ├── Experts/DrForex/
│   │   └── DrForexEA.mq5         # entry point: OnInit/OnTick/OnTimer/OnDeinit wiring only
│   ├── Include/DrForex/
│   │   ├── Core/                 # pure logic — NO terminal calls
│   │   │   ├── BarSeries.mqh     # IBarSeries interface + array impl
│   │   │   ├── Swing.mqh  Trend.mqh  Fib.mqh  Retracement.mqh
│   │   │   ├── MomentumShift.mqh Elliott.mqh Risk.mqh Session.mqh
│   │   │   └── Types.mqh         # enums, structs, reason codes
│   │   ├── App/
│   │   │   ├── SetupStateMachine.mqh  Guards.mqh  Config.mqh
│   │   └── Adapters/
│   │       ├── MarketData.mqh Execution.mqh Calendar.mqh Notifier.mqh
│   │       ├── Journal.mqh Chart.mqh Clock.mqh StateStore.mqh Licence.mqh
│   │       └── Licence.generated.mqh   # gitignored, produced at build
│   ├── Scripts/DrForex/
│   │   ├── RunTests.mq5          # unit-test runner
│   │   ├── ExportSwings.mq5      # calibration export
│   │   └── ExportNews.mq5        # dump MQL5 calendar to CSV for backtests
│   └── Presets/                  # EURUSD.set, ...
├── tests/mql5/                   # test cases (*.mqh) + fixtures/*.csv bar data
├── tester/                       # Strategy Tester .ini configs (tune / oos windows)
├── tools/                        # Python (uv project)
│   ├── drfx_tools/{gates,calibration,journal,reports}/
│   └── tests/
├── schemas/journal_row.v1.json   # contract between EA writer and Python reader
├── config/licence.example.json   # real licence.json is gitignored
├── docs/ … ARCHITECTURE.md  DECISIONS.md  ROADMAP.md  README.md  CHANGELOG.md
└── .github/workflows/{ci.yml,release.yml}
```

## 4. Data Flow

### 4.1 Core path — setup detection to trade (long; short mirrors)

```mermaid
sequenceDiagram
    autonumber
    participant T as MT5 terminal
    participant SM as SetupStateMachine
    participant C as Core (Swing/Trend/Fib/Retr/MS)
    participant G as Guards
    participant X as Execution
    participant J as Journal + Notifier
    T->>SM: new H4 bar closed
    SM->>C: update swings, evaluate trend L1-H1-L2-H2
    C-->>SM: trend confirmed, Fib L2→H2
    SM->>J: setup_detected (+ EW shadow verdict)
    T->>SM: new M15 bar closed (repeats)
    SM->>C: zone touch? retracement grade? beyond Fib 1?
    alt invalid (fast / beyond Fib 1)
        SM->>J: invalidated(reason)
    else zone touched with body, slow
        SM->>C: momentum shift 2H+2L confirmed?
        C-->>SM: confirmed at close
        SM->>G: session, day, news, spread, exposure, loss guards, licence, entry cap, R:R
        alt any guard fails
            G-->>SM: reject(reason)
            SM->>J: rejected(reason)
        else all pass
            SM->>X: market buy (mode A) / buy limit (mode B), SL below Fib 1, TP at Fib 0
            X-->>SM: ticket / error
            SM->>J: trade_opened + push notification
        end
    end
    T->>SM: TP/SL hit or Friday cut-off
    SM->>J: trade_closed(result R, P&L)
```

### 4.2 v1.1 weekly report

```mermaid
sequenceDiagram
    autonumber
    participant EA as EA (per account)
    participant MB as Reports mailbox
    participant CT as Claude scheduled task
    participant PY as Stats code (Python)
    participant RS as Resend
    EA->>MB: SendMail DRFX|v1|acct|sym|trade (rows + checksum)
    Note over CT: Friday evening (weekly)
    CT->>MB: fetch week's messages
    CT->>PY: validate schema, checksum, account registry
    PY-->>CT: per-account stats + combined stats
    CT->>CT: write narrative around computed numbers only
    CT->>RS: send per-account report (own data only)
    CT->>RS: send combined report to owner + Giovanni
```

## 5. Trust Boundaries

| Boundary | What crosses | Enforcement |
|---|---|---|
| Developer → user | Compiled `.ex5`, `.set` | Licence whitelist + expiry compiled in; source never leaves repo |
| EA ↔ broker | Orders, prices | Broker auth via user's MT5 login (EA never sees password); magic-number scoping |
| EA → push service | Event text | No balances/PII by default |
| EA → mailbox *(v1.1)* | Journal rows tagged by account | Dedicated mailbox; parser treats content as untrusted; checksum + registry check |
| Scheduled task → Resend *(v1.1)* | Per-person reports | Recipient strictly from account→email registry secret; one account per email |
| GitHub | Source, CI secrets | Private repo, secret scanning, branch protection on `main` |

## 6. Infrastructure

- **Runtime:** MetaQuotes VPS per user (chosen at migration for lowest latency to broker server). No DLLs, no inbound connectivity, files not retrievable.
- **Dev:** Windows VM on the owner's Proxmox server (x86_64). It holds a pull-only clone of the repo, whose `mql5/` folders are junctioned into the terminal's data folder (`MQL5\Experts\DrForex`, `MQL5\Include\DrForex`, …). Code is written only on the Mac, and Claude Code drives the VM over SSH ([ADR-0016](docs/adr/0016-proxmox-vm-git-sync-ssh-only.md)).
- **CI:** GitHub-hosted runners; MT5 portable install cached.
- **Backups:** git (code, presets, configs). Journals live on user VPSs in v1 (users export manually); v1.1 mailbox is the de-facto archive.
- **No DNS/CDN/reverse proxy in v1.** Phase 3 services follow the global defaults (DigitalOcean, Nginx, Cloudflare Full-Strict).

## 7. Scaling & Failure Modes

| Failure | Effect | Mitigation |
|---|---|---|
| VPS/terminal restart | In-memory setup state lost | `StateStore` + rebuild from bar history; positions matched by magic number (FR-024) |
| Broker disconnect | No new bars/orders | Broker-side SL/TP protect positions; EA resumes on reconnect; heartbeat notification absence alerts user |
| Calendar unavailable | Unknown news risk | Fail closed: no new entries (FR-016) |
| Requote/reject | Entry missed | ≤ 3 retries for price-change codes; then reject + journal |
| DST mismatch broker vs Rome | Trades in wrong window | DST-aware Session class; startup self-check of server offset vs `TimeGMT()` live |
| Multiple charts racing exposure limit | > 3 positions | Count positions by magic prefix immediately before send; small randomised re-check |
| Licence expiry | EA stops trading | 14-day warning notification; open trades keep broker-side SL/TP |
| Scale | 5 symbols × ~5 accounts | Trivial compute; scaling concern only for Phase 3 central services |

## 8. Cross-Cutting Concerns

- **Config:** MT5 inputs grouped by concern; per-symbol `.set` presets; `Config::Validate()`.
- **Feature flags:** inputs — `EntryMode`, `TpMode`, `ElliottEnforce` (default false), `NewsFilterEnabled`, `SpreadFilterEnabled`, notification toggles.
- **Time:** single `Clock` adapter (server time, GMT, Rome time) — the only place time zones are handled.
- **Determinism:** all decisions on closed bars; Core receives immutable snapshots.
- **i18n:** English only (notifications/reports). Italian could be added for Giovanni later.
- **Caching:** swing lists and ATR maintained incrementally per timeframe.
- **Security:** see [TRD §6](docs/TRD.md#6-security-controls).
