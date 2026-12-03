# drforex-trading-bot

A MetaTrader 5 Expert Advisor (EA) that automates a simplified version of Giovanni ("Dr Forex")'s method: H4 structural trend → Fibonacci Golden zone → slow retracement → M15 shift in momentum.

**Status:** 🟡 Planning. No code yet. See [ROADMAP.md](ROADMAP.md).

> Experimental software for a small, trusted, non-paying group. Each user runs it on their own account and at their own risk. Past results don't guarantee future results.

## Features (MVP / v1)

- **H4 trend detection:** fractal + ATR swings, and two highs + two lows (L1 → H1 → L2 → H2).
- **Fibonacci on the second push**, wick to wick, with Golden zone 0.71 / 0.786 / 0.886.
- **Slow vs fast retracement grading.** Impulsive pullbacks are skipped.
- **M15 conservative shift-in-momentum entry**: market order (mode A) or limit order (mode B). No entries beyond the 0.5 level.
- **Exits:** SL below Fib 1. TP1 at Fib 0, with optional partial close to TP2 or TP3.
- **Risk:** 1 % per trade, R:R ≥ 1.5, max 1 position per symbol and 3 in total, −3 % daily and −8 % overall loss guards.
- **Schedule:** London/NY windows (09–11 and 14–16 Rome time), Tuesday to Friday, closed before the weekend, high-impact news avoided.
- **Elliott Wave** five-rule verdicts logged in **shadow mode**.
- **Visibility:** chart overlay, MT5 push notifications, reason-coded journal CSV.
- **Access control:** builds locked to whitelisted accounts, with an expiry date.
- *v1.1:* weekly per-account email reports.

## Tech Stack

| Area | Choice |
|---|---|
| EA | MQL5 on MetaTrader 5 |
| Runtime | MetaQuotes VPS |
| Offline tooling | Python 3.12 + uv (gate evaluation, calibration, v1.1 reports) |
| CI | GitHub Actions (Windows compile, Ubuntu tests) |
| Reports (v1.1) | MT5 SMTP → Claude scheduled task → Resend |

Rationale: [DECISIONS.md](DECISIONS.md).

## Getting Started

> The repository has no code yet. These steps describe the setup planned in M0 (see the [implementation plan](docs/IMPLEMENTATION_PLAN.md)).

**Prerequisites**
- A Windows 11 VM (or PC) with MetaTrader 5 installed (build pinned in `docs/env.md`)
- Python 3.12 and [uv](https://docs.astral.sh/uv/) for the tools
- An Ultima Markets demo account (reference broker). Optionally an FTMO trial.

**Setup (planned)**
1. Clone the repo on the host machine.
2. Link `mql5/Experts/DrForex`, `mql5/Include/DrForex`, `mql5/Scripts/DrForex` and `mql5/Presets` into the terminal's data folder (*File → Open Data Folder → MQL5*).
3. Copy `config/licence.example.json` to `config/licence.json` (gitignored) and put your demo account number in it.
4. Compile `DrForexEA.mq5` in MetaEditor.
5. `cd tools && uv sync`

**Environment variables:** none in v1. v1.1 reporting will add `RESEND_API_KEY`, mailbox credentials and the account registry as secrets, never committed. A `.env.example` will be added then.

## Scripts (planned)

| Command | Purpose |
|---|---|
| Run `Scripts/DrForex/RunTests` in MT5 | MQL5 unit tests |
| `uv run pytest` (in `tools/`) | Python tests |
| `uv run drfx-gates <tester-report> <journal.csv>` | Gate report (PASS/FAIL) |
| `uv run drfx-calibrate <bot-export.csv> <labels.csv>` | Fidelity score against Giovanni's labels |

## Project Structure

See [ARCHITECTURE.md §3](ARCHITECTURE.md#3-directory-structure). In short: `mql5/` (EA source in the MT5 layout), `tests/mql5/`, `tester/`, `tools/` (Python), `schemas/`, `docs/`.

## Documentation

| Document | Purpose |
|---|---|
| [docs/discovery-notes.md](docs/discovery-notes.md) | What was agreed, assumptions, open questions |
| [docs/strategy-source-notes.md](docs/strategy-source-notes.md) | Giovanni's rules, quoted from lesson transcripts |
| [docs/PRD.md](docs/PRD.md) | What and why: requirements FR/NFR, success metrics |
| [docs/TRD.md](docs/TRD.md) | How: stack, components, security, testing, deployment |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Structure: diagrams, trust boundaries, failure modes |
| [docs/BACKEND_SCHEMA.md](docs/BACKEND_SCHEMA.md) | Data shapes: journal contract, config, state |
| [docs/APP_FLOW.md](docs/APP_FLOW.md) | Setup lifecycle, licence, recovery, release flows |
| [docs/UI_UX_BRIEF.md](docs/UI_UX_BRIEF.md) | Chart overlay, notifications, reports |
| [DECISIONS.md](DECISIONS.md) | ADR index ([docs/adr/](docs/adr/)) |
| [docs/IMPLEMENTATION_PLAN.md](docs/IMPLEMENTATION_PLAN.md) | Tasks, critical path, gates, traceability |
| [ROADMAP.md](ROADMAP.md) | Milestones and estimated dates |
| [CHANGELOG.md](CHANGELOG.md) | Release history |

## Contributing

Single developer for now. Branches: feature branch → `staging` → `main`. Strategy-affecting changes need a gate report before merging to `main`. Commits follow Conventional Commits.

## License

Proprietary. All rights reserved. Not for redistribution. The strategy belongs to Giovanni ("Dr Forex"). Licence terms between the owner and Giovanni: see Open Question OQ10 in [discovery-notes](docs/discovery-notes.md#open-questions).
