# Decisions

Index of Architecture Decision Records. Each ADR lives in [`docs/adr/`](docs/adr/). New decisions take the next number. Superseded ADRs stay in place with their status updated.

| ADR # | Title | Status | Date |
|---|---|---|---|
| [0001](docs/adr/0001-mt5-mql5-only.md) | MetaTrader 5 / MQL5 only | Accepted | 2026-12-03 |
| [0002](docs/adr/0002-pure-mql5-ea.md) | Pure MQL5 Expert Advisor (no Python brain) | Accepted | 2026-12-03 |
| [0003](docs/adr/0003-swing-detection-fractal-atr.md) | Swing detection = fractal + ATR minimum size | Accepted | 2026-12-03 |
| [0004](docs/adr/0004-retracement-quality-heuristics.md) | Measurable "slow vs fast" retracement | Accepted | 2026-12-03 |
| [0005](docs/adr/0005-entry-trigger-modes.md) | Entry trigger: conservative M15 shift, mode A default, mode B selectable, 0.5 cap | Accepted | 2026-12-03 |
| [0006](docs/adr/0006-elliott-wave-shadow-mode.md) | Elliott Wave in shadow mode for v1 | Accepted | 2026-12-03 |
| [0007](docs/adr/0007-risk-management-defaults.md) | Risk management defaults and guards | Accepted | 2026-12-03 |
| [0008](docs/adr/0008-licensing-whitelist-expiry.md) | Licensing via compiled account whitelist + expiry | Accepted | 2026-12-03 |
| [0009](docs/adr/0009-metaquotes-vps-hosting.md) | Run on MetaQuotes built-in VPS | Accepted | 2026-12-03 |
| [0010](docs/adr/0010-observability-chart-push-journal.md) | Observability: chart overlay, push, journal CSV, logs | Accepted | 2026-12-03 |
| [0011](docs/adr/0011-v1-1-email-reporting-pipeline.md) | v1.1 reporting via EA email → Claude scheduled task → Resend | Accepted | 2026-12-03 |
| [0012](docs/adr/0012-dev-environment-and-ci.md) | Dev environment (Mac + local Windows VM) and CI | Accepted, amended by 0016 | 2026-12-03 |
| [0013](docs/adr/0013-reference-broker-broker-agnostic.md) | Ultima Markets as reference broker; EA stays broker-agnostic | Accepted | 2026-12-03 |
| [0014](docs/adr/0014-success-gates-oos.md) | Success gates and out-of-sample methodology | Accepted | 2026-12-03 |
| [0015](docs/adr/0015-compliance-posture-v1.md) | Compliance posture for v1 (UK & Italy) | Accepted | 2026-12-03 |
| [0016](docs/adr/0016-proxmox-vm-git-sync-ssh-only.md) | Proxmox x86_64 Windows VM, pull-only git clone, SSH-only control | Accepted, amended by 0017 | 2026-12-06 |
| [0017](docs/adr/0017-ssh-over-tailscale.md) | VM SSH reachable only over Tailscale | Accepted | 2026-12-06 |

## Pending decisions

These depend on open questions in [docs/discovery-notes.md](docs/discovery-notes.md#open-questions):

- Elliott Wave labelling and wave-degree mapping (OQ1). This decides whether a future ADR supersedes 0006.
- Whether the daily loss guard should also flatten open positions on FTMO accounts (OQ3).
- Calibration sign-offs from Giovanni (gate G1). Each one is recorded as an ADR addendum.
