# ADR-0009: Run on MetaQuotes built-in VPS

- **Status:** Accepted
- **Date:** 2026-12-03

## Context
The EA must run 24/5 (weekend close, guards, exits). Home PCs are unreliable.

## Decision
Each user rents the MetaQuotes VPS from their terminal (~$10–15/month) and migrates the EA.

## Alternatives Considered
- **Self-managed Windows VPS:** more control and file access, more admin per user.
- **Home PC:** unreliable.

## Consequences
- ✅ Low latency to broker, zero admin.
- ❌ No DLLs, no file retrieval (journals not downloadable) → v1.1 pushes data out via email ([ADR-0011](0011-v1-1-email-reporting-pipeline.md)); chart overlay visible only locally.
