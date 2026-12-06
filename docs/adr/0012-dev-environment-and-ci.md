# ADR-0012: Dev environment (Mac + local Windows VM) and CI

- **Status:** Accepted, amended by [ADR-0016](0016-proxmox-vm-git-sync-ssh-only.md) (the VM is on Proxmox x86_64, not a local ARM VM; the repo reaches it through a pull-only git clone, not a shared folder)
- **Date:** 2026-12-03

## Context
Sole developer on macOS. MetaEditor and the Strategy Tester are Windows-native.

## Decision
- Edit on Mac (Claude Code); compile and backtest in a **locally hosted Windows VM**, with the repo's `mql5/` folder linked into the terminal data folder.
- Strategy logic in terminal-independent Core classes; custom MQL5 unit-test runner script.
- Offline tooling (gates, calibration, v1.1 reports) in **Python managed with uv**.
- GitHub Actions: Windows runner compiles the EA (headless MetaEditor — spike first), Ubuntu runner runs pytest + secret scan; release workflow builds licensed `.ex5` per user.
- Branching: `main` ← `staging` ← feature branches.

## Alternatives Considered
- **Cloud Windows VM:** pay-per-use; rejected in favour of local VM.
- **MT5 macOS Wine wrapper:** unreliable for heavy tester runs.

## Consequences
- ✅ No recurring cloud cost; full control.
- ❌ On Apple Silicon, Windows ARM + x64 emulation must be verified (OQ5); CI compile feasibility unverified (OQ4).
