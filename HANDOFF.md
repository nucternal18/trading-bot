# Session Handoff

**Last updated:** 2026-12-06
**Read this first in a new session.** Then read [docs/discovery-notes.md](docs/discovery-notes.md) and [docs/IMPLEMENTATION_PLAN.md](docs/IMPLEMENTATION_PLAN.md).

## 1. Where we are

**Phase: planning complete → starting M0 (Foundations). No application code exists yet.**

| Done | Detail |
|---|---|
| Discovery interview | 18 decisions resolved with the owner (Adewoyin). Results in [docs/discovery-notes.md](docs/discovery-notes.md) |
| Strategy extraction | Giovanni's rules quoted from the lesson transcripts in [docs/strategy-source-notes.md](docs/strategy-source-notes.md) |
| Planning docs | PRD, TRD, ARCHITECTURE, BACKEND_SCHEMA, APP_FLOW, UI_UX_BRIEF, 15 ADRs, IMPLEMENTATION_PLAN, ROADMAP, README, CHANGELOG. Committed in `750cbe9` |
| T-001 guide | [docs/setup/windows-vm-mt5.md](docs/setup/windows-vm-mt5.md). Rewritten 2026-12-06 for the Proxmox VM ([ADR-0016](docs/adr/0016-proxmox-vm-git-sync-ssh-only.md)) |
| T-002 | Repo layout, `schemas/journal_row.v1.json`, `config/licence.example.json`, `.gitattributes` (2026-12-06). Schema checked with `jsonschema` against valid and invalid sample rows. See the draft decisions in §3 |
| Repo | `main` only, pushed to `origin` = `github.com/nucternal18/trading-bot`. The owner renamed the README title to `trading-bot` in `4dfe132`. The local folder is still `drforex-trading-bot` |

**In progress:** T-001. **The plan changed on 2026-12-06 ([ADR-0016](docs/adr/0016-proxmox-vm-git-sync-ssh-only.md)):** the VM runs on the owner's **Proxmox server (x86_64)**, not Parallels on the Mac.

What the owner has done so far in the VM:
- installed git and `gh`, and cloned the repo to `C:\devprojects\trading-bot`
- installed Claude Desktop and Claude Code (not used for this project)
- installed MT5. The installer used its default folder; the owner moved only the `.lnk` shortcuts into `C:\MT5\DrForex-Dev`, so guide §2a (copying the real install folder) is still to do
- **Update 2026-12-06 (later):** §2a, §3 and §4 are done, and §5 step 1 passes. Details under "T-001 progress" below.
- ~~**SSH isn't set up yet:** `ssh drfx-vm` doesn't resolve on the Mac.~~ The owner's first attempt, `Add-WindowsCapability`, failed with `Class not registered`, most likely because it ran in PowerShell 7 or without elevation. Guide §4b now says to use Windows PowerShell 5.1 as Administrator, with DISM or Settings as fallbacks.
- **SSH goes over Tailscale only ([ADR-0017](docs/adr/0017-ssh-over-tailscale.md), 2026-12-06):** the owner was uneasy about SSH on the LAN.

### T-001 progress (2026-12-06)
| Step | Status |
|---|---|
| §2a MT5 portable in `C:\MT5\DrForex-Dev` | ✅ Copied. The original is still in `C:\Program Files\MetaTrader 5`; uninstall it after §7 |
| §3 pull-only clone + junctions | ✅ Push disabled, fast-forward only, `core.autocrlf=false`. The clone was re-checked out with LF (Git for Windows defaults to `autocrlf=true` system-wide). Four junctions point into `C:\devprojects\trading-bot\mql5` |
| §4 SSH over Tailscale | ✅ Key-only (only `publickey` is offered). The firewall rule allows only the Mac's Tailscale IP. Port 22 times out on the VM's LAN IP and succeeds over Tailscale. `LogLevel` is back to `INFO`. The key passphrase is in the macOS Keychain |
| §5 step 1 compile over SSH | ✅ `0 errors, 0 warnings`, `cpu='X64 Regular'`. UTF-8/LF source also verified |
| §5 step 2 push → pull → compile | ✅ The VM pulled `feat/t002-repo-layout` (`7a2dd4f`). A file compiled through the junction with 0 errors, and its `.ex5` was ignored by git. Push from the VM is refused. **The VM clone is now on `feat/t002-repo-layout`** |
| §6 tick history | ✅ On MetaQuotes-Demo (EURUSD 2024–2026, `Bases` 762 MB). ⏳ **Ultima isn't logged in.** The owner thought it was, but every terminal log shows only `MetaQuotes-Demo`. Ultima facts (OQ2) are still open |
| §7 3× determinism + optimisation | ✅ **OQ5 closed.** 3 identical runs (664 deals, hash `721A287230700955`, 9438.51 USD), about 14 s each. 30-pass optimisation on 4 agents in 48 s. The tester launches over SSH, so no Scheduled Task. ⚠️ `Report=` saves no file on build 6380 (new **OQ11**) |
| §8 snapshot | ⏳ Owner. First switch the Proxmox CPU type to `host` (Windows reports "QEMU Virtual CPU 2.5+"), and let Claude re-run `C:\MT5\smoke-3x.ps1` as the new baseline |
| §9 `docs/env.md` | ✅ Written. Proxmox version, VMID and storage still to fill in (owner) |

## 2. Next actions (in order)

1. **Owner:** follow the guide from §1 (check the Proxmox VM settings, especially CPU type `host`) through §4: the MT5 portable install, the pull-only clone plus junctions, and SSH reachable as `ssh drfx-vm`.
2. **Claude:** once `ssh drfx-vm "hostname"` works, take over §5 (remote compile, then push → pull → compile end to end) and §7 (the 3× determinism backtest from the Mac). Then fill in `docs/env.md` (§9 template) and close OQ5. Watch for the unverified risk in §7b: a tester launched over SSH may not run, and the fallback is a Scheduled Task.
3. ~~**Claude:** T-002~~ done. `tools/` and `.github/workflows/` are left to T-004 and T-005.
4. **Claude:** T-003 (MQL5 assertion library + `RunTests.mq5`). T-004 is done (2026-12-06) on `feat/t004-python-tools`: 29 tests, ruff and strict mypy clean. Run `cd tools && uv sync && uv run pytest`.
5. **Owner, in parallel:** T-007 (Ultima Markets demo + FTMO free trial; record server timezone, symbol suffixes, how far back tick history goes) and T-056 (book Giovanni's Elliott Wave session).
6. **Branches:** `staging` was recreated from `main` on 2026-12-06 and pushed. The work is stacked: `staging` ← `docs/t001-proxmox-vm` ← `feat/t002-repo-layout`. The owner decides when to push and merge.

## 3. Key context a new session won't know

- **People:**
  - **Adewoyin** is the user: owner and sole developer, about 15 h/week, UK.
  - **Giovanni ("Dr Forex")** is the strategy authority, Italy.
  - **Simona** is Giovanni's student and helps label setups. The "SIMO …" transcript titles refer to her lessons.
  - About 5 trusted users, UK and Italy, using the bot free.
- **Lesson transcripts:** `/Users/nucternal/DevProjects/SpeechtoText/transcripts/<lesson>/english/<lesson>.txt`, translated from Italian. Already read: Golden, last candle, entry level, video1971318102 (shift in momentum), 5 onde di elliot, patterns correttivi. Only skimmed: liq+manip, PSICOLO+MEDIA MOBILE, CONV:DIV+FVG (out of v1 scope).
- **Not in any transcript:** Giovanni's Elliott "extension" tool and the market-maker (W-M) cycle (OQ1).
- **The core v1 rules** are in [discovery-notes §Confirmed](docs/discovery-notes.md#confirmed). The most important points:
  - EA type: pure MQL5, MT5 only.
  - Timeframes: H4 trend, M15 entry.
  - Swings: fractal plus a minimum size in ATR.
  - Trend: L1→H1→L2→H2 structure.
  - Fibonacci: drawn from L2 to H2. The Golden zone (0.71–0.886) must be touched by a candle body.
  - Retracement: graded slow vs fast.
  - Entry: the conservative 2-highs-2-lows shift on M15. Mode A (market) is the default; mode B (limit) is selectable. No entry beyond the 0.5 level.
  - Exits and risk: SL below Fib 1, TP1 at Fib 0, 1% risk per trade.
  - Elliott Wave runs in **shadow mode only**.
- **T-004 notes:**
  - `tools/drfx_tools/journal/models_v1.py` is generated. Regenerate it with `uv run python -m drfx_tools.journal.codegen`; `test_codegen.py` fails if it's out of date.
  - The generator always formats inside `tools/`, because ruff reads its line length from the nearest `pyproject.toml`.
  - `nullableServerTime` in the schema was rewritten as `type: [string, null]` + `pattern`. It means the same thing, but generates a plain field.
  - The fixture `tools/tests/fixtures/journal_v1_example.csv` uses fake values (login `10000001`).
- **Journal schema draft decisions (T-002), to confirm:**
  - The anchor columns are `p1..p4` (LONG: L1,H1,L2,H2; SHORT: H1,L1,H2,L2), following the `STrend` draft in BACKEND_SCHEMA §9, instead of `l1..h2`.
  - `RECOVERED` was added to the event enum, following APP_FLOW §4.2.
  - Times are written as `YYYY-MM-DDTHH:MM:SS` (server time) plus `event_time_utc` ending in `Z`. A null is an empty CSV field.
  - `setup_id` = `<login>-<symbol>-<h2 unix seconds>`.
  - **Gap:** guard trips (daily or overall halt) and restart recovery with no active setup have no row type yet, because `setup_id` is required. Decide this before T-0xx Journal.mqh.
  - **Unverified:** that MetaEditor handles UTF-8 with LF line endings (`.gitattributes`). Check it at T-001 §5. `.ini` and `.set` files are stored as-is until T-050.
- **Assumptions A1–A14** (in discovery-notes) are *unconfirmed*. A1 (body-touch) and A2 (exact M15 sequence) need Giovanni's sign-off (OQ9).
- **Timeline correction:** the interview said "4–5 months to live". After sizing the tasks, that's the optimistic case; nominal is about 8 months. See [ROADMAP.md](ROADMAP.md).

## 4. Environment facts

| Item | Value |
|---|---|
| Host | macOS, Apple M5 (arm64), 10 cores, 24 GB RAM |
| Repo path | `/Users/nucternal/DevProjects/drforex-trading-bot` |
| VM | Windows on the owner's **Proxmox** server, **x86_64** (MT5 runs natively). Resources aren't recorded yet |
| VM repo clone | `C:\devprojects\trading-bot`, a **pull-only** mirror (push disabled, fast-forward only) |
| MT5 path | `C:\MT5\DrForex-Dev` (portable, `/portable` flag). The repo's `mql5/` folders are junctioned in |
| Planned SSH alias | `drfx-vm` (key `~/.ssh/drfx_vm`, key-only, **over Tailscale only**, firewall limited to the Mac's Tailscale IP, Tailscale access rule Mac → VM:22) |
| Reference broker | Ultima Markets (demo only on the dev VM) |
| Prop firm | FTMO |

## 5. Working agreements

- **The Mac is the only place code is written** (agreed 2026-12-06). The VM clone only pulls, compiles and backtests. Code reaches the VM as Mac → `git push` → VM `git pull --ff-only`, so compiling in the VM needs a pushed commit on a feature branch.
- **SSH is the only way Claude works with the VM** (owner's decision, 2026-12-06). Claude Code is installed in the VM but isn't used for this project (guide §10).
- **Commit only when the owner asks.** Use Conventional Commits and end commit messages with the attribution line the harness provides.
- **Discovery rules still apply:** no invented facts. Anything unconfirmed goes under Assumptions or Open Questions in the relevant doc.
- **New decisions go in a new ADR** under `docs/adr/` (next number: **0018**) plus a row in [DECISIONS.md](DECISIONS.md).
- **Keep requirement IDs traceable:** a new task references FR-/NFR- IDs, and the traceability matrix in the implementation plan gets updated.
- **Only demo credentials on the dev VM.** Licence whitelists and account numbers are never committed.

## 6. Open questions (blocking status)

| OQ | Topic | Blocks |
|---|---|---|
| OQ1 | Elliott extension tool, market-maker cycle, wave degree | M5 / v1.1 enforcement (not v1) |
| OQ2 | Ultima Markets: regulator, tick depth, server timezone, suffixes | T-032, T-050 |
| OQ3 | FTMO EA rules, how daily loss is calculated | T-061 |
| OQ4 | Headless MetaEditor compile in GitHub Actions | T-005/T-006 |
| ~~OQ5~~ | ~~Strategy Tester reliability~~: resolved 2026-12-06, see `docs/env.md` | — |
| OQ11 | Tester `Report=` file not saved in `/config` runs (build 6380) | T-050/T-051 evaluator design |
| OQ6 | `SendMail` from the MetaQuotes VPS | v1.1 |
| OQ7 | At least 100 EURUSD trades between 2020 and 2026? | T-055 |
| OQ8 | Is "Simo" in the meeting notes Simona? | — |
| OQ9 | Giovanni's sign-off on A1/A2 | T-027 |
| OQ10 | IP/licensing agreement with Giovanni | Phase 3 |

## 7. Uncommitted changes

None. Pushed to `origin` on 2026-12-06: `staging` (= `main`), `docs/t001-proxmox-vm` (ADR-0016) and `feat/t002-repo-layout` (T-002, ADR-0017, T-001 progress; it's stacked on the docs branch). No PRs have been opened yet.
