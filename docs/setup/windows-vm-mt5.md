# T-001: Windows VM + MetaTrader 5 dev environment

Task [T-001](../IMPLEMENTATION_PLAN.md#m0-foundations) · Decisions [ADR-0012](../adr/0012-dev-environment-and-ci.md), [ADR-0016](../adr/0016-proxmox-vm-git-sync-ssh-only.md), [ADR-0017](../adr/0017-ssh-over-tailscale.md) · Closes [OQ5](../discovery-notes.md#open-questions) when complete.

**Goal:** a Windows VM on the owner's **Proxmox** server that runs MT5, MetaEditor and the Strategy Tester. The VM has its own **pull-only** clone of the repo, linked into the terminal with directory junctions. Claude Code on the Mac compiles and runs backtests in it **over SSH only**.

**How code moves (ADR-0016):**
```
Mac (only place code is written) ──git push──▶ GitHub ──git pull --ff-only──▶ VM clone C:\devprojects\trading-bot
                                                                                   │ junctions
                                                                                   ▼
                                                                   C:\MT5\DrForex-Dev\MQL5\…\DrForex
Mac ──ssh drfx-vm (Tailscale only)──▶ pull, compile, run tester, read logs/reports
```

**Definition of done:**
- [ ] The MT5 build number is recorded in [`docs/env.md`](#9-record-results-in-docsenvmd)
- [ ] The VM clone's `mql5/` folders are visible in MetaEditor through junctions, and a change pushed from the Mac shows up after `git pull`
- [ ] The VM clone refuses `git push`
- [ ] A sample EA compiles from the Mac over SSH
- [ ] A 1-year EURUSD real-tick backtest of a sample EA runs **3 times with identical results** and without crashing
- [ ] Timings are recorded

Estimated time remaining: 2–3 hours, mostly tick downloads.

---

## 0. Host facts and choices

| Item | Value |
|---|---|
| Editing machine | MacBook, Apple M5, 24 GB RAM. Holds the only working copy that is edited |
| Hypervisor | **Proxmox VE** on the owner's server, **x86_64**. MT5 runs natively with no emulation |
| Guest OS | Windows (x64). Record the edition and build in `docs/env.md` |
| VM resources | Suggested at least 6 vCPU, 12 GB RAM, 160 GB disk. Tick history for 5 pairs from 2020 can take tens of GB *(estimate)* |
| Network | Proxmox bridge on the home LAN for internet access. The Mac reaches the VM's SSH **only over Tailscale** ([ADR-0017](../adr/0017-ssh-over-tailscale.md)) |
| Claude Code | Installed in the VM, but **not used** for this project. Everything runs over SSH from the Mac ([§10](#10-claude-code-on-the-vm)) |

**Use demo accounts only on this VM.** Live or FTMO credentials never go into the dev VM.

---

## 1. VM settings on Proxmox ✅ (VM exists)

The VM is already running. Check these settings, since they affect tester speed and determinism:

| Setting | Recommended | Why |
|---|---|---|
| CPU type | `host` | Passes the real CPU flags (AVX etc.) to Windows. The default `x86-64-v2-AES` / `kvm64` hides some of them |
| Disk/NIC | VirtIO SCSI + VirtIO net, with VirtIO drivers installed | Tick files are large and I/O-heavy |
| QEMU guest agent | Enabled in Proxmox, `qemu-ga` installed in Windows | Clean shutdown, IP shown in the Proxmox UI |
| Disk storage | Something that supports snapshots (LVM-thin, ZFS or qcow2) | Needed for [§8](#8-snapshot) |
| IP address | No reservation needed | SSH uses the fixed Tailscale addresses (§4) |

Changing the CPU type needs a VM shutdown. Do it before running the backtests in §7, so the baseline timings are measured on the final configuration.

---

## 2. Install MetaTrader 5 in portable mode

Portable mode keeps the terminal, its data folder and the `MQL5` tree in one known directory. That gives the scripts stable paths.

### 2a. Move the install into `C:\MT5\DrForex-Dev`

The installer put MT5 in its default location and left shortcuts on the desktop. Moving the `.lnk` shortcuts doesn't move the program. The whole install folder has to be copied. In PowerShell:

```powershell
# 1. Find where the installer put it (normally C:\Program Files\MetaTrader 5)
(New-Object -ComObject WScript.Shell).CreateShortcut('C:\MT5\DrForex-Dev\MetaTrader 5.lnk').TargetPath

# 2. Close MT5 and MetaEditor, then copy the whole folder
Get-Process terminal64, metaeditor64 -ErrorAction SilentlyContinue | Stop-Process
$Src = 'C:\Program Files\MetaTrader 5'      # use the folder from step 1
Copy-Item "$Src\*" 'C:\MT5\DrForex-Dev' -Recurse
Remove-Item 'C:\MT5\DrForex-Dev\*.lnk'

# 3. Check that the program files are there
Test-Path 'C:\MT5\DrForex-Dev\terminal64.exe', 'C:\MT5\DrForex-Dev\metaeditor64.exe'
```

Both lines from step 3 must print `True`. Once §2b is confirmed, uninstall the original copy, so there's only one terminal on the VM and no chance of opening the wrong one.

### 2b. First launch and account

1. Create a desktop shortcut with this target:
   ```
   "C:\MT5\DrForex-Dev\terminal64.exe" /portable
   ```
2. Launch MT5 from that shortcut. *File → Open Data Folder* must open `C:\MT5\DrForex-Dev`, not `%APPDATA%`. If it opens `%APPDATA%`, `/portable` wasn't applied.
3. *File → Open an Account →* search "Ultima" → **demo** account. This is T-007; record the server name.
4. *Help → About* → note the **build number**.

### About "pinning" the build

MT5 updates itself automatically from MetaQuotes when it connects to a broker. There's no supported way to freeze it. What we do:
- record the build in `docs/env.md` and in every gate report (the tester report includes the build)
- after verification, **zip `C:\MT5\DrForex-Dev`** as a known-good snapshot (excluding `bases\` tick data to keep it small)
- if an update changes backtest results, compare against the snapshot before trusting the new numbers

---

## 3. Link the VM clone into the terminal

The VM's clone at `C:\devprojects\trading-bot` is a **pull-only mirror** of GitHub. MetaEditor only compiles files inside `C:\MT5\DrForex-Dev\MQL5\`, so directory **junctions** make the clone's folders appear there. Both ends are on the same local disk, so junctions need no admin rights, no Developer Mode and no `fsutil` change.

### 3a. Make the clone pull-only

In PowerShell in the VM:
```powershell
cd C:\devprojects\trading-bot
git config --local remote.origin.pushurl DISABLED-pull-only-clone   # any push now fails
git config --local pull.ff only                                     # never create merge commits here
git config --local core.autocrlf false                              # .gitattributes (T-002) decides line endings
git restore .                                                       # re-check out with LF (see below)
git status --short                                                  # must be empty
git remote -v                                                       # the push line must show DISABLED-pull-only-clone
```
Git for Windows sets `core.autocrlf=true` system-wide, so the first clone gets CRLF line endings. After switching it off for this repo, every file shows as modified until `git restore .` checks them out again with LF. Run `git diff --ignore-cr-at-eol --stat` first: if it's empty, the only differences are line endings and the restore is safe. *(Seen on 2026-12-06.)*

### 3b. Create the source folders (if T-002 isn't done yet)

Junction targets must exist. Create them **on the Mac**, commit and push them when you're ready, and pull in the VM. Until then, create them locally in the VM so the junctions can be made now:
```powershell
$Repo = 'C:\devprojects\trading-bot'
New-Item -ItemType Directory -Force "$Repo\mql5\Experts\DrForex", "$Repo\mql5\Include\DrForex", "$Repo\mql5\Scripts\DrForex", "$Repo\mql5\Presets" | Out-Null
```
Git doesn't track empty folders, so these don't show up as changes in the VM clone.

### 3c. Create the junctions
```powershell
$Repo = 'C:\devprojects\trading-bot'
$MQL5 = 'C:\MT5\DrForex-Dev\MQL5'

New-Item -ItemType Junction -Path "$MQL5\Experts\DrForex" -Target "$Repo\mql5\Experts\DrForex"
New-Item -ItemType Junction -Path "$MQL5\Include\DrForex" -Target "$Repo\mql5\Include\DrForex"
New-Item -ItemType Junction -Path "$MQL5\Scripts\DrForex" -Target "$Repo\mql5\Scripts\DrForex"
New-Item -ItemType Junction -Path "$MQL5\Presets\DrForex" -Target "$Repo\mql5\Presets"
```
`MQL5\` only exists after the first launch in §2b. If a `DrForex` folder already exists at one of those paths, remove it first.

### 3d. Verify
In the VM:
1. `New-Item C:\devprojects\trading-bot\mql5\Experts\DrForex\_linktest.mq5 -Value '// link test'`
2. In MetaEditor (F4): *Navigator → Experts → DrForex* must show `_linktest.mq5`.
3. Delete the file. It disappears from the Navigator once you refresh.

The end-to-end check (pushed from the Mac, then pulled and compiled) happens in §5.

### Things to know
- **Compiled `.ex5` files land in the clone** (next to the `.mq5`, through the junction). T-002's `.gitignore` must ignore `*.ex5`, otherwise the VM clone shows them as untracked changes.
- **Never edit files in the VM.** Each `git pull --ff-only` fails if tracked files were changed locally, which is the intended signal. Recover with `git restore .`.

---

## 4. Turn on SSH, reachable only over Tailscale

SSH from the Mac is the **only** way Claude works with the VM ([§10](#10-claude-code-on-the-vm)). Under [ADR-0017](../adr/0017-ssh-over-tailscale.md), the SSH port is reachable **only over the Tailscale network, and only from the Mac**. Nothing is open on the home LAN.

As far as we know, Tailscale's own SSH server doesn't support Windows, so the VM runs Windows OpenSSH, restricted to the Mac's Tailscale address. *Unverified: re-check against Tailscale's docs.*

### 4a. Tailscale on both machines
1. Install Tailscale on the **Mac** and in the **VM**, and sign in to the same tailnet. The tailnet account needs MFA.
2. On the Mac: `tailscale ip -4` → note the Mac's `100.104.0.31` address.
3. In the VM: `tailscale ip -4` → note the VM's address. If MagicDNS is on, the VM's name works too.
4. In the Tailscale admin console, **Access controls**: allow only the Mac to reach the VM on `tcp:22`. For example, tag the VM `tag:drfx-vm` and grant `src: [<Mac device or your user>]`, `dst: [tag:drfx-vm:22]`. Keep **key expiry** on for the VM, or turn it off on purpose and write that in `docs/env.md`.

### 4b. Install OpenSSH Server, locked down before it starts
Use **Windows PowerShell 5.1 as Administrator** (*Start → "Windows PowerShell" → Run as administrator*), **not** PowerShell 7. In `pwsh`, `Add-WindowsCapability` can fail with `Class not registered`.
```powershell
$PSVersionTable.PSVersion                      # must be 5.1.x

# Install. If this fails, use one of the alternatives below.
Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0

# The install creates an allow-any firewall rule. Restrict it BEFORE starting sshd.
Set-NetFirewallRule -Name OpenSSH-Server-In-TCP -RemoteAddress 100.104.0.31 -Profile Any
Get-NetFirewallRule -Name OpenSSH-Server-In-TCP | Get-NetFirewallAddressFilter   # must show only the Mac's 100.x address

# Use PowerShell as the default SSH shell
New-ItemProperty -Path "HKLM:\SOFTWARE\OpenSSH" -Name DefaultShell `
  -Value "C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe" -PropertyType String -Force

Set-Service -Name sshd -StartupType Automatic
Start-Service sshd
```
If `Add-WindowsCapability` still fails, either of these does the same thing:
- `dism /Online /Add-Capability /CapabilityName:OpenSSH.Server~~~~0.0.1.0`
- *Settings → System → Optional features → View features → OpenSSH Server → Add*

An error like `0x800f0954` means Windows Update or WSUS is blocking the download. Record the code and stop there.

### 4c. Key-only authentication
On the **Mac**:
```bash
ssh-keygen -t ed25519 -f ~/.ssh/drfx_vm -C "drfx-vm"
```
If your Windows user is an **administrator**, OpenSSH reads `C:\ProgramData\ssh\administrators_authorized_keys`, not the per-user file. In an Administrator Windows PowerShell in the VM, paste the contents of `~/.ssh/drfx_vm.pub` from the Mac:
```powershell
Set-Content -Path C:\ProgramData\ssh\administrators_authorized_keys -Value '<ssh .pub key value>' icacls C:\ProgramData\ssh\administrators_authorized_keys /inheritance:r /grant "Administrators:F" /grant "SYSTEM:F"
```
Then edit `C:\ProgramData\ssh\sshd_config`:
```
PasswordAuthentication no
PubkeyAuthentication yes
```
Run `Restart-Service sshd`. Test the key login **before** closing your existing session, so you can't lock yourself out.

On the Mac, add to `~/.ssh/config`:
```
Host drfx-vm
  HostName <VM Tailscale IP or MagicDNS name>
  User <Windows user>
  IdentityFile ~/.ssh/drfx_vm
  IdentitiesOnly yes
  AddKeysToAgent yes
  UseKeychain yes
```
If the key has a passphrase, store it in the macOS Keychain once, so Claude's non-interactive `ssh` calls can use the key: `ssh-add --apple-use-keychain ~/.ssh/drfx_vm`.

Test it: `ssh drfx-vm "hostname; whoami"`

**Troubleshooting (all seen on 2026-12-06):**
- *A password prompt appears:* the key was rejected, and sshd hasn't been restarted since `PasswordAuthentication no` was set. sshd only reads its config at start-up.
- *The key is rejected and the sshd log gives no reason:* check the key file's bytes. If the space after `ssh-ed25519` is lost in pasting, sshd silently ignores the line. Build the line from parts joined with spaces (`@('ssh-ed25519','AAAA…','drfx-vm') -join ' '`) and check that the file is **91 bytes**. For a reason in the log, set `LogLevel DEBUG3` temporarily, then put it back to `INFO`.
- *The server accepts the key, but you still get `Permission denied`, and `ssh -v` says `no identity pubkey loaded`:* the private key has a passphrase and no agent has it loaded. Run the `ssh-add` command above.
- *An interactive login from **Warp** shows `&&` / `if test` parse errors and then disconnects:* Warp's "Warpify SSH" injects a bash script, which PowerShell can't run. Turn that off for `drfx-vm`, or use Terminal.app. Non-interactive `ssh drfx-vm "<cmd>"` isn't affected.
- *`Add-WindowsCapability` fails with `Class not registered`:* you're in PowerShell 7. Use Windows PowerShell 5.1 (§4b).

### 4d. Check that nothing is reachable from the LAN
From another LAN device, or from the Mac with Tailscale switched off, `nc -vz <VM LAN IP> 22` must **fail**. With Tailscale on, `ssh drfx-vm hostname` must work. Never forward port 22 on the router.

---

## 5. Pull and compile from the Mac (end-to-end check)

**Step 1: compile MT5's sample EA.** It ships at `MQL5\Experts\Examples\Moving Average\Moving Average.mq5`:
```bash
ssh drfx-vm '& "C:\MT5\DrForex-Dev\metaeditor64.exe" /portable /compile:"C:\MT5\DrForex-Dev\MQL5\Experts\Examples\Moving Average\Moving Average.mq5" /log:"C:\MT5\compile.log"; Get-Content C:\MT5\compile.log -Encoding Unicode | Select-Object -Last 3'
```
The last line should report **`0 errors, 0 warnings`**. MetaEditor's exit code is unreliable, so scripts must parse the log. The log is UTF-16, hence `-Encoding Unicode`.

> ✅ Verified 2026-12-06: `/portable /compile: /log:` works, and the log reports `cpu='X64 Regular'` (native x64). Run it through `Start-Process -Wait` so the SSH command waits for the compile to finish. A UTF-8 (no BOM) source file with LF line endings and non-ASCII text compiles cleanly, and MetaEditor leaves the file unchanged.

**Step 2: the full path through git.** Push a test EA from the Mac on a throwaway branch, then pull and compile it in the VM. Claude runs this once SSH works:
```bash
# Mac
git switch -c chore/t001-linktest
printf '#property strict\nint OnInit(){ return INIT_SUCCEEDED; }\nvoid OnTick(){}\n' > mql5/Experts/DrForex/_linktest.mq5
git add mql5/Experts/DrForex/_linktest.mq5 && git commit -m "chore: T-001 link test" && git push -u origin chore/t001-linktest

# VM over SSH
ssh drfx-vm 'cd C:\devprojects\trading-bot; git fetch origin; git switch chore/t001-linktest; git pull; & "C:\MT5\DrForex-Dev\metaeditor64.exe" /portable /compile:"C:\MT5\DrForex-Dev\MQL5\Experts\DrForex\_linktest.mq5" /log:"C:\MT5\compile.log"; Get-Content C:\MT5\compile.log -Encoding Unicode | Select-Object -Last 1'
```
Afterwards, switch the VM back to `main` and delete the branch locally and on GitHub. This commit and push only happen with the owner's go-ahead.

---

## 6. Download tick history

Real-tick backtests need the broker's tick history on disk.

1. In MT5: *Tools → Options → Charts* → set *Max bars in chart* to **Unlimited**.
2. Open EURUSD, then *View → Symbols → Ticks* tab → request ticks from **2020-01-01** to today. Or let the first tester run download them.
3. Note how far back Ultima Markets' real ticks actually go. That answers part of OQ2. If they start after 2020, record the real start date. That affects the tuning window in [ADR-0014](../adr/0014-success-gates-oos.md).
4. Disk check: `ssh drfx-vm 'Get-ChildItem C:\MT5\DrForex-Dev\bases -Recurse | Measure-Object Length -Sum'`

---

## 7. Strategy Tester reliability check (closes OQ5)

Run the same backtest three times from the command line and confirm the results are identical.

### 7a. Tester config
Create `C:\MT5\tester-smoke.ini` in the VM. This is a temporary file; the real configs go in `tester/` under T-050.
```ini
[Tester]
Expert=Examples\Moving Average\Moving Average.ex5
Symbol=EURUSD
Period=H1
Model=4                ; 4 = every tick based on real ticks
FromDate=2024.01.01
ToDate=2024.12.31
Deposit=10000
Currency=USD
Leverage=100
Optimization=0
Report=C:\MT5\reports\smoke
ReplaceReport=1
ShutdownTerminal=1
```
Add your symbol suffix if Ultima's EURUSD has one (for example `EURUSD.r`). Check it in Market Watch.

### 7b. Run it three times from the Mac
```bash
for i in 1 2 3; do
  ssh drfx-vm "New-Item -ItemType Directory -Force C:\MT5\reports | Out-Null; \$t = Measure-Command { Start-Process -Wait 'C:\MT5\DrForex-Dev\terminal64.exe' -ArgumentList '/portable','/config:C:\MT5\tester-smoke.ini' }; Copy-Item C:\MT5\reports\smoke.htm C:\MT5\reports\smoke_run$i.htm; 'run $i: ' + \$t.TotalMinutes + ' min'"
done
```
> MT5 must be **closed** before each run. A running portable instance takes over the `/config` launch.

> ✅ **Verified 2026-12-06:** the tester runs fine when launched over SSH, so no Scheduled Task is needed.
>
> ⚠️ **The `Report=` file is never written on build 6380**, whatever the path or encoding, and even from the desktop session ([env.md, Known issues](../env.md#known-issues)). Compare runs using the **tester agent log** instead: `MQL5\..\Tester\Agent-127.0.0.1-3000\logs\<date>.log`. `C:\MT5\smoke-3x.ps1` hashes every simulated-time line (orders and deals) for each run and records the final balance.

### 7c. Pass criteria

| Check | Pass |
|---|---|
| All 3 runs complete without a crash or hang | ✅ |
| Net profit, total trades and max drawdown **identical** across the runs | ✅ (determinism, NFR-001) |
| Run time recorded | Baseline for NFR-002 |
| One short optimisation (Moving Average, 2 parameters, about 20 passes) uses the local agents without errors | ✅ |
| The Proxmox host isn't overloaded (other VMs aren't starving it of CPU) | Note only |

Compare the runs by opening the three `.htm` reports. Once the T-051 gate evaluator exists, that's automated.

**If it fails:** record the symptoms (crash, hang, results that don't match). Then check the CPU type is `host` (§1), give the VM more vCPU or RAM, and try again. If it's still unreliable, record it in a new ADR.

---

## 8. Snapshot

When everything passes:
1. In Proxmox: *VM → Snapshots → Take Snapshot*, name it `t001-verified-build<NNNN>`. From the Proxmox shell, `qm snapshot <vmid> t001-verified-build<NNNN>` does the same.
2. Zip `C:\MT5\DrForex-Dev` without `bases\` as the MT5 known-good copy.

---

## 9. Record results in `docs/env.md`

Create `docs/env.md` with these facts:

| Item | Value |
|---|---|
| Hypervisor | Proxmox VE version |
| VM | VMID, CPU type, vCPU / RAM / disk, storage type |
| Guest | Windows edition + build |
| MT5 build | |
| Install path | `C:\MT5\DrForex-Dev` (portable) |
| Repo clone | `C:\devprojects\trading-bot` (pull-only, push disabled) |
| Repo link method | junctions (§3c) |
| SSH | `drfx-vm`, key-only, over Tailscale only; firewall limited to the Mac's Tailscale IP; access rule in place |
| Tester launch method | direct over SSH, or Scheduled Task fallback |
| Broker server (demo) | |
| EURUSD symbol name | |
| Real-tick history starts | |
| Server timezone observed | |
| Smoke backtest time (1 yr EURUSD real ticks) | |
| Determinism check | pass / fail |
| Known issues | |

Don't put the VM's IP addresses or the Windows username in `docs/env.md`. They stay in the Mac's `~/.ssh/config`.

---

## 10. Claude Code on the VM

**Decision ([ADR-0016](../adr/0016-proxmox-vm-git-sync-ssh-only.md)): Claude Code is installed in the VM, but isn't used for this project.** Claude Code on the Mac does everything over `ssh drfx-vm`:

- one Claude session, with the full project context, in one place
- the Mac is the only place where code is written, so the two clones can't drift apart
- results are read from logs and reports, so they can be parsed

Because the VM also holds broker logins, keep its credentials to a minimum:
- **GitHub:** the VM only needs to pull. If `gh` is logged in with a full-scope token, consider replacing it with a **fine-grained token** that has *Contents: read-only* on this one repository, or a read-only **deploy key**.
- **Claude:** log out of Claude Desktop and Claude Code in the VM, or uninstall them, unless they're needed for another project.

Once §4 and §5 work, tell me and I'll take over the compile and backtest loop over SSH.
