# ADR-0017: VM SSH reachable only over Tailscale

- **Status:** Accepted
- **Date:** 2026-12-06
- **Amends:** [ADR-0016](0016-proxmox-vm-git-sync-ssh-only.md), decision 4 (control). The rest of ADR-0016 is unchanged

## Context
ADR-0016 lets the Mac reach the VM's Windows OpenSSH over the home LAN, with key-only login and a firewall rule limited to the Mac's LAN IP. The owner was uncomfortable leaving an inbound SSH port open on the LAN. Three options were compared:

- **A. SSH on the LAN:** as ADR-0016.
- **B. Tailscale + SSH:** SSH is reachable only over the WireGuard tailnet.
- **C. Claude Code in the VM driven through Remote Control:** no inbound port at all.

## Decision
Option **B**:
- The Mac and the VM join the owner's tailnet. The tailnet account has MFA.
- A Tailscale access rule lets only the Mac reach the VM on `tcp:22`.
- The Windows firewall rule `OpenSSH-Server-In-TCP` accepts only the Mac's Tailscale IP. This rule is set **before** `sshd` is first started.
- Key-only authentication stays, with password login off.
- No port is opened or forwarded on the LAN or the router.

Claude Code on the Mac remains the only Claude that drives the VM.

## Alternatives Considered
- **A. SSH on the LAN:** an inbound port on the LAN, and a firewall rule that depends on DHCP-assigned IPs.
- **C. Remote Control of Claude Code in the VM:** no inbound port, but two sessions with separate context. Messages between sessions aren't reliable enough for automated gate runs, and reports and journals can't reach the Mac while the VM clone is pull-only. Control of the VM would also depend on the security of the Anthropic account.
- **Tailscale SSH (Tailscale's own SSH server):** would remove Windows OpenSSH entirely, but as far as we know it doesn't support Windows as a server. *Unverified; re-check if Tailscale adds support.*

## Consequences
- ✅ Nothing listens on the LAN. Reaching SSH needs tailnet membership **and** an access-rule grant **and** the private key.
- ✅ Fixed `100.x` addresses mean no DHCP reservations are needed, and the setup works away from home.
- ❌ It depends on Tailscale's coordination service, and on the security of the tailnet account. Self-hosted Headscale is an alternative if that becomes a concern.
- ❌ If Tailscale is down or the VM's node key expires, Claude can't reach the VM until it's fixed. Proxmox console access is the fallback.
