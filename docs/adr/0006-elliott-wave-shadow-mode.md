# ADR-0006: Elliott Wave in shadow mode for v1

- **Status:** Accepted
- **Date:** 2026-12-03

## Context
Giovanni uses Elliott Wave first, as a context filter that overrides the setup ("on 10 setups … two go well"). The 5 hard rules are codable, but wave labelling depends on an "extension" tool and market-maker cycle not covered in available material, and the setup's retracement appears to map to wave 4 (often violating the "wave 4 never enters wave-1 territory" rule) — see OQ1.

## Decision
Build an H4 wave module that labels swings and evaluates the 5 rules, logging a verdict per setup **without blocking trades**. An `ElliottEnforce` input (default false) enables filtering in v1.1 if backtests and Giovanni's review support it.

## Alternatives Considered
- **Omit:** loses the evidence-gathering opportunity.
- **Enforce in v1:** blocks v1 on unresolved theory questions.

## Consequences
- ✅ v1 ships; filter value becomes measurable (EW PASS vs FAIL expectancy).
- ❌ v1 trades include setups Giovanni would skip → may depress v1 results; acknowledged in gate interpretation.
