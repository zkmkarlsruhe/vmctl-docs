---
title: "Build a golden"
---

A **golden** is the clean, prepared base machine the workbench clones for every instance (see
[Goldens & guest agents](/reference/goldens-and-guest-agents/)). This guide shows how to build one
of your own from the `vmctl-guest-agent` repository, seal it and register it in the rvmc catalog.
It only describes what the scripts and READMEs in that repository do. Each family directory holds
its own README with the full procedure; read it before you start.

## What you need

- **Your own licensed install media.** The repositories contain no operating-system media, Apple
  firmware, Mac ROMs, kext binaries or golden images. Bring install CDs/DVDs or images you are
  licensed to use, and keep ROMs as host prerequisites (see
  [Configuration](/reference/configuration/#classic-mac-emulator-settings-vmctl_)). For what may be
  copied and shared, see [Licensing & sharing](/reference/licensing/).
- **A throwaway build VM.** A golden is built outside the workbench in a VM of its own, or in a
  throwaway clone of an existing golden. It is never changed in place: running instances are
  overlays on the old file.
- **The agent for that OS** from `vmctl-guest-agent` (the table below), and the matching `va1.py`
  next to it.
- **An isolated network** while you bake. VA1 has no login; keep TCP 9009 on the isolated VM network
  or a localhost forward.

## The common steps

The rebake procedure in `vmctl-guest-agent/hygiene/README.md` applies to every golden:

1. **New file, never in place.** Install the OS into a new disk, or clone the current golden into a
   throwaway instance, and make your changes there.
2. **Install the agent** for the family (below).
3. **Apply the hygiene.** `hygiene/hygiene-win10-11.bat` for Windows 10/11,
   `hygiene/hygiene-legacy-win.bat` for Windows 2000/XP/7/8.1, run elevated in the guest; the
   per-OS manual lists in the same README for Windows 98, Mac OS 9 and Mac OS X. The hygiene switches
   off sleep, screensaver, automatic updates and background churn; it does not change the look,
   the installed software or the patch level.
4. **No proxy setting** in the golden.
5. **Clean shutdown** with the OS's own method (the README lists it per OS).
6. **Flatten and seal:**

   ```sh
   qemu-img convert -O qcow2 <overlay> <new-file>.qcow2
   qemu-img check <new-file>.qcow2
   chmod 444 <new-file>.qcow2
   ```

   The result has no backing file. Name it `<name>-<YYYYMMDD>.qcow2` so the old file stays next to
   it.
7. **Register** it in the catalog and **run the acceptance test** (both below).

## Per family

| Family | Where | Build path |
|---|---|---|
| Windows 10, 11, 8.1, 7, 2000, 98 | `build-agentbox-iso.sh`, `win*/` | Build an agentbox ISO, insert it, run the installer in the guest. |
| Windows XP | repository README, "Windows installation" | Manual install. |
| Linux (Debian) | `build-debian-base.sh` | Offline bake with libguestfs. |
| Mac OS 9 | `mac9/deploy/` | Deliver the agent files, build the two startup apps. |
| 68k Mac, System 7.5.3 | `mac68k/golden/build_golden.py` | Scripted build in a pinned emulator image. |
| PowerPC Mac OS X 10.3 to 10.5 | `tiger/` | Install from DVD, then `install.sh`. |
| Mac OS X 10.6 | `snowleopard/` | Manual agent and LaunchAgent install. |
| Intel Mac OS X 10.7 to 10.13 | `macos-intel/` | OpenCore aux disk per version, then `install.sh`. |
| Amiga | `amiga/` | Heartbeat volume only, no agent. |

### Windows

`build-agentbox-iso.sh` assembles the agent payload for one OS into an ISO:

```sh
./build-agentbox-iso.sh <os> --stage <dir> --out <file.iso>
```

`<os>` is one of `win10`, `win11`, `win81`, `win7`, `win7-fresh`, `win2000`, `win98`. The ISO
carries the right agent variant, `rvmc-input.au3`, the OS's installer (`install-agentbox.cmd`, or
`.bat` for 98), the task XML where the variant has one, and a `VERSION` file that records the
variant, the VA1 protocol version and the source revision. No token or secret is needed.

`--stage` points at a folder with the installers that are not in git. The script expects:

| OS | Files in `--stage` |
|---|---|
| `win10`, `win11` | `python-3.12-amd64.exe` |
| `win81` | `python-3.12-amd64.exe`, `KB2999226-x64.msu` |
| `win7`, `win7-fresh` | `python-34.msi`, `autoit-setup.exe`, `wheels` |
| `win2000` | `python-27.msi`, `autoit-setup.exe` |
| `win98` | `Python25`, `AutoIt3.exe` |

Without `--stage` the script builds a repository-only ISO for inspection, which will not install.
For `win7-fresh` the agentbox ISO is payload only: its installer rides a separate unattend ISO, and
the output is named `agentbox.iso`.

Insert the ISO into the build VM as described in the OS's README (`win10/`, `win7/`, `win7-fresh/`,
`win2000/`, `win98/`) and run the installer in the guest. Every installer scans `D:` onward for the
agent and installs into `C:\rvmc`. GUI tools need an interactive logged-in
session, not session 0. Before sealing a Windows golden, open TCP 9009 in the guest firewall even
when virtio-serial is the main channel (hygiene README, "VA1 1.1 agent rebake checks").

**Windows XP** has no installer script in the repository. Python 3.4 is the ceiling. Install the
virtio-serial driver, copy `rvmc_agent.py`, `va1.py` and the input helper to `C:\rvmc`, and
autostart the agent in the interactive session:

```
pythonw C:\rvmc\rvmc_agent.py --virtio de.zkm.rvmc.agent.0
```

### Linux

```sh
./build-debian-base.sh <in.qcow2> <out.qcow2>
```

The script copies `<in>` to `<out>` and, with `virt-customize` (package `libguestfs-tools` on the
host), installs `qemu-guest-agent`, `python3`, `python3-pip`, `libmagic1` and `binutils`, uploads
`rvmc_agent.py`, `va1.py`, `agent-toolkit.txt` and `rvmc-agent.service`, installs the Python
toolkit and enables `qemu-guest-agent` and `rvmc-agent`. Add `<out>` to the catalog with
`agent: true`. The example catalog has no Linux golden: Linux can run on the host directly.

### Mac OS 9

`mac9/deploy/README.md` covers the MacPython 2.3.3 agent. Ship `va1.py`, `rvmc_va1.py`,
`rvmc_agent.py`, `rvmc_boot.py`, `rvmc_ctl.py`, `rvmc_faceless_main.py` and `rvmc_ctl_main.py`
together, with lowercase file names. For the first start, launch `rvmc_boot.py` through MacPython's
PythonInterpreter; `build_two_apps.py` then creates the faceless main and failsafe applications and
their Startup Items aliases. The main agent listens on TCP 9009, the failsafe on TCP 9611.

For a guest that already speaks VA1, `IP=<guest-address> ./deliver.sh` pushes the files, refreshes
the bytecode, reloads the main module and calls `hello`. The refresh procedure in the README then
runs `harden_pyc.py`, rebuilds both apps with `build_two_apps.py`, sets Energy Saver to Never,
shuts down through the Finder, flattens with `qemu-img convert -O qcow2` and verifies a throwaway
clone with `verify_golden.sh`. The network card must sit on the main PCI bus; the README gives the
required raw QEMU arguments.

### 68k Mac (System 7.5.3 on q800)

`mac68k/golden/build_golden.py` builds the golden end to end. It drives the guest through
vmctl-core's `Q800Backend`, the code rvmc runs, inside the emulator image the golden pins. It needs a
venv with vmctl-core installed, Docker, `qemu-system-m68k` 8.2 or later and `qemu-img`. Build the
agent first with `mac68k/build.sh`.

```sh
mac68k/build.sh
golden/build_golden.py --depot <depot-dir> --rom <ROM> --image <emulator-image> --out <dir> [--disk-mb 1024]
golden/verify_golden.py <dir> bootloop  --rom <ROM> --boots 50
golden/verify_golden.py <dir> snapshots --rom <ROM> --cycles 10
```

Inputs are checked by sha256: the System 7.5.3 CD from the media depot (`MANIFEST.yaml`), the agent,
IdleStop, the emulator image and the Quadra 800 ROM (`F1ACAD13`). The ROM is never written into any
output. The script initialises the PRAM for 32-bit addressing, partitions and formats the disk,
installs the system, copies the agent in with hfsutils, configures MacTCP and the Startup Items alias
through the agent, and writes `q800-753-agent-golden.qcow2`, `q800-753-pram.qcow2`,
`CHECKSUMS.sha256`, `manifest.json` and screenshots. It then verifies the result on throwaway
overlays.

### PowerPC Mac OS X (10.3 Panther, 10.4 Tiger, 10.5 Leopard)

`tiger/README.md` uses the QEMU screamer fork with one G4 CPU and gives the QEMU command. Create a
new disk (`qemu-img create -f qcow2 <disk>.qcow2 16G`, 32G for Leopard), install from your DVD, and
update before freezing (Panther to 10.3.9, Leopard to 10.5.8). Stage the agent files in the guest at
`/tmp/rvmcdl` and run, from a root shell:

```sh
/usr/bin/pmset -a sleep 0 displaysleep 0 disksleep 0
/bin/sh /tmp/rvmcdl/install.sh            # Tiger, Leopard
/bin/sh /tmp/rvmcdl/install.sh --panther  # Panther: StartupItem instead of launchd
```

Turn on automatic login and access for assistive devices through the GUI. Remove
`NetworkInterfaces.plist` before the clean shutdown so a clone's NIC comes up as `en0`. The README
marks the Panther and Leopard flows as not yet verified in a guest.

### Mac OS X 10.6 Snow Leopard

`snowleopard/README.md` lists the manual steps: copy `snowleopard_agent.py` as
`/Users/vmctl/sl_agent.py` with `va1.py` beside it, install `org.vmctl.rvmc-agent.plist` into
`/Users/vmctl/Library/LaunchAgents/` so the agent loads at GUI login (not over SSH, not as a root
LaunchDaemon), and set up auto-login. The 10.6 guest boots through an OpenCore aux disk.

### Intel Mac OS X 10.7 to 10.13

`macos-intel/README.md` is a build preparation: the recipes are not yet verified in a guest. Per
version:

1. Build an OpenCore aux disk from an extracted, working OpenCore EFI tree and a matching
   `ocvalidate`:

   ```sh
   python3 macos-intel/build-opencore.py <version> --efi <EFI-dir> --ocvalidate <ocvalidate> --output opencore-<version>.qcow2
   ```

   The builder refuses an existing output and validates the config before it writes.
2. Prepare the installer from a complete installer app with one of the README's recipes (A: 10.7
   and 10.8 full ESD; B: 10.9 to 10.12 reconstruction; C: 10.13 through `createinstallmedia` in a
   10.12 VM).
3. Boot on q35 with OVMF, the Penryn CPU and `isa-applesmc`; aux disk first, installer second, a
   new 64 GiB target third. Install, with the local account `vmctl`.
4. Clear the password, set auto-login and the hygiene settings as listed, copy `macos-intel/` and
   `snowleopard/` side by side into the guest and run `sh macos-intel/install.sh` as `vmctl`. It
   installs the Snow Leopard agent under `/usr/bin/python2.7` with a LaunchAgent.
5. Grant Accessibility as described for the version, run the acceptance checks in the README, then
   remove `NetworkInterfaces.plist`, shut down cleanly and flatten to a new file. Keep the matching
   aux disk.

### Amiga

There is no agent for AmigaOS, only a heartbeat. `python3 amiga/mkhb.py <dir>` writes a small `HB:`
boot volume that starts a counter in guest memory and then runs the work's own startup sequence.
Attach it read-only in the FS-UAE configuration with a higher boot priority than the work disk; the
README gives the lines.

## Register it in the catalog

rvmc reads its goldens from the catalog file named by `RVMC_CATALOG_PATH` (default
`bases/catalog.yaml` in the `research-vm-controller` checkout). The repository does not ship a live
catalog: copy `bases/catalog.example.yaml` to `bases/catalog.yaml` and adapt the entry of the same
family (Windows, PowerPC Mac OS 9, q800, Mac OS X with OpenCore, process backend). Relative disk paths
resolve against the catalog's folder. `snowleopard/catalog-entry.yaml` and `win11/catalog-entry.yaml`
in `vmctl-guest-agent` are entry proposals in the same format.

```yaml
bases:
- id: <id>
  name: <display name>
  path: <new-file>.qcow2      # relative to the catalog file's folder, or absolute
  os: <os label>              # picks the guest-OS module
  agent: true                 # only once the agent answers
  hw:
    disk_bus: ide
    nic_model: rtl8139
    video: qxl
    memory_mb: 2048
    vcpus: 2
  notes: '<how it was built, agent version, what was verified>'
```

- `path` and `hw.nvram` resolve against the catalog file's folder when relative.
- Per-artwork bases go into a work catalog (`RVMC_WORK_CATALOG_DIR`); there every `path` must be
  absolute.
- The `os` label picks the guest-OS module; see
  [Guest-OS modules](/reference/rvmc-features/#guest-os-modules-guestos) for the labels.
- Set `agent: true` only after the acceptance test passes.

## Acceptance

`scripts/golden_acceptance.py` in `research-vm-controller` boots a throwaway clone of each base and
measures it. It runs on the controller host and needs the local rvmc API, `pactl`/`parec`, `ffmpeg`
and `guestfish`/`hivexregedit`. Set `RVMC_API` (default `http://127.0.0.1:8000/api/v1`),
`RVMC_STATE_DIR` and `RVMC_CATALOG_PATH` to match the controller.

```sh
# first run for a base, after a human looked at the screenshot: store the baseline
python3 scripts/golden_acceptance.py --base <id> --accept
# every bake after that
python3 scripts/golden_acceptance.py --base <id> --idle 1500
# after reviewing a report's screenshots: adopt them as baselines
python3 scripts/golden_acceptance.py --base <id> --promote <report-dir>
```

| Check | Measures |
|---|---|
| `agent` | VA1 conformance suite (bases with `agent: true`). |
| `resolution` | Framebuffer size equals the baseline. |
| `desktop` | Screen after boot differs from the baseline desktop by less than 1 % of pixels. |
| `pointer` | An absolute move lands where the guest reports the cursor (Windows). |
| `sound` | A sound played in the guest reaches the monitor above -40 dB (bases with `sound:`). |
| `proxy` | No WinINET proxy in the golden's user hive (Windows; read offline). |
| `awake` | After `--idle` seconds the screen still matches the post-boot screen. |

A check that does not apply reports `skip` with a reason. Reports land in
`$RVMC_STATE_DIR/acceptance/reports/<stamp>/` (`report.md`, `report.json`, screenshots). Other
options: `--all` (every golden in the catalog), `--project` (default `test`), `--parallel`
(default `3`). The exit code is `0` only when no check failed; clones are destroyed even on failure.
A changed desktop fails the `desktop` check: look at the boot screenshot in the report before you
promote it as the new baseline.
