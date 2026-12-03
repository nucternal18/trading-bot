# UI / UX Brief — drforex-trading-bot

Derives from the [PRD](PRD.md) and [APP_FLOW](APP_FLOW.md). The "UI" is the MT5 chart overlay, the inputs dialog, push notifications, the calibration and gate outputs, and (in v1.1) the weekly report email. There's no web or mobile app to design.

## 1. Design Principles

1. **Show what the bot sees.** Every decision the EA makes should be visible on the chart in Giovanni's own vocabulary: highs, lows, Fib, Golden zone and shift in momentum. If he can't verify it at a glance, the overlay has failed.
2. **Silence means healthy, but never total silence.** Notifications go out only for meaningful events, plus a daily heartbeat so that a missing message is itself a signal.
3. **Explain every "no".** Rejected and invalidated setups show and log their reason code. "Why didn't it trade?" should never need a debugger.
4. **Safe defaults, explicit overrides.** Presets carry the tested values, and inputs that change risk are grouped and named plainly.
5. **Calm, not flashy.** Muted colours, minimal objects and no sounds by default. Giovanni's philosophy is calm, deliberate trading.

## 2. Audience & Accessibility

- **Audience:** traders familiar with MT5 and Giovanni's terms, who aren't developers. Giovanni and Simona are Italian speakers; v1 copy is in English, written plainly so machine translation works if needed.
- **Accessibility targets:**
  - Chart colours use the **Okabe-Ito colour-blind-safe palette**, and meaning is never carried by colour alone. Labels sit next to every object, for example `L2`, `H2`, `0.786`, `SHIFT`.
  - Overlays must stay legible on MT5's default black chart scheme and on a white chart scheme. Each colour is checked on both.
  - Notification text works with screen readers: no emoji-only meanings, no ASCII art.
  - Weekly report HTML (v1.1) meets **WCAG 2.2 AA**: contrast ≥ 4.5:1, semantic headings and tables, and a plain-text alternative part.
- **Input methods and devices:** MT5 desktop on Windows/VPS for the overlay. MT5 mobile on iOS/Android for notifications. Any email client for reports.

## 3. Visual Direction

- **Tone:** professional and quiet, a trader's annotation layer rather than a "signal bot" look.
- **Typography:** MT5 object fonts are limited, so use `Consolas` for the status panel (aligned columns) and `Arial` 8–9 pt for labels.
- **Colour intent (Okabe-Ito):**

| Meaning | Colour | Hex |
|---|---|---|
| Swing highs/lows and structure labels | Grey | `#999999` |
| Long-side structure (L1–H2 legs) | Blue | `#0072B2` |
| Short-side structure | Vermillion | `#D55E00` |
| Golden zone fill (0.71–0.886) | Orange, 20 % opacity | `#E69F00` |
| Fib levels 0 / 1 / 0.5 | Sky blue dashed | `#56B4E9` |
| M15 shift-in-momentum points | Bluish green | `#009E73` |
| Invalidated / rejected marker | Reddish purple | `#CC79A7` |
| TP lines | Bluish green dotted | `#009E73` |
| SL line | Vermillion dotted | `#D55E00` |

- **References:** standard MT5 Fibonacci object conventions, so Giovanni recognises them. No third-party branded assets.

## 4. Design System

- **Components:** MT5 native chart objects only: `OBJ_TREND`, `OBJ_RECTANGLE`, `OBJ_TEXT`, `OBJ_ARROW`, `OBJ_HLINE`, `OBJ_FIBO`. Text panels use `Comment()`. The EA doesn't draw custom bitmaps.
- **Tokens:** colours, font sizes and line styles are defined once in `Adapters/Chart.mqh` (`ChartTheme` struct). A `ChartTheme` input switches between `AUTO`, `DARK_BG` and `LIGHT_BG`. `AUTO` reads `CHART_COLOR_BACKGROUND`.
- **Naming:** every object is prefixed `DRFX_<setup_id>_` so the EA can clean up its own objects without touching the user's drawings.
- **Report email (v1.1):** a single inline-styled HTML template with a plain-text twin, using the same palette for chart thumbnails if any are included later.

## 5. Screen Specs

### S-01 EA inputs dialog
- **Purpose:** configure the EA, normally by loading a preset.
- **Key components:** input groups in this order:
  1. Licence info (read-only display of build ID)
  2. **Risk**
  3. Entry
  4. Exits
  5. Schedule
  6. Filters
  7. Limits and guards
  8. Swings and retracement (labelled *Advanced — change only with Giovanni's sign-off*)
  9. Elliott
  10. Notifications
  11. Debug
- **States:** invalid values make init fail with one MT5 error naming the field and its allowed range.

### S-02 Chart overlay
- **Purpose:** let anyone verify the bot's reading at a glance.
- **Key components:**
  - swing dots
  - `L1 H1 L2 H2` labels
  - impulse legs
  - Fib with the 0, 0.5, 0.71, 0.786, 0.886 and 1 levels
  - shaded Golden zone
  - a retracement grade tag (`SLOW ✓ ratio 1.4 | maxBody 0.9 ATR | swings 2`)
  - M15 shift points (`BoS`, `HL`, `HH`)
  - entry, SL and TP lines
  - an EW verdict tag (`EW: PASS (shadow)`)
- **States:**
  - *Scanning:* swing dots only.
  - *Detected:* Fib and zone appear.
  - *Invalidated:* objects fade to 40 % opacity with a reason tag, and are removed after `KeepInvalidatedBars`.
  - *Closed:* result tag `+2.1R` / `−1.0R`.

### S-03 Status panel
A fixed-width block, for example:
```
DrForex v1.0.0  build u03  licence 41d
EURUSD  Long  AwaitShift  zone ✓ SLOW ✓
Session: OPEN (09:00–11:00 Rome)  News: clear
Risk 1.0%  Pos 1/3  Day −0.4%  Guards OK
```
- **States:** green text when trading is allowed. Amber when it's outside the session or a news block is active. Red when halted, the licence is invalid or the EA is disconnected. Each state also starts with a word (`OK`, `WAIT`, `HALT`), because colour can't be the only signal.

### S-04 Push notification
- **Format:** `[DRFX] <SYMBOL> <EVENT> — <key facts>`, at most 255 characters. Examples:
  - `[DRFX] EURUSD LONG setup detected — Fib 1.0812→1.0921, zone 1.0835–1.0844`
  - `[DRFX] EURUSD LONG opened 1.0852 SL 1.0806 TP 1.0921 (1.0% risk, RR 1.5)`
  - `[DRFX] EURUSD closed TP1 +1.5R`
  - `[DRFX] HALT daily loss guard −3.0% — no new entries until tomorrow`
  - `[DRFX] Licence expires in 14 days — contact Adewoyin for a new build`
- **States:** de-duplicated per setup and event. The heartbeat goes out daily at 08:00 Rome time.

### S-05 Error / licence-blocked
- A red status panel with one actionable sentence: what's wrong and what to do. For example: `HALT: account 1234 not licensed for this build — contact Adewoyin`.

### S-06 Calibration review sheet
- **Purpose:** Giovanni and Simona label quickly.
- **Components:**
  - a CSV template with one row per candidate swing or leg and columns for the labeller's verdict (`agree` / `disagree` / `missing`)
  - numbered screenshots that match the row IDs
- **States:** unlabelled rows are highlighted. The scorer refuses to run if fewer than 30 setups have been labelled.

### S-07 Gate report
- **Purpose:** a go/no-go decision on one page.
- **Components:**
  - header verdict `PASS` / `FAIL`
  - a table of every gate (G1–G3) with threshold, value and status
  - an equity curve image
  - rejection-reason breakdown
  - EW shadow split (results for PASS vs FAIL setups)
  - the backtest settings hash so the run can be reproduced

### S-08 Weekly report email *(v1.1)*
- **Subject:** `DrForex weekly — <alias> — <week>`
- **Body:**
  1. a summary sentence
  2. a KPI table: trades, wins, net R, P&L %, max drawdown
  3. a trade list
  4. top rejection reasons
  5. a note from Claude (narrative tied only to the numbers above)
  6. a disclaimer footer
- **States:** a week with no trades gets a short "no qualifying setups" report that shows the rejection counts.

## 6. Interaction Patterns

- **Validation feedback:** fail fast at init with a single clear message. Values are never silently corrected.
- **Notifications:** no modal alerts (`Alert()` pops up on the VPS, where nobody sees it). Use push plus a log line.
- **Sound:** off by default.
- **Motion:** none. Objects update on bar close only, so the chart doesn't flicker.
- **Destructive operations** (Friday close, guard halt) always produce a notification and a journal row.

## 7. Responsive / Platform Notes

- The overlay must stay readable from M15 up to D1 zoom levels. Labels hide below a minimum pixel distance to avoid clutter.
- The MetaQuotes VPS shows no chart, so S-02 and S-03 are visible only in the user's local terminal, which mirrors the VPS state only after re-migration. Push notifications are therefore the main live surface.
- On MT5 mobile, notifications are the only surface: write them to make sense without the chart.

## 8. Content & Microcopy Guidelines

- Use Giovanni's vocabulary: "Golden zone", "shift in momentum", "two highs and two lows", "TP1".
- Every rejection uses its reason code plus a human phrase. For example, `rr_below_min` becomes "R:R 1.2 below minimum 1.5".
- Prices use the symbol's digits. Percentages have one decimal place. R multiples carry a sign: `+1.5R`.
- Times are labelled with their zone: `09:00 Rome` or `21:00 server`.
- No hype or performance promises. Reports always include: *"Experimental software. Past results do not guarantee future results. You are responsible for your own account."*
