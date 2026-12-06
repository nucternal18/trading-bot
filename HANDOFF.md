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
| T-001 guide | [docs/setup/windows-vm-mt5.md](docs/setup/windows-vm-mt5.md). Rewritten 2026-12-06 for the Proxmox VM ([ADR-0016](docs/adr/0016-proxmox-vm-git-sync-ssh-only.md)); **not committed yet** |
| Repo | `main` only, pushed to `origin` = `github.com/nucternal18/trading-bot`. The owner renamed the README title to `trading-bot` in `4dfe132`. The local folder is still `drforex-trading-bot` |

**In progress:** T-001. **The plan changed on 2026-12-06 ([ADR-0016](docs/adr/0016-proxmox-vm-git-sync-ssh-only.md)):** the VM runs on the owner's **Proxmox server (x86_64)**, not Parallels on the Mac.

What the owner has done so far in the VM:
- installed git and `gh`, and cloned the repo to `C:\devprojects\trading-bot`
- installed Claude Desktop and Claude Code (not used for this project)
- installed MT5. The installer used its default folder; the owner moved only the `.lnk` shortcuts into `C:\MT5\DrForex-Dev`, so guide §2a (copying the real install folder) is still to do
- **SSH isn't set up yet:** `ssh drfx-vm` doesn't resolve on the Mac.

## 2. Next actions (in order)

1. **Owner:** follow the guide from §1 (check the Proxmox VM settings, especially CPU type `host`) through §4: the MT5 portable install, the pull-only clone plus junctions, and SSH reachable as `ssh drfx-vm`.
2. **Claude:** once `ssh drfx-vm "hostname"` works, take over §5 (remote compile, then push → pull → compile end to end) and §7 (the 3× determinism backtest from the Mac). Then fill in `docs/env.md` (§9 template) and close OQ5. Watch for the unverified risk in §7b: a tester launched over SSH may not run, and the fallback is a Scheduled Task.
3. **Claude:** T-002. Create the repo layout from [ARCHITECTURE.md §3](ARCHITECTURE.md#3-directory-structure), `schemas/journal_row.v1.json` (fields per [BACKEND_SCHEMA §2.6](docs/BACKEND_SCHEMA.md)) and `config/licence.example.json`. Following ADR-0016, also add a `.gitattributes` (line endings and encoding for `*.mq5`/`*.mqh`) and make `.gitignore` cover `*.ex5`.
4. **Claude:** T-003 (MQL5 assertion library + `RunTests.mq5`) and T-004 (Python `tools/` with uv).
5. **Owner, in parallel:** T-007 (Ultima Markets demo + FTMO free trial; record server timezone, symbol suffixes, how far back tick history goes) and T-056 (book Giovanni's Elliott Wave session).
6. **Before any feature work:** recreate a `staging` branch from `main`. The planned flow is feature branch → `staging` → `main`.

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
| Planned SSH alias | `drfx-vm` (key `~/.ssh/drfx_vm`, key-only, firewall limited to the Mac's LAN IP) |
| Reference broker | Ultima Markets (demo only on the dev VM) |
| Prop firm | FTMO |

## 5. Working agreements

- **The Mac is the only place code is written** (agreed 2026-12-06). The VM clone only pulls, compiles and backtests. Code reaches the VM as Mac → `git push` → VM `git pull --ff-only`, so compiling in the VM needs a pushed commit on a feature branch.
- **SSH is the only way Claude works with the VM** (owner's decision, 2026-12-06). Claude Code is installed in the VM but isn't used for this project (guide §10).
- **Commit only when the owner asks.** Use Conventional Commits and end commit messages with the attribution line the harness provides.
- **Discovery rules still apply:** no invented facts. Anything unconfirmed goes under Assumptions or Open Questions in the relevant doc.
- **New decisions go in a new ADR** under `docs/adr/` (next number: **0017**) plus a row in [DECISIONS.md](DECISIONS.md).
- **Keep requirement IDs traceable:** a new task references FR-/NFR- IDs, and the traceability matrix in the implementation plan gets updated.
- **Only demo credentials on the dev VM.** Licence whitelists and account numbers are never committed.

## 6. Open questions (blocking status)

| OQ | Topic | Blocks |
|---|---|---|
| OQ1 | Elliott extension tool, market-maker cycle, wave degree | M5 / v1.1 enforcement (not v1) |
| OQ2 | Ultima Markets: regulator, tick depth, server timezone, suffixes | T-032, T-050 |
| OQ3 | FTMO EA rules, how daily loss is calculated | T-061 |
| OQ4 | Headless MetaEditor compile in GitHub Actions | T-005/T-006 |
| OQ5 | MT5 Strategy Tester reliability and determinism on the Proxmox VM, including when launched over SSH (the ARM concern no longer applies) | **T-001 (now)** |
| OQ6 | `SendMail` from the MetaQuotes VPS | v1.1 |
| OQ7 | At least 100 EURUSD trades between 2020 and 2026? | T-055 |
| OQ8 | Is "Simo" in the meeting notes Simona? | — |
| OQ9 | Giovanni's sign-off on A1/A2 | T-027 |
| OQ10 | IP/licensing agreement with Giovanni | Phase 3 |

## 7. Uncommitted changes

Not committed yet (2026-12-06): the T-001 guide rewrite, the new `docs/adr/0016-proxmox-vm-git-sync-ssh-only.md`, and updates to DECISIONS.md, ADR-0012, discovery-notes (A10, OQ5), TRD, IMPLEMENTATION_PLAN (T-001, R7), ARCHITECTURE and this handoff. Waiting for the owner to say to commit.
