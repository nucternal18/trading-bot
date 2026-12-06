# drfx-tools

Offline Python tooling for the DrForex EA ([ADR-0012](../docs/adr/0012-dev-environment-and-ci.md)). Managed with [uv](https://docs.astral.sh/uv/), Python 3.12.

| Package | What it does | Task |
|---|---|---|
| `drfx_tools.journal` | Journal CSV contract: a pydantic model generated from [`schemas/journal_row.v1.json`](../schemas/journal_row.v1.json), and a strict CSV reader | T-004 |
| `gates`, `calibration`, `reports` | Not built yet | T-051, T-015, v1.1 |

## Commands

Run these from `tools/`:

```bash
uv sync                                         # create .venv and install everything
uv run pytest                                   # tests
uv run ruff check . && uv run ruff format --check .
uv run mypy drfx_tools
uv run python -m drfx_tools.journal.codegen     # regenerate models_v1.py after editing the schema
```

## Journal contract

`schemas/journal_row.v1.json` is the single source of truth.
- `drfx_tools/journal/models_v1.py` is **generated** from it. Don't edit it by hand. A test fails if it's out of date with the schema.
- `read_journal_csv()` checks that the header matches the schema's column list exactly, in the same order. Each row is then parsed into `JournalRow` (which converts the types) and validated against the full JSON Schema, including the event-specific rules for OPENED, CLOSED and REJECTED/INVALIDATED. Any failure raises `JournalValidationError` with the line number.
