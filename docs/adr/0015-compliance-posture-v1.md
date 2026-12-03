# ADR-0015: Compliance posture for v1 (UK & Italy)

- **Status:** Accepted
- **Date:** 2026-12-03

## Context
Users are in the UK and Italy. Selling trading software can trigger financial-promotion rules; signals, copy trading or managing others' accounts are regulated activities. *(Not legal advice.)*

## Decision
v1 is free; each user runs the EA on their own account and signs an acknowledgement; no one trades another's account; no public performance claims; reports carry disclaimers. A FCA (UK) + CONSOB (Italy) legal review is a **hard gate** before any paid offering (Phase 3).

## Alternatives Considered
- **Charge trusted users now:** creates regulatory exposure before review.

## Consequences
- ✅ Minimal regulatory exposure during validation.
- ❌ No revenue until Phase 3 and legal costs before it.
