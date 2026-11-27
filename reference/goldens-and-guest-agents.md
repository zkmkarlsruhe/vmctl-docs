---
title: "Golden base images & the in-guest agent"
---

Two things make the workbench able to boot a work on the machine of its own time and then act
*inside* that machine: the **golden base images** it clones, and the **in-guest agent** every
golden carries. This page is the reference for both.

## Golden base images

A **golden** is a clean, licensed, fully prepared base virtual machine that the workbench clones —
never boots directly. Each golden is:

- **Clean and conservation-grade.** A single passwordless administrator with autologon, no named
  user profile, temp and recycle cleared, force-off-safe (a clone that loses power doesn't disk-scan
  on next boot). The goal is a neutral era-correct machine, not someone's working desktop.
- **Immutable.** A clone is a copy-on-write overlay on top of the read-only golden. Cloning is
  instant and near-zero-disk; resetting a clone to pristine is delete-and-re-clone.
- **Agent-equipped.** Every usable golden ships a reachable in-guest agent (see below). This is a
  hard requirement — a golden that can't carry an agent for its OS is not considered done, and that
  gap is called out rather than hidden.

Each golden also records the hardware hints needed to boot that guest correctly — disk bus, NIC
model, display, clock, and so on — because a 2001 Windows guest and a modern Linux guest want very
different virtual hardware. The workbench renders those hints into each clone's VM definition
automatically.

### The span of supported systems

The catalog reaches deliberately far back, because born-digital art does. Broadly:

- **Modern Windows** — Windows 11, Windows 10, Windows 8.1. Modern user-account and driver model;
  the agent runs elevated.
- **Legacy Windows** — Windows 7, Windows XP, Windows 2000, down to **Windows 98 SE**. The further
  back you go, the more the machine constrains what's possible — see the transport and capability
  notes below.
- **Classic and early Mac** — **Mac OS 9.2.2** (PowerPC) and early Mac OS X: **Mac OS X 10.4 Tiger**
  (PowerPC) and **Mac OS X 10.6 Snow Leopard** (Intel). The PowerPC guests run under a QEMU fork;
  the Intel macOS guest boots via an OpenCore loader.
- **68k Mac** — **System 7.5.3** on an emulated Quadra 800 (`q800`), with its own agent,
  `rvmc-agent-68k`.
- **Intel Mac OS X 10.7 to 10.13** — build recipes in `vmctl-guest-agent/macos-intel/`: one
  OpenCore aux disk per version (`build-opencore.py`), installer-media recipes, and an installer for
  the Snow Leopard agent under the system's Python 2.7. Each version runs on q35 with OVMF, a Penryn
  CPU and `isa-applesmc`. These are build preparations: the recipes are not yet verified in a guest
  and the catalog has no entries for them.
- **Linux** — `build-debian-base.sh` bakes the main agent, `qemu-guest-agent` and a systemd unit
  into a Debian image. The example catalog carries no Linux golden: a Linux system can run on the
  host directly.

The Windows 7, 8.1, 10 and 11 goldens are activated with a volume licence.

Some of these are more finished than others, and the catalog is honest about it. A few goldens are
production-solid; a few are works in progress where, for example, period networking or a fully
working agent transport is still being finalised. Treat the catalog's own per-base notes and the
`agent` flag as the source of truth for what a given base can actually do today.

To build a golden of your own and register it in the catalog, see
[Build a golden](/guides/build-a-golden/).

## The in-guest agent

The **agent** (the "agentbox") is a small program that runs *inside* the guest and lets the
controller — and an AI driving it — operate the machine from the outside. The host sends it one
call at a time and gets one reply back, over a single wire format called **VA1**. It is baked into
every agent-capable golden and autostarted into an interactive desktop session at boot.

### What it does

Depending on what the guest OS allows, the agent can:

- **Files** — read, write, delete, and list files inside the guest.
- **Run a program** — launch the entry point or an installer, and walk an installer's
  Next / Next / Finish wizard.
- **Screenshot** — capture the guest's screen from inside (GDI), catching layered windows a host-side
  capture can miss.
- **Shell and Python** — run a shell command or a Python snippet in the guest, where the OS supports
  it.
- **Inspect and drive** — list processes and windows, send keystrokes, click, read and write the
  registry, kill a process, read the event log.

On the oldest guests some of these degrade honestly rather than pretending to work. Windows 98, for
instance, has no `tasklist`/`taskkill`, no `reg.exe`, and a broken subprocess path, so process
control and registry tools return clean errors while file, screenshot, and system-info tools keep
working. The workbench exposes a per-instance capability list so you (or the agent) can check what a
given guest actually supports before assuming a tool works.

### How the host talks to it

VA1 (contract version 1.1) is the same on every guest and every channel. Each message is a short
text header followed by a body: a request ID, the message type (call, success reply, error reply),
the body length and a CRC-32 checksum. A frame damaged on a noisy serial line is detected and
dropped, and the next frame is read cleanly. Files and screenshots travel as raw bytes, not
re-encoded; text is sent in the guest's own character set, which the agent announces once in its
`hello` reply and the host converts. A retried call with the same request ID gets the stored reply
instead of running the tool twice, and a `ping` is answered even while another call is running.

The same frames run over three kinds of channel:

1. **virtio-serial.** A **host-only** serial channel between the host and the guest — there's no
   listener the artwork or its network can see, and it works with the guest's networking turned
   completely off, which is the safe default for reviving a work that phones home. It is available
   on Windows XP and later with the virtio-serial driver. The agent can open several of these
   channels at once, so a heavy operation (say, driving an installer) can't block a health check
   or a log read.
2. **TCP port 9009.** Every guest with a TCP stack listens on port 9009 on its network card, and the
   host connects to the guest's address. The installer opens the guest firewall for this port.
   Mac OS 9 runs a second, independent VA1 listener on **TCP port 9611**: the recovery agent
   (`rvmc_ctl.py`), a separate process with no dependency on the main agent. It answers `hello`
   and `ping` and offers `restart` and `shutdown` of the guest, so a guest whose main agent hangs
   can still be restarted. It is unauthenticated like port 9009.
3. **Serial line.** For guests without networking — the 68k Mac uses its printer port.

VA1 has **no token, no login and no encryption**: anyone who can reach the agent can use it, with
the rights of the agent process. Access control happens at the host — keep port 9009 inside the
instance's own network and keep the virtio-serial and serial endpoints reachable only by the
controller. There is no outbound polling and no HTTP. Goldens baked with an older agent need a
rebake; there is no compatibility mode for the previous wire.

The host checks every running instance with a `ping` to its agent every 10 seconds, and sends a
fresh `ping` whenever the instance status is requested.

### One agent, ported across the ages

The agent isn't one binary. It's one wire contract with per-OS variants, because the interpreters
available shrink dramatically as you go back in time. Every variant ships its own copy of the same
VA1 code. The variants are:

- **Main** — Python 3.4 and up (Windows XP is the 3.4 ceiling) through modern Python on current
  Windows; also runs on Linux. Serves virtio-serial and TCP side by side.
- **Windows 2000** — a Python 2.7 variant.
- **Windows 98 SE** — a Python 2.5 variant, TCP only.
- **Mac OS X 10.4 Tiger** — a Python 2.3 variant.
- **Mac OS X 10.6 Snow Leopard** — a Python 2.6 variant.
- **Intel Mac OS X 10.7 to 10.13** — the same Snow Leopard variant, run under the system's
  Python 2.7 (`macos-intel/install.sh`). Its `hello` reports `1.0.0-snowleopard`; `os_version`
  tells the releases apart.
- **Mac OS 9** — a MacPython 2.3 variant, the *last* classic-Mac Python; that vintage forbids
  conveniences as basic as the `X if C else Y` conditional expression, so its code is written to a
  strict 2.3 dialect.
- **68k Mac** — `rvmc-agent-68k`, a small C program for System 7 with no interpreter at all, reached
  over TCP or the printer-port serial line. The same binary also runs on PowerPC Mac OS 8.6 and 9.

A separate **Amiga** variant is only a heartbeat: it shows from inside guest memory that the system
is still scheduling tasks, and offers none of the tools above.

All tool variants answer the same commands over the same wire, so the controller drives a 1998 machine and
a 2023 machine through one interface. The oldest guests simply advertise a smaller set of
capabilities — which the workbench respects rather than working around.

### Accepting a golden: VA1 conformance

Run the host-side conformance suite against the live agent before a golden enters the catalog.
With `vmctl-core` installed on the host, for example:

```sh
python -m vmctl_core.agentwire.conformance 127.0.0.1:9009
python -m vmctl_core.agentwire.conformance unix:/run/vm/lane.0 --second unix:/run/vm/lane.1
```

Replace these example endpoints with the guest's reachable TCP address or its host-side channel
sockets. The suite uses the guest's `hello temp` directory by default; `--scratch` overrides it
with an existing directory in the guest's native path syntax. It removes only its own files.
It checks hello fields and charset, error codes, recovery after bad CRCs or garbage, replay across
streams, `busy` and `ping` during a running call, all 256 byte values, high-byte filenames, files
larger than `max_frame`, reassembled screenshot headers and every advertised tool. It prints
**PASS / FAIL / SKIP** with totals and exits with status 1 on any failure.

Run it twice: once against a read-only boot of the golden file, and once against a clone that
rvmc created from the catalog entry. Only the clone has the production network card, MAC address
and PCI path, so a golden can pass in its own boot and still fail in every clone. Two failures of
this kind were found in November 2026:

- A Mac OS X golden had `en0` bound to the network card of the bake run in
  `/Library/Preferences/SystemConfiguration/NetworkInterfaces.plist`. In a clone the card became
  `en1` without a network service, so the guest sent no packets and got no DHCP lease. Remove
  that file from the golden after the final clean shutdown.
- On Windows XP, vioser refused a single `WriteFile` above about 512 KiB
  (`ERROR_NO_SYSTEM_RESOURCES`, 1450), which dropped every full-screen screenshot of a busy
  desktop. The agent now writes in 64 KiB chunks. Test screenshots on a full, busy screen, not
  only on an idle desktop.
