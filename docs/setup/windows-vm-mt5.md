# T-001: Windows VM + MetaTrader 5 dev environment

Task [T-001](../IMPLEMENTATION_PLAN.md#m0-foundations) · Decision [ADR-0012](../adr/0012-dev-environment-and-ci.md) · Closes [OQ5](../discovery-notes.md#open-questions) when complete.

**Goal:** a Windows 11 VM on the Mac that runs MT5, MetaEditor and the Strategy Tester, with the code linked from the repo on the Mac. Claude Code on the Mac must be able to compile and run backtests in it over SSH.

**Definition of done:**
- [ ] The MT5 build number is recorded in [`docs/env.md`](#9-record-results-in-docsenvmd)
- [ ] `mql5/` from the repo is visible inside the terminal's `MQL5` folder, and edits on the Mac show up in MetaEditor
- [ ] A sample EA compiles from the Mac over SSH
- [ ] A 1-year EURUSD real-tick backtest of a sample EA runs **3 times with identical results** and without crashing
- [ ] Timings are recorded

Estimated time: 3–5 hours, mostly downloads.

---

## 0. Host facts and choices

| Item | Value |
|---|---|
| Host | MacBook, **Apple M5** (arm64), 10 cores, 24 GB RAM, ~587 GB free |
| Guest OS | **Windows 11 ARM64.** x64 apps such as MT5 run through Windows' built-in x64 emulation (Prism) |
| Hypervisor | **Parallels Desktop (recommended).** Microsoft authorises it for Windows 11 on Apple Silicon, it has the best performance, and its shared folders are reliable. Free alternative: UTM (slower, and folder sharing is clunkier) |
| VM resources | 6 vCPU, 12 GB RAM, 160 GB disk. Tick history for 5 pairs from 2020 can take tens of GB *(estimate)* |
| Network | Shared (NAT) networking. The VM reaches the internet, and the Mac reaches the VM's SSH port |

> ⚠️ **Unverified:** whether MT5 runs reliably under Windows ARM x64 emulation for long real-tick runs (OQ5). Section 7 tests exactly this. If it fails, fall back to an x64 Windows PC or a cloud Windows VM switched on only for backtests.

**Use demo accounts only on this VM.** Live or FTMO credentials never go into the dev VM.

---

## 1. Create the VM

1. Install **Parallels Desktop** (Standard is fine; Pro adds the `prlctl` CLI, which we don't need).
2. *File → New → Get Windows 11 from Microsoft.* Parallels downloads Windows 11 ARM and installs it.
3. Before first boot, open *Configure → Hardware*:
   - CPU & Memory: **6 processors, 12288 MB**
   - Disk: **160 GB**
4. Open *Configure → Options → Sharing* and turn on **Share custom Mac folders with Windows**. Add only `~/DevProjects/drforex-trading-bot`. Don't share the whole home folder.
5. Boot, finish Windows setup, install Windows Updates, and activate Windows. A licence is required for ongoing use.
6. In the VM, check that the shared folder is visible in File Explorer at `\\Mac\drforex-trading-bot`. Parallels may also map it to a drive letter. Write down the exact UNC path; this guide calls it `%REPO%`.

---

## 2. Install MetaTrader 5 in portable mode

Portable mode keeps the terminal, its data folder and the `MQL5` tree in one known directory. That gives the scripts stable paths.

1. In the VM, download the MT5 installer. Use **Ultima Markets'** installer from their site (it's pre-configured for their servers), or the generic one from metatrader5.com.
2. Install to **`C:\MT5\DrForex-Dev`**. Choose *Settings* in the installer to change the folder.
3. Create a desktop shortcut to `C:\MT5\DrForex-Dev\terminal64.exe` with the **`/portable`** flag:
   ```
   "C:\MT5\DrForex-Dev\terminal64.exe" /portable
   ```
4. Launch MT5 from that shortcut. *File → Open Data Folder* must open `C:\MT5\DrForex-Dev`, not `%APPDATA%`. If it opens `%APPDATA%`, `/portable` wasn't applied.
5. *File → Open an Account →* search "Ultima" → **demo** account. This is T-007; record the server name.
6. *Help → About* → note the **build number**.

### About "pinning" the build

MT5 updates itself automatically from MetaQuotes when it connects to a broker. There's no supported way to freeze it. What we do:
- record the build in `docs/env.md` and in every gate report (the tester report includes the build)
- after verification, **zip `C:\MT5\DrForex-Dev`** as a known-good snapshot (excluding `bases/` tick data to keep it small)
- if an update changes backtest results, compare against the snapshot before trusting the new numbers

---

## 3. Link the repo's `mql5/` into the terminal

The repo stays on the Mac and remains the only source of truth. The terminal sees it through symbolic links.

### 3a. Create the source folders (if T-002 isn't done yet)
On the **Mac**:
```bash
cd ~/DevProjects/drforex-trading-bot
mkdir -p mql5/Experts/DrForex mql5/Include/DrForex mql5/Scripts/DrForex mql5/Presets
```

### 3b. Allow symlinks to a network share
Windows blocks local-to-remote symlinks by default. In an **Administrator PowerShell** in the VM:
```powershell
fsutil behavior set SymlinkEvaluation L2L:1 L2R:1 R2L:1 R2R:1
fsutil behavior query SymlinkEvaluation   # confirm all four are enabled
```
Also turn on **Settings → System → For developers → Developer Mode**, so symlinks don't need elevation in future.

### 3c. Create the links
In an Administrator PowerShell, after setting `$Repo` to your UNC path from step 1.6:
```powershell
$Repo = '\\Mac\drforex-trading-bot'
$MQL5 = 'C:\MT5\DrForex-Dev\MQL5'

New-Item -ItemType SymbolicLink -Path "$MQL5\Experts\DrForex" -Target "$Repo\mql5\Experts\DrForex"
New-Item -ItemType SymbolicLink -Path "$MQL5\Include\DrForex" -Target "$Repo\mql5\Include\DrForex"
New-Item -ItemType SymbolicLink -Path "$MQL5\Scripts\DrForex" -Target "$Repo\mql5\Scripts\DrForex"
New-Item -ItemType SymbolicLink -Path "$MQL5\Presets\DrForex" -Target "$Repo\mql5\Presets"
```

### 3d. Verify
1. On the Mac: `echo '// link test' > mql5/Experts/DrForex/_linktest.mq5`
2. In MT5, open MetaEditor (F4). *Navigator → Experts → DrForex* must show `_linktest.mq5`.
3. Delete the test file on the Mac. It should disappear from the Navigator once you refresh.

### Fallback if the symlinks misbehave
If MetaEditor can't compile through the links (for example, slow builds or include errors on the network path), use a one-way copy instead. Save this as `C:\MT5\sync.ps1`:
```powershell
$Repo = '\\Mac\drforex-trading-bot\mql5'
$MQL5 = 'C:\MT5\DrForex-Dev\MQL5'
robocopy "$Repo\Experts\DrForex" "$MQL5\Experts\DrForex" /MIR /NJH /NJS /NP
robocopy "$Repo\Include\DrForex" "$MQL5\Include\DrForex" /MIR /NJH /NJS /NP
robocopy "$Repo\Scripts\DrForex" "$MQL5\Scripts\DrForex" /MIR /NJH /NJS /NP
robocopy "$Repo\Presets"         "$MQL5\Presets\DrForex" /MIR /NJH /NJS /NP
```
Run it before each compile, and never edit inside the VM, because `/MIR` overwrites.

---

## 4. Turn on SSH so Claude Code on the Mac can drive the VM

This lets Claude compile and run backtests without being installed in the VM (see [§10](#10-claude-code-on-the-vm-or-not)).

### 4a. In the VM (Administrator PowerShell)
```powershell
# Install and start OpenSSH Server
Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0
Set-Service -Name sshd -StartupType Automatic
Start-Service sshd

# Use PowerShell as the default SSH shell
New-ItemProperty -Path "HKLM:\SOFTWARE\OpenSSH" -Name DefaultShell `
  -Value "C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe" -PropertyType String -Force

# Find the VM's IP on the Parallels shared network (usually 10.211.55.x)
Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -like '10.*' }
```

### 4b. On the Mac: key-only authentication
```bash
ssh-keygen -t ed25519 -f ~/.ssh/drfx_vm -C "drfx-vm"
```
Copy the public key into the VM. If your Windows user is an **administrator**, OpenSSH reads `C:\ProgramData\ssh\administrators_authorized_keys`, not the per-user file. In an Administrator PowerShell in the VM, paste the contents of `~/.ssh/drfx_vm.pub` from the Mac:
```powershell
Set-Content -Path C:\ProgramData\ssh\administrators_authorized_keys -Value '<paste drfx_vm.pub contents here>'
icacls C:\ProgramData\ssh\administrators_authorized_keys /inheritance:r /grant "Administrators:F" /grant "SYSTEM:F"
```
Then turn off password login. Edit `C:\ProgramData\ssh\sshd_config`, set `PasswordAuthentication no`, and run `Restart-Service sshd`.

On the Mac, add to `~/.ssh/config`:
```
Host drfx-vm
  HostName 10.211.55.X      # the VM IP from 4a
  User YourWindowsUser
  IdentityFile ~/.ssh/drfx_vm
```
Test it: `ssh drfx-vm "hostname; whoami"`

### 4c. Restrict exposure
The Parallels shared network is only reachable from the Mac. As defence in depth, limit the firewall rule to that subnet:
```powershell
Set-NetFirewallRule -Name OpenSSH-Server-In-TCP -RemoteAddress 10.211.55.0/24
```

---

## 5. Compile from the Mac (end-to-end check)

MT5 ships a sample EA at `MQL5\Experts\Examples\Moving Average\Moving Average.mq5`. Compile it remotely:
```bash
ssh drfx-vm '& "C:\MT5\DrForex-Dev\metaeditor64.exe" /portable /compile:"C:\MT5\DrForex-Dev\MQL5\Experts\Examples\Moving Average\Moving Average.mq5" /log:"C:\MT5\compile.log"; Get-Content C:\MT5\compile.log -Encoding Unicode | Select-Object -Last 3'
```
The last line should report **`0 errors, 0 warnings`**. MetaEditor's exit code is unreliable, so scripts must parse the log. The log is UTF-16, hence `-Encoding Unicode`.

> If `/portable` isn't accepted by `metaeditor64.exe` on your build, drop it. The compile switches are documented by MetaQuotes; exact behaviour varies between builds, so treat this as something to verify.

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

### 7c. Pass criteria

| Check | Pass |
|---|---|
| All 3 runs complete without a crash or hang | ✅ |
| Net profit, total trades and max drawdown **identical** across the runs | ✅ (determinism, NFR-001) |
| Run time recorded | Baseline for NFR-002 |
| One short optimisation (Moving Average, 2 parameters, about 20 passes) uses the local agents without errors | ✅ |
| CPU stays below throttling and the VM stays responsive | Note only |

Compare the runs by opening the three `.htm` reports. Once the T-051 gate evaluator exists, that's automated.

**If it fails:** record the symptoms (crash, hang, results that don't match), then try 4 vCPU or more RAM, then try Parallels' *Performance* profile. If it's still unreliable, the fallback in ADR-0012 applies (an x64 machine or cloud VM for backtests) and needs a new ADR.

---

## 8. Snapshot

When everything passes:
1. Parallels: *Actions → Take Snapshot*, name it `T-001 verified <build>`.
2. Zip `C:\MT5\DrForex-Dev` without `bases\` as the MT5 known-good copy.

---

## 9. Record results in `docs/env.md`

Create `docs/env.md` with these facts:

| Item | Value |
|---|---|
| Host | Apple M5, 24 GB, macOS version |
| Hypervisor + version | |
| Guest | Windows 11 ARM64 build |
| VM resources | 6 vCPU / 12 GB / 160 GB |
| MT5 build | |
| Install path | `C:\MT5\DrForex-Dev` (portable) |
| Repo link method | symlink or robocopy fallback |
| Broker server (demo) | |
| EURUSD symbol name | |
| Real-tick history starts | |
| Server timezone observed | |
| Smoke backtest time (1 yr EURUSD real ticks) | |
| Determinism check | pass / fail |
| Known issues | |

---

## 10. Claude Code on the VM, or not?

**Recommendation: don't install it in the VM for now. Use SSH from the Mac (§4) instead.**

| | SSH from Mac (recommended) | Claude Code inside the VM |
|---|---|---|
| Sessions | One Claude session with the full project context | Two sessions that don't share context; you'd hand off between them |
| What Claude can do | Edit the repo on the Mac; compile, run tester configs and read reports over `ssh drfx-vm` | The same, locally |
| Credentials footprint | Only an SSH key that the Mac holds | Your Anthropic login stored in a VM that also holds broker logins |
| Setup | §4 (about 15 minutes) | Install Git for Windows + Claude Code, then log in |
| Fails when | The VM is off or SSH is down | You're working on the Mac side |

Install Claude Code in the VM only if a task really needs **interactive work inside Windows**: driving the MT5 GUI, debugging the Strategy Tester visually, or long runs you want to manage from your phone via Remote Control. Even then, keep the repo on the Mac as the single source of truth.

Once §4 and §5 pass, tell me and I'll take over the compile and backtest loop over SSH.
