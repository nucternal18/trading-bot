# ADR-0010: Observability — chart overlay, push, journal CSV, logs

- **Status:** Accepted
- **Date:** 2026-12-03

## Context
Unattended operation for non-developers, plus calibration with Giovanni, requires visibility of every decision.

## Decision
All four: on-chart overlay of the bot's reading; MT5 push notifications with per-event toggles and a daily heartbeat; a versioned journal CSV including rejected/invalidated setups with reason codes (same format in tester and live); structured logs. Journals shared manually in v1.

## Alternatives Considered
- **Central dashboard now:** requires a backend — Phase 3.

## Consequences
- ✅ "Why didn't it trade?" answerable from the journal; calibration possible.
- ❌ Manual sharing friction until v1.1.
