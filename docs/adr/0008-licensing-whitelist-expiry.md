# ADR-0008: Licensing via compiled account whitelist + expiry

- **Status:** Accepted
- **Date:** 2026-12-03

## Context
~5 trusted users now, paying customers later. The EA must not leak before launch, but a licence server is premature.

## Decision
Each release build compiles a generated `Licence.mqh` (from a GitHub Actions secret) with the user's account number(s), optional server pinning, a build ID and an expiry date. Non-whitelisted or expired → no new entries. Source never distributed.

## Alternatives Considered
- **Unlocked `.ex5`:** trivially shared.
- **Licence server via WebRequest:** instant revocation, but requires a hosted, secured service and fail-open/closed policy — Phase 3.
- **MQL5 Market:** built-in licensing; requires publishing — Phase 3 option.

## Consequences
- ✅ No infrastructure; leaks attributable via build ID.
- ❌ Rebuild per change; determined decompilation not prevented (acceptable for a free trusted group).
