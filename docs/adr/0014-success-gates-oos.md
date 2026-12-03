# ADR-0014: Success gates and out-of-sample methodology

- **Status:** Accepted
- **Date:** 2026-12-03

## Context
Without pre-agreed thresholds, results can be rationalised after the fact; tuning many inputs invites overfitting.

## Decision
Gates fixed before testing: fidelity ≥ 90 %; ≥ 100 trades (2020–2026 real ticks); tune on 2020–2023 only; unchanged validation on 2024–2026 must show PF ≥ 1.3, expectancy ≥ +0.2 R after costs, max DD ≤ 10 % at 1 % risk, ≥ +1.5 %/month. Then 4-week demo forward test → 0.25 % live → full risk → FTMO. Win rate monitored only. A failed gate yields a documented no-go, not a moved goalpost.

## Alternatives Considered
- **Full-period optimisation:** overfits.
- **Walk-forward rolling windows:** more robust but more effort; candidate for v1.1 if data is thin.

## Consequences
- ✅ Objective go/no-go; protects trusted users' money.
- ❌ Few setups per year may make ≥ 100 trades hard on one symbol (OQ7) → may need pooled symbols.
