# Changelog
All notable changes to this project will be documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]
### Added
- Initial project planning documents: discovery notes, strategy source notes, PRD, TRD, architecture, data schema, app flow, UI/UX brief, ADRs 0001–0015, implementation plan, roadmap and README.
- T-001 setup guide for the Proxmox Windows VM, and ADR-0016 (pull-only VM clone, SSH-only control).
- T-002 repo layout: `mql5/` folder skeleton, `tests/mql5/fixtures/`, `tester/`, `schemas/journal_row.v1.json` (56-column journal contract), `config/licence.example.json` and `.gitattributes`.
- `docs/env.md`: verified dev environment and tester determinism results (T-001, closes OQ5).
- T-004 `tools/` Python project (uv, Python 3.12, ruff, strict mypy, pytest): `drfx_tools.journal` with a pydantic `JournalRow` generated from the schema (plus a test that fails if it's out of date), and a strict CSV reader that validates every row against the full schema.
