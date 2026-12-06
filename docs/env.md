# Dev environment record

Template: [T-001 guide §9](setup/windows-vm-mt5.md#9-record-results-in-docsenvmd). Last verified: **2026-12-06**, by Claude over SSH from the Mac.

IP addresses, usernames and account numbers are deliberately left out. They live only in the Mac's `~/.ssh/config` and in MT5.

## VM and terminal

| Item | Value |
|---|---|
| Hypervisor | Proxmox VE on the owner's server (x86_64). *PVE version, VMID and storage type still to fill in (owner)* |
| VM | 4 vCPU, 15 GB RAM, 158 GB disk (as reported by MT5) |
| CPU type | ⚠️ **Proxmox default** (Windows reports "QEMU Virtual CPU version 2.5+"). The guide recommends `host` (§1). Change it, then re-run the timing baseline below |
| Guest | Windows 11, build 26200, x64. Timezone GMT+0 |
| MT5 build | **6380** (`terminal64.exe` 5.0.0.6380) |
| Install path | `C:\MT5\DrForex-Dev` (portable). The original installer copy is still in `C:\Program Files\MetaTrader 5`; uninstall it once you're happy |
| Repo clone | `C:\devprojects\trading-bot`: pull-only (push disabled), fast-forward only, `core.autocrlf=false` |
| Repo link method | NTFS junctions: `MQL5\{Experts,Include,Scripts}\DrForex` and `MQL5\Presets\DrForex` → clone `mql5\…` |
| SSH | `drfx-vm`, key-only (only `publickey` is offered), **over Tailscale only**. Firewall limited to the Mac's Tailscale IP. Port 22 isn't reachable on the LAN (checked) |
| Tester launch method | **Directly over SSH** (`Start-Process -Wait terminal64.exe /portable /config:…`). No Scheduled Task needed |
| Compile | `MetaEditor64.exe /portable /compile: /log:` over SSH. The log is UTF-16 and reports `cpu='X64 Regular'`. UTF-8/LF sources work |

## Broker

| Item | Value |
|---|---|
| Broker server (demo) | **MetaQuotes-Demo**, the default demo MT5 creates on first launch. ⚠️ **Not Ultima Markets yet:** no Ultima login was found in any terminal log (T-007 still open) |
| EURUSD symbol name | `EURUSD` (MetaQuotes-Demo, no suffix). *Ultima: to check* |
| Real-tick history starts | *Ultima: to check (OQ2).* MetaQuotes-Demo ticks were downloaded for 2024–2026 (`Bases` = 762 MB) |
| Server timezone observed | MetaQuotes-Demo ≈ **GMT+2** in December (server login time vs VM GMT+0). *Ultima and FTMO: to check (OQ2/OQ3, A5)* |

## Tester reliability (closes OQ5)

Sample EA `Examples\Moving Average`, EURUSD H1, 2024-01-01 → 2024-12-31, `Model=4` (every tick, real ticks), MetaQuotes-Demo data. Run from `C:\MT5\smoke-3x.ps1`.

| Run | Wall time | Ticks | Deals | Simulated log lines | SHA-256 (first 16) | Final balance |
|---|---|---|---|---|---|---|
| 1 | 14 s | 20,364,690 | 664 | 2,656 | `721A287230700955` | 9438.51 USD |
| 2 | 14 s | 20,364,690 | 664 | 2,656 | `721A287230700955` | 9438.51 USD |
| 3 | 14 s | 20,364,690 | 664 | 2,656 | `721A287230700955` | 9438.51 USD |

- **Determinism (NFR-001): pass.** The fingerprint covers every simulated-time line in the tester agent log (all orders and deals, in order), so the runs were identical event for event, not just in their totals.
- **Speed baseline (NFR-002):** about 6.6 s of test time per year of EURUSD H1 real ticks (14 s wall time including terminal start), measured on the default CPU type.
- **Optimisation:** 30 passes (`MovingPeriod` 6–60 × `MovingShift` 0/3/6) across 4 local agents in 48 s, with no errors.
- **Launching over SSH:** works. The earlier concern (guide §7b) didn't materialise.

## Known issues

1. **`Report=` in a `/config` run saves no file on build 6380.** We tried an absolute path, a relative path, a bare name, `.htm` explicitly, UTF-16 and ANSI config files, and running in the interactive RDP session through a Scheduled Task. The test always completes and nothing is written, with no error logged. Others report the same on recent builds ([forum](https://www.mql5.com/en/forum/499821), [forum](https://www.mql5.com/en/forum/479760)). **Consequence:** the gate evaluator (T-051) can't rely on the HTML report. It should use EA-written output instead (the journal CSV plus an `OnTester()` summary file) and the tester agent log. Tracked as OQ11.
2. Earlier test launches without `/portable` left two terminal data folders under `%APPDATA%\MetaQuotes\Terminal`. They're harmless, but always launch with `/portable`.
3. MT5 6380 starts a local MCP server on `127.0.0.1:22346`. It's bound to localhost only; noted for awareness.
