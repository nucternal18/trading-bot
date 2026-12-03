# App Flow — drforex-trading-bot

Derives from the [PRD](PRD.md). An EA has no app screens or routes in the usual sense. Its "screens" are the surfaces where a person sees or controls the bot: the MT5 inputs dialog, the chart overlay, the status panel, push notifications, the gate report and (in v1.1) the weekly email.

## 1. Screen / Surface Inventory

| ID | Surface | Location / "route" | Access required | Roles |
|---|---|---|---|---|
| S-01 | EA inputs dialog | MT5 → attach EA to chart → *Inputs* tab / load `.set` | Whitelisted account (licence) | Owner, trusted user |
| S-02 | Chart overlay | Symbol chart (H4 view and M15 view) | Licence | Owner, trusted user, Giovanni (screenshots) |
| S-03 | Status panel | Top-left `Comment()` on chart | Licence | Owner, trusted user |
| S-04 | Push notification | MT5 mobile app (MetaQuotes ID) | User's phone linked in terminal | Owner, trusted user |
| S-05 | Error / licence-blocked state | Chart status panel + alert notification | — | Owner, trusted user |
| S-06 | Calibration review sheet | Exported CSV + chart screenshots from `ExportSwings` | Repo access / shared files | Owner, Giovanni, Simona |
| S-07 | Gate report | `tools` CLI output (Markdown/HTML) | Repo access | Owner, Giovanni |
| S-08 | Weekly report email *(v1.1)* | Recipient inbox | Registry mapping | Each user (own), Owner + Giovanni (combined) |

## 2. Primary Flow — setup lifecycle (per symbol)

```mermaid
stateDiagram-v2
    [*] --> Scanning
    Scanning --> Detected: H4 trend L1-H1-L2-H2 confirmed, Fib drawn
    Detected --> Detected: impulse extends, re-anchor H2
    Detected --> AwaitZone: retracement begins
    AwaitZone --> Invalidated: beyond Fib 1 or graded FAST
    AwaitZone --> InZone: M15 body overlaps 0.71-0.886
    InZone --> Invalidated: beyond Fib 1 or graded FAST
    InZone --> AwaitShift: retracement graded SLOW
    AwaitShift --> Invalidated: beyond Fib 1
    AwaitShift --> Rejected: confirmed but a guard fails
    AwaitShift --> InTrade: confirmed, guards pass, mode A market
    AwaitShift --> PendingOrder: confirmed, guards pass, mode B limit
    PendingOrder --> InTrade: limit filled
    PendingOrder --> Expired: session end or Fib 1 broken
    InTrade --> Closed: TP or SL or Friday cut-off or guard
    Closed --> Scanning
    Rejected --> Scanning
    Invalidated --> Scanning
    Expired --> Scanning
```

Every transition writes a journal row (FR-020). Detected, InZone, InTrade, Closed and Invalidated can also send a push notification (FR-019). The guards checked at confirmation are, in order:

1. licence
2. overall guard
3. daily guard
4. trading day
5. session window
6. news
7. spread
8. exposure
9. entry cap
10. R:R

The first one that fails supplies the reason code.

## 3. Auth Flows

There's no sign-up, sign-in or password reset. The broker login is handled by MT5 itself, and the EA never sees credentials. The equivalent flow is the licence check:

```mermaid
flowchart TD
    A[OnInit] --> B{Running in Strategy Tester?}
    B -- yes --> OK[Licence bypassed]
    B -- no --> C{Account login in whitelist?}
    C -- no --> X1[Status: LICENCE INVALID<br/>notify, no trading]
    C -- yes --> D{Today before expiry?}
    D -- no --> X2[Status: LICENCE EXPIRED<br/>notify, no new entries,<br/>open trades keep SL/TP]
    D -- yes --> E{Expiry within 14 days?}
    E -- yes --> W[Warn daily via notification] --> OK2[Trading enabled]
    E -- no --> OK2
```

**Session expiry equivalent:** the licence is re-checked at the start of each Rome day. Expiry during an open trade blocks new entries only.

## 4. Secondary Flows

### 4.1 Install and run (trusted user)
```mermaid
flowchart LR
    R[Receive personal .ex5 + .set] --> I[Copy .ex5 into MQL5/Experts] --> AT[Attach to EURUSD chart]
    AT --> L[Load preset .set] --> AL[Enable Algo Trading]
    AL --> P[Link MetaQuotes ID for push]
    P --> V[Rent MetaQuotes VPS and migrate]
    V --> H[Receive heartbeat notification next morning]
```

### 4.2 Restart recovery (FR-024)
```mermaid
flowchart TD
    S[OnInit after restart] --> G[Load GuardState]
    G --> P[Scan positions and orders by magic]
    P --> H[Rebuild swings and trend from bar history]
    H --> M{Open position found?}
    M -- yes --> T[Reconstruct setup from comment and anchors, state InTrade]
    M -- no --> Q{Pending order found?}
    Q -- yes --> PO[State PendingOrder]
    Q -- no --> SC[State Scanning or Detected per history]
    T --> J[Journal RECOVERED event]
    PO --> J
    SC --> J
```

### 4.3 Friday cut-off and loss guards
```mermaid
flowchart TD
    N[Each M15 bar] --> F{Friday and server time past cut-off?}
    F -- yes --> C1[Close all own positions and delete pendings] --> J1[Journal + notify]
    F -- no --> D{Equity below day start by DailyLossPct?}
    D -- yes --> H1[daily_halt = true until next Rome day] --> J2[Journal + notify]
    D -- no --> O{Equity below start balance by OverallLossPct?}
    O -- yes --> H2[overall_halt = true until manual reset] --> J3[Journal + notify]
```
Loss guards block **new entries**. They don't close open trades, because broker-side SL/TP limit the remaining risk. *Open question for FTMO: should the daily guard also flatten positions? Track this under OQ3.*

### 4.4 Calibration loop (FR-027, gate G1)
```mermaid
flowchart LR
    E[ExportSwings on sample period] --> SH[Chart screenshots + CSV]
    SH --> GL[Giovanni/Simona label swings, legs, slow/fast]
    GL --> SC[tools calibration score]
    SC --> Q{Agreement at least 90 percent?}
    Q -- no --> TU[Adjust N, k, retracement thresholds] --> E
    Q -- yes --> SO[Giovanni sign-off recorded in DECISIONS]
```

### 4.5 Release (owner)
```mermaid
flowchart LR
    T[Tag vX.Y.Z on main] --> CI[Release workflow]
    CI --> GEN[Generate Licence.mqh per user from secret]
    GEN --> CMP[Compile .ex5 per user]
    CMP --> ART[Private release artefacts + presets]
    ART --> DIST[Owner sends each user their build]
```

### 4.6 Weekly report *(v1.1)*
See [ARCHITECTURE §4.2](../ARCHITECTURE.md#42-v11-weekly-report).

## 5. Edge & Error States

| State | Trigger | What the user sees | System behaviour |
|---|---|---|---|
| Empty / idle | No valid trend | Panel: `Scanning — no trend` | Normal |
| Waiting | Setup detected, no zone touch yet | Fib + zone drawn; panel `Detected — awaiting zone` | Normal |
| Outside session | Confirmation outside session window | Panel shows next window; journal `outside_session` | Signal discarded (A3) |
| Loading / history sync | Insufficient bars after attach | Panel `Loading history (n/needed)` | No decisions until enough bars |
| Offline / disconnected | Broker connection lost | Panel `Disconnected`; heartbeat missing | Broker-side SL/TP protect positions; resume on reconnect |
| Permission denied | Algo Trading disabled / account not whitelisted / trading disabled on symbol | Panel red status + notification | No orders |
| Invalid inputs | `Config::Validate` fails | MT5 init error message | EA doesn't start |
| Calendar unavailable | Calendar API error live | Panel `News: unavailable — entries blocked` | Fail closed |
| Guard halted | Daily/overall loss guard | Panel `HALTED (daily/overall)` + notification | No new entries |
| Not found | Symbol with suffix not found | Init error naming the symbol | EA doesn't start |
| Broker reject | Order error | Notification with error code | Retry ≤ 3 times on price-change codes, then reject |

## 6. Navigation Model

- **Unit of operation:** one EA instance per symbol chart, so 5 charts at full rollout. The chart's own timeframe doesn't matter, because the EA reads H4 and M15 internally. Users are advised to view H4 for context and M15 for entries.
- **Overlay layers:** H4 objects (swings, L1–H2 labels, Fib, zone) are drawn on all timeframes. M15 structure objects are visible only on M15 and lower, using MT5 object visibility flags.
- **Deep links:** none. Each push notification includes the symbol and setup_id so the user can find the chart and the journal row.
- **Reports (v1.1):** each email links to nothing external. Any CSV is attached, so there's no hosted dashboard in v1.1.
