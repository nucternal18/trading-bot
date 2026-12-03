# ADR-0003: Swing detection = fractal + ATR minimum size

- **Status:** Accepted
- **Date:** 2026-12-03

## Context
Every rule (trend, Fib anchors, momentum shift, SL) depends on swing highs/lows. The team chose "structure" (whole candle, wicks included) over Giovanni's body/colour-change reading for v1. A deterministic, non-repainting definition is required.

## Decision
A swing high is a bar whose high exceeds the highs of N bars on each side **and** whose move from the previous opposite swing is ≥ k×ATR(14) (mirror for lows). Defaults: N=2 (H4, M15); k=1.0 (H4), 0.5 (M15). Calibrated against Giovanni's markings to ≥ 90 % agreement before anything is built on top (gate G1).

## Alternatives Considered
- **Plain fractal:** too noisy across pairs with different volatility.
- **ZigZag deviation:** last leg repaints — dangerous live.
- **Body/colour-change (Giovanni's manual method):** deferred by team decision; candidate for v2.

## Consequences
- ✅ Deterministic, volatility-adaptive, tester/live identical.
- ❌ Swings confirm N bars late; may diverge from Giovanni's discretionary reading → handled by calibration.
