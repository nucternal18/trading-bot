# ADR-0016: Proxmox x86_64 Windows VM, pull-only git clone, SSH-only control

- **Status:** Accepted
- **Date:** 2026-12-06
- **Amends:** [ADR-0012](0012-dev-environment-and-ci.md) (only the dev-environment part; CI, tooling and branching are unchanged)
- **Amended by:** [ADR-0017](0017-ssh-over-tailscale.md). SSH is reachable over Tailscale, not the LAN

## Context
ADR-0012 planned a Windows 11 **ARM** VM in Parallels on the owner's Apple Silicon Mac. The repo would stay on the Mac, and the VM would see it through a Parallels shared folder plus symlinks. That raised OQ5: is MT5 reliable under x64 emulation?

Instead, the owner set up a Windows VM on their own **Proxmox server (x86_64)**. They installed git, `gh`, Claude Desktop, Claude Code and MT5 in it, and cloned the repo to `C:\devprojects\trading-bot`. There's no shared folder between the Mac and the VM.

## Decision
1. **Host:** the dev compile/backtest VM runs on Proxmox, on x86_64. MT5 runs natively, with no emulation.
2. **Single place for editing:** code is written only on the Mac. The VM clone is a **pull-only mirror**: push is disabled (`remote.origin.pushurl` set to an invalid value), and pulls are fast-forward only. Code reaches the VM through GitHub (Mac `git push` → VM `git pull --ff-only`).
3. **Linking:** local NTFS **directory junctions** from `C:\MT5\DrForex-Dev\MQL5\{Experts,Include,Scripts,Presets}\DrForex` to the clone's `mql5\` folders. This replaces the symlinks to a network share.
4. **Control:** Claude Code on the Mac drives the VM **only over SSH** (`drfx-vm`, key-only, firewall limited to the Mac's LAN IP). Claude Code in the VM isn't used for this project.

## Alternatives Considered
- **Parallels ARM VM on the Mac (original ADR-0012 plan):** emulation risk (OQ5), and it uses Mac RAM and CPU during long backtests.
- **Clone the repo inside `MQL5\`:** MT5 writes logs, caches and `.ex5` files there, which would clutter git status.
- **Robocopy from the clone before each compile:** works, but it's an extra step that's easy to forget. Kept as a fallback if junctions cause trouble.
- **Push from the Mac straight to the VM clone over SSH (`receive.denyCurrentBranch=updateInstead`):** avoids pushing work in progress to GitHub, but git-over-SSH to Windows with PowerShell as the default shell is fragile. Deferred.
- **Mac Claude remote-controlling Claude in the VM:** two sessions with separate context, and Anthropic credentials stored next to broker logins. Rejected by the owner in favour of SSH only.

## Consequences
- ✅ No x64 emulation. The ARM part of OQ5 goes away; only tester reliability and determinism on this VM remain to check.
- ✅ Backtests don't use the Mac's resources and can run while the Mac sleeps.
- ✅ The VM clone can't drift from the Mac, because local edits block the next pull.
- ❌ Every compile in the VM needs a commit that's been pushed to GitHub. Work-in-progress commits go to feature branches.
- ❌ The VM sits on the home LAN rather than a host-only network, so SSH exposure relies on the Windows firewall rule and key-only auth.
- ❌ Unverified: whether a tester launched over a non-interactive SSH session works. The fallback is a Scheduled Task triggered over SSH (setup guide §7b).
- Follow-ups: T-002 adds `.gitattributes` (line endings and encoding for `*.mq5`/`*.mqh`) and ignores `*.ex5`. The VM's GitHub credential should be limited to read-only.
