# Data Schema — drforex-trading-bot

Derives from the [PRD](PRD.md) and [TRD](TRD.md).

**There is no database in v1.** Data lives in (a) in-memory MQL5 structs, (b) CSV files in the terminal's `MQL5/Files/DrForex/`, (c) terminal global variables, (d) compile-time generated code, and (e) in v1.1 a reports mailbox. This document defines those shapes so the EA, the Python tools and a future Phase 3 database all share one contract.

## 1. ER Diagram

```mermaid
erDiagram
    ACCOUNT ||--o{ SETUP : "runs"
    ACCOUNT ||--|| GUARD_STATE : "has"
    ACCOUNT ||--o| ACCOUNT_RECIPIENT : "v1.1 routes to"
    LICENCE_CONFIG ||--o{ ACCOUNT : "whitelists"
    EA_CONFIG ||--o{ SETUP : "parameterises"
    SWING_POINT }o--|| TREND_STRUCTURE : "anchors"
    TREND_STRUCTURE ||--o| SETUP : "spawns"
    SETUP ||--o| TRADE : "results in"
    SETUP ||--|| ELLIOTT_VERDICT : "has"
    SETUP ||--o{ JOURNAL_ROW : "is logged as"
    TRADE ||--o{ JOURNAL_ROW : "is logged as"
    NEWS_EVENT }o--o{ SETUP : "may block"
    LABEL_RECORD }o--o{ SWING_POINT : "compared with"
    ACCOUNT ||--o{ WEEKLY_REPORT : "v1.1 receives"
    JOURNAL_ROW }o--|| WEEKLY_REPORT : "v1.1 aggregated into"
```

`ACCOUNT` is not stored as its own record; it is the MT5 account number (`login`) that keys files, guard state and reports.

## 2. Entities

### 2.1 SwingPoint (in-memory; exported for calibration)
| Field | Type | Nullable | Default | Constraints | Notes |
|---|---|---|---|---|---|
| symbol | string | no | — | | |
| timeframe | enum {H4, M15} | no | — | | |
| kind | enum {HIGH, LOW} | no | — | | |
| bar_time | datetime (server) | no | — | | Time of the swing candle |
| price | double | no | — | > 0 | Wick extreme (high/low) |
| confirmed_time | datetime | no | — | ≥ bar_time | Bar at which fractal confirmed (N bars later) |
| size_atr | double | no | — | ≥ min size k | Move from previous opposite swing ÷ ATR |

### 2.2 TrendStructure (in-memory)
| Field | Type | Nullable | Default | Constraints | Notes |
|---|---|---|---|---|---|
| direction | enum {LONG, SHORT} | no | — | | |
| l1, h1, l2, h2 | SwingPoint | no | — | LONG: l2 > l1, h2 > h1 (mirror SHORT) | Naming is for LONG; SHORT uses h1,l1,h2,l2 mirror |
| break_bar_time | datetime | no | — | | H4 candle whose body closed beyond H1 |
| reanchor_count | int | no | 0 | ≥ 0 | Times H2 extended (FR-003) |

### 2.3 Setup (in-memory + StateStore; journaled)
| Field | Type | Nullable | Default | Constraints | Notes |
|---|---|---|---|---|---|
| setup_id | string | no | — | unique `<login>-<symbol>-<h2 time>` | Stable across restarts |
| symbol | string | no | — | | Including broker suffix |
| direction | enum | no | — | | |
| state | enum | no | DETECTED | see [APP_FLOW §2](APP_FLOW.md) | |
| fib_0, fib_1 | double | no | — | | H2 and L2 prices (LONG) |
| fib_071, fib_0786, fib_0886, fib_05 | double | no | — | derived | |
| tp1, tp2, tp3 | double | no | — | 0, −0.27, −0.618 ext. | |
| zone_touch_time | datetime | yes | null | | First M15 body overlap (A1) |
| retr_time_ratio | double | yes | null | | FR-005 (a) |
| retr_max_body_atr | double | yes | null | | FR-005 (b) |
| retr_counter_swings | int | yes | null | | FR-005 (c) |
| retr_grade | enum {SLOW, FAST, PENDING} | no | PENDING | | |
| shift_confirm_time | datetime | yes | null | | FR-007 |
| outcome | enum {OPEN, TRADED, REJECTED, INVALIDATED, EXPIRED} | no | OPEN | | |
| reason_code | enum | yes | null | TRD §7 list | Required unless TRADED/OPEN |

### 2.4 ElliottVerdict (in-memory; journaled)
| Field | Type | Nullable | Default | Constraints | Notes |
|---|---|---|---|---|---|
| setup_id | string | no | — | FK Setup | |
| wave_context | string | yes | null | e.g. `W4→W5`, `C`, `UNKNOWN` | Labelling heuristics pending OQ1 |
| rule1..rule5 | enum {PASS, FAIL, NA} | no | NA | | 5 hard rules |
| verdict | enum {PASS, FAIL, UNKNOWN} | no | UNKNOWN | | Shadow only (FR-017) |

### 2.5 Trade (MT5 position/deal + journal)
| Field | Type | Nullable | Default | Constraints | Notes |
|---|---|---|---|---|---|
| setup_id | string | no | — | FK Setup | Stored in order comment (truncated) + magic |
| magic | long | no | — | per symbol | Ownership filter |
| ticket | ulong | no | — | | Position ID |
| entry_mode | enum {A_MARKET, B_LIMIT} | no | — | | |
| entry_price, sl, tp | double | no | — | | |
| volume | double | no | — | broker min/step | |
| risk_pct | double | no | — | (0, 2] | |
| planned_rr | double | no | — | ≥ min R:R | |
| open_time, close_time | datetime | close nullable | — | | |
| close_reason | enum {TP1, TP2, TP3, SL, BE, FRIDAY_CUTOFF, GUARD, MANUAL} | yes | null | | |
| result_r | double | yes | null | | Realised R multiple |
| pnl_account_ccy | double | yes | null | | Incl. commission + swap |

### 2.6 JournalRow (CSV file; v1.1 email payload) — **the contract**
One row per lifecycle event. File: `MQL5/Files/DrForex/journal_<login>_<symbol>.csv`.

| Field | Type | Nullable | Notes |
|---|---|---|---|
| schema_version | int | no | `1` |
| build_id | string | no | Identifies licensed build (leak attribution) |
| account_login | long | no | **Personal data** |
| server | string | no | Broker server name |
| mode | enum {LIVE, DEMO, TESTER} | no | |
| event_time | datetime ISO-8601 (server) + `event_time_utc` | no | |
| event | enum {DETECTED, ZONE_TOUCH, GRADED, CONFIRMED, OPENED, PARTIAL, CLOSED, REJECTED, INVALIDATED, EXPIRED} | no | |
| setup_id, symbol, direction | | no | |
| Fib/anchor fields (l1..h2 prices/times, fib levels) | | no | Snapshot at event |
| retracement metrics + grade | | yes | |
| ew_verdict, ew_rule1..5, ew_context | | yes | |
| entry/sl/tp/volume/risk_pct/planned_rr | | yes | On OPENED |
| close_reason/result_r/pnl | | yes | On CLOSED |
| reason_code | enum | yes | On REJECTED/INVALIDATED |
| spread_points | int | yes | At decision time |
| equity_before | double | yes | **Sensitive** — balance info |

### 2.7 GuardState (terminal global variables + file backup)
| Field | Type | Nullable | Default | Constraints | Notes |
|---|---|---|---|---|---|
| start_balance | double | no | balance at first run | > 0 | A14; reset only manually |
| day_key | date (Rome) | no | today | | |
| day_start_equity | double | no | equity at Rome-day start | | Daily guard base |
| daily_halt | bool | no | false | | |
| overall_halt | bool | no | false | | Requires manual reset input |
| entries_blocked_reason | enum | yes | null | | Fail-closed reason (NFR-004) |

### 2.8 EAConfig (MT5 inputs / `.set` preset)
| Group | Field | Type | Default | Constraints |
|---|---|---|---|---|
| Timeframes | TrendTF / EntryTF | ENUM_TIMEFRAMES | H4 / M15 | TrendTF > EntryTF |
| Swings | FractalN_H4 / FractalN_M15 | int | 2 / 2 | 1–10 |
| Swings | MinSwingATR_H4 / MinSwingATR_M15 | double | 1.0 / 0.5 | 0–5 |
| Retracement | MinTimeRatio / MaxBodyATR / MinCounterSwings | double/double/int | 1.0 / 1.5 / 1 | >0 / >0 / ≥0 |
| Entry | EntryMode | enum | A_MARKET | |
| Entry | LimitAnchor (mode B) | enum {LAST_HL, HALF_LEG} | LAST_HL | |
| Entry | EntryCapFib | double | 0.5 | 0–0.71 |
| Risk | RiskPct / MinRR / SlBufferPips | double | 1.0 / 1.5 / 2.0 | (0,2] / ≥1 / ≥0 |
| Exits | TpMode | enum {TP1_FULL, PARTIAL_TP2, PARTIAL_TP3} | TP1_FULL | |
| Exits | PartialPct | double | 50 | 1–99 |
| Schedule | Session1 / Session2 (Rome) | string `HH:MM-HH:MM` | 09:00-11:00 / 14:00-16:00 | start < end |
| Schedule | TradeDays | bitmask | Tue–Fri | |
| Schedule | FridayLastEntryRome / FridayCloseServer | time | 11:00 / 21:00 | |
| Broker | SymbolSuffix / ServerTzModel | string / enum | "" / GMT2_3_US_DST | |
| Limits | MaxPosPerSymbol / MaxPosTotal | int | 1 / 3 | ≥1 |
| Guards | DailyLossPct / OverallLossPct | double | 3 / 8 | >0 |
| Filters | NewsFilterEnabled / NewsWindowMin / MaxSpreadPoints | bool/int/int | true / 30 / 0 (off) | |
| Elliott | ElliottEnforce | bool | false | |
| Notify | Notify* toggles / NotifyIncludeBalance / HeartbeatEnabled | bool | true / false / true | |
| Debug | LogLevel / DrawObjects | enum / bool | INFO / true | |

### 2.9 LabelRecord (CSV from Giovanni/Simona)
| Field | Type | Nullable | Notes |
|---|---|---|---|
| labeller | string | no | `giovanni` / `simona` |
| symbol, timeframe | | no | |
| kind | enum {SWING_HIGH, SWING_LOW, TREND_LEG, RETR_SLOW, RETR_FAST, SETUP_VALID, SETUP_INVALID} | no | |
| bar_time | datetime (server, stated tz) | no | |
| price | double | yes | |
| note | string | yes | Free text |

### 2.10 NewsEvent
| Field | Type | Nullable | Notes |
|---|---|---|---|
| time_utc | datetime | no | |
| currency | string(3) | no | |
| importance | enum {LOW, MODERATE, HIGH} | no | Filter uses HIGH |
| title | string | yes | |
| source | enum {MQL5_CALENDAR, CSV_EXPORT} | no | CSV for tester (A11) |

### 2.11 LicenceConfig (compile-time; source JSON is a CI secret)
| Field | Type | Notes |
|---|---|---|
| build_id | string | Per user build |
| accounts | long[] | Whitelisted logins (**personal data**) |
| servers | string[] | Optional server-name pinning |
| expires_at | date | |

### 2.12 AccountRecipient *(v1.1, secret registry)*
| Field | Type | Notes |
|---|---|---|
| account_login | long | Unique |
| person_alias | string | e.g. `user-03` |
| email | string | **PII** |
| role | enum {OWNER, AUTHORITY, USER} | OWNER/AUTHORITY receive combined |

### 2.13 WeeklyReport *(v1.1, generated artefact)*
| Field | Type | Notes |
|---|---|---|
| week_start / week_end | date | Rome |
| account_login or `COMBINED` | | |
| stats JSON | object | Computed by code: trades, wins, PF, expectancy R, P&L %, max DD, rejections by reason, EW shadow split |
| narrative | text | Claude-written, references stats only |
| sent_at / resend_message_id | | Delivery audit |

## 3. Relationships & Cardinality
- One account runs 0..n setups across symbols; at most **one active setup per symbol** (FR-006).
- One TrendStructure spawns at most one Setup; one Setup yields 0..1 Trade.
- Each Setup has exactly one ElliottVerdict (possibly UNKNOWN).
- Setup and Trade emit 1..n JournalRows (one per lifecycle event).
- GuardState is 1:1 with account (shared across all EA charts on that account).
- v1.1: account 0..1 recipient; recipient receives 0..n weekly reports.

**Entity → requirement / flow map**

| Entity | Requirements | Flow |
|---|---|---|
| SwingPoint | FR-001, FR-027 | APP_FLOW §2, §4.4 |
| TrendStructure | FR-002, FR-003 | APP_FLOW §2 |
| Setup | FR-004–FR-009 | APP_FLOW §2 |
| ElliottVerdict | FR-017 | APP_FLOW §2 |
| Trade | FR-008, FR-010, FR-011, FR-013 | APP_FLOW §2, §4.3 |
| JournalRow | FR-020, FR-026, FR-029 | APP_FLOW §2, §4.6 |
| GuardState | FR-015, NFR-004 | APP_FLOW §4.2, §4.3 |
| EAConfig | FR-025, NFR-009 | APP_FLOW §4.1 |
| LabelRecord | FR-027 | APP_FLOW §4.4 |
| NewsEvent | FR-016 | APP_FLOW §2 |
| LicenceConfig | FR-022 | APP_FLOW §3, §4.5 |
| AccountRecipient | FR-030, NFR-006 | APP_FLOW §4.6 |
| WeeklyReport | FR-030 | APP_FLOW §4.6 |

## 4. Indexes
No database. Equivalent lookups:
| Lookup | Mechanism | Serves |
|---|---|---|
| Own positions | `PositionsTotal()` loop filtered by magic prefix | Exposure limits, recovery |
| Setup by id | `setup_id` deterministic from login+symbol+H2 time | Restart recovery, journal joins |
| Journal by account/week *(tools)* | pandas groupby on `account_login`, `event_time_utc` | Reports, gate evaluation |
| *Phase 3 DB* | composite index `(account_login, event_time_utc)`; unique `(setup_id, event)` | Ingestion API queries, idempotent inserts |

## 5. Data Classification
| Data | Class | Handling |
|---|---|---|
| Account login numbers | Personal data (UK/EU GDPR — identifies a natural person's account) | In licence secret, journal, registry; never in public repo |
| Balances, equity, P&L | Sensitive financial personal data | Journal only; excluded from notifications by default |
| Email addresses (v1.1) | PII | Secret registry only |
| Strategy parameters/presets | Confidential business IP | Private repo |
| Label files | Confidential IP | Private repo |
| Bar/price data | Non-personal | — |
Encryption at rest: relies on VPS/OS and GitHub; v1.1 mailbox provider encryption; Phase 3 DB must encrypt at rest.

## 6. Ownership & Access Rules
- Each user's journal files are theirs; they live on their VPS and are shared voluntarily (v1).
- v1.1 reports: a user receives only rows where `account_login` maps to them; combined reports only to OWNER/AUTHORITY roles. Enforced in code with a test that fails if a report contains another account's login.
- Permission matrix: [TRD §4](TRD.md#4-authentication--authorization).

## 7. Retention & Deletion
| Data | Retention | Deletion |
|---|---|---|
| Journal CSV (VPS) | User-controlled | User deletes files |
| Backtest outputs | Kept in VM/out-of-repo storage while relevant | Manual |
| Reports mailbox (v1.1) | 24 months rolling | Automated purge in scheduled task |
| Registry entry (v1.1) | While user participates | Removed on exit; their mailbox rows purged on request (GDPR erasure) |
| Licence whitelist | While build valid | Remove on rebuild |
Erasure path: on request, remove the person from registry + licence secret, purge their mailbox messages, confirm in writing.

## 8. Migration Strategy
- **Schema versioning:** `schema_version` column; additive changes keep version, breaking changes bump it; Python reader supports N and N−1.
- `schemas/journal_row.v1.json` is the single source; MQL5 writer column order is tested against it.
- **Phase 3:** Postgres + Prisma or Alembic (decide with stack then); backfill from v1.1 mailbox archive.
- **Seed data:** fixture bar CSVs + Giovanni label sets under `tests/`.

## 9. Draft Schema (MQL5 structs — draft)

```cpp
// Include/DrForex/Core/Types.mqh — DRAFT
enum ESwingKind { SWING_HIGH, SWING_LOW };
enum EDirection { DIR_LONG, DIR_SHORT };
enum ERetrGrade { RETR_PENDING, RETR_SLOW, RETR_FAST };
enum ESetupState { ST_DETECTED, ST_AWAIT_ZONE, ST_IN_ZONE, ST_AWAIT_SHIFT,
                   ST_PENDING_ORDER, ST_IN_TRADE, ST_CLOSED, ST_REJECTED,
                   ST_INVALIDATED, ST_EXPIRED };
enum EReason { R_NONE, R_TREND_INVALID, R_RETR_FAST, R_BEYOND_FIB1, R_NO_ZONE_TOUCH,
               R_BEYOND_ENTRY_CAP, R_RR_BELOW_MIN, R_OUTSIDE_SESSION, R_DAY_BLOCKED,
               R_NEWS_BLOCK, R_SPREAD_TOO_WIDE, R_EXPOSURE_LIMIT, R_DAILY_GUARD,
               R_OVERALL_GUARD, R_LICENCE_INVALID, R_BROKER_REJECT, R_EW_FAIL };

struct SSwingPoint {
   ESwingKind kind;
   datetime   barTime;
   datetime   confirmedTime;
   double     price;
   double     sizeAtr;
};

struct STrend {
   EDirection  dir;
   SSwingPoint p1, p2, p3, p4;   // LONG: L1,H1,L2,H2 ; SHORT: H1,L1,H2,L2
   datetime    breakBarTime;
   int         reanchorCount;
};

struct SFib {
   double lvl0, lvl1;            // H2 / L2 for LONG
   double Level(double ratio) const { return lvl0 - (lvl0 - lvl1) * ratio; } // works both directions
};
```
