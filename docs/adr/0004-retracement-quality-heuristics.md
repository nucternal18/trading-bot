# ADR-0004: Measurable "slow vs fast" retracement

- **Status:** Accepted
- **Date:** 2026-12-03

## Context
Giovanni requires a deep, slow (corrective) retracement into the Golden zone; an impulsive drop ("impulse-impulse") is not traded. A human judges this by eye.

## Decision
Grade a retracement SLOW only if all hold (inputs): (a) retracement duration ÷ impulse duration (H4 bars) ≥ 1.0; (b) no retracement H4 candle body > 1.5×ATR(14); (c) ≥ 1 M15 counter-swing. Calibrate on ~30 Giovanni-labelled examples to ≥ 90 % agreement.

## Alternatives Considered
- **Speed ratio (distance/bars vs impulse):** largely redundant with (a)+(b).
- **ZigZag/ABC pattern recognition:** closer to Giovanni's zigzag theory but complex and fragile for v1.

## Consequences
- ✅ Explainable, logged per criterion, tunable.
- ❌ Proxy, not identity, for Giovanni's judgement; thresholds risk overfitting → constrained by out-of-sample gate ([ADR-0014](0014-success-gates-oos.md)).
