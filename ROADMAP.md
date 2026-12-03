# Roadmap — drforex-trading-bot

Detail lives in [docs/IMPLEMENTATION_PLAN.md](docs/IMPLEMENTATION_PLAN.md). **All dates are estimates.** They assume work starts 2026-12-07 at about 15 hours a week, with one developer and Claude Code.

## Now / Next / Later

| Now (M0–M2) | Next (M3–M6) | Later (M7, v1.1, Phase 3) |
|---|---|---|
| Windows VM, repo, test runner, CI spike | Risk sizing, orders, sessions, guards, news filter | Owner live at 0.25 % risk, then rollout to ~5 users |
| Broker accounts (Ultima Markets demo, FTMO trial) | Journal, notifications, licence, restart recovery | Weekly per-account reports (email → Claude → Resend) |
| Swings, trend, Fib, H4 overlay | EURUSD tuning 2020–23 and OOS validation 2024–26 | Elliott Wave enforcement decision |
| Calibration rounds 1–2 with Giovanni | Elliott shadow module | EURGBP, GBPAUD, EURCAD, AUDUSD (one at a time) |
| Golden zone, retracement grading, M15 momentum shift | 4-week demo forward test | Phase 3: legal review → licence server, ingestion API, paid product |

## Milestones

Effort comes from the task sizes in the implementation plan (S ≈ 3 h, M ≈ 8 h, L ≈ 18 h). The **optimistic** column assumes Claude Code cuts that effort by about 40 %. The **nominal** column assumes no speed-up. Both allow about 2 weeks for the holidays.

| Milestone | Effort (nominal) | Optimistic finish | Nominal finish | Gate |
|---|---|---|---|---|
| M0 Foundations | ~50 h | 2027-01-04 | 2027-01-18 | CI green, broker timezone known |
| M1 Structure engine | ~50 h | 2027-01-18 | 2027-02-15 | Fidelity ≥ 90 % (swings/trend) |
| M2 Setup engine | ~70 h | 2027-02-08 | 2027-03-22 | Fidelity ≥ 90 % (retracements) |
| M3 Risk & execution | ~125 h | 2027-03-15 | 2027-05-24 | Integration checks pass |
| M4 Backtest & tune EURUSD | ~45 h | 2027-03-29 | 2027-06-14 | OOS gate report PASS |
| M5 Elliott shadow | ~30 h | runs during M6 | runs during M6 | Verdict on every setup |
| M6 Demo forward test (4 weeks fixed) | ~25 h | 2027-04-26 | 2027-07-12 | G4 forward-test sign-off |
| M7 Trusted rollout | ~15 h | 2027-05-17 | 2027-08-02 | G5 clean operation |
| v1.1 | ~120 h + per-symbol | 2027 Q3 | 2027 Q4 | Per-symbol gate PASS |
| Phase 3 | — | not scheduled | not scheduled | Legal review first |

> **Correction to the discovery estimate:** during the interview I said small live accounts were about 4–5 months away. Once the tasks are sized, that's the **optimistic** case. The nominal case is about 8 months. The biggest variables are how much time Giovanni has for calibration and how much Claude Code speeds up M3.

## Post-MVP Ideas Backlog

- Extra confirmations, prioritised with Giovanni: correct retracement already exists. The rest are the key/psychological level in the zone, RSI convergence, FVG inside the zone, moving average through the zone, liquidity manipulation into the zone, and the last candle (50 % fill).
- Giovanni's "entry level" (Morning/Evening Star) as entry mode C.
- Swing reading by body and colour change (Giovanni's manual method) as an alternative swing engine.
- Aggressive shift-in-momentum entry as a mode, with a backtest comparison.
- Walk-forward optimisation in place of a single OOS split.
- Italian-language notifications and reports.
- Central dashboard aggregating journals (Phase 3 service).
- Licence server or MQL5 Market distribution (Phase 3).
- Gold (XAUUSD) and other instruments Giovanni follows.
