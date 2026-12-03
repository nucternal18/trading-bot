# ADR-0011: v1.1 reporting via EA email → Claude scheduled task → Resend

- **Status:** Accepted
- **Date:** 2026-12-03

## Context
Users want per-account weekly reports. Journals on the MetaQuotes VPS can't be retrieved, so data must be pushed out by the EA.

## Decision
EA sends journal rows (fenced, checksummed, account-tagged) via MT5 `SendMail` to a dedicated mailbox. A weekly Claude scheduled cloud task parses and validates them, **computes all statistics in code**, writes narrative only around those numbers, and sends each person only their own account's report via **Resend**; owner and Giovanni get a combined report.

## Alternatives Considered
- **Ingestion API (WebRequest → FastAPI/Postgres):** robust, but a full service — planned for Phase 3 together with the licence server.
- **Manual CSV exports:** status quo for v1.

## Consequences
- ✅ No backend; fast to ship.
- ❌ Email is a loose transport (SMTP setup per terminal, spam filtering, size limits — OQ6); mitigated by checksums and schema validation. Account→email registry is PII → secret storage.
