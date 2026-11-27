---
title: "Dependencies"
---

What you actually need, in tiers. Start at the core and add only what your use case requires.

## Core — the research workbench

- **1 process.** No database, no message broker.
- **Hard dependency for x86 goldens: libvirt / KVM.** rvmc clones and boots VMs through libvirt;
  that is the one thing it can't do without. Classic-Mac goldens need more, see
  [below](#classic-mac-goldens-extra-emulators).
- Runs single-user with `RVMC_AUTH_MODE=local` (see [Auth modes](/operations/auth-modes/)).

That's the whole floor for booting era-correct x86 machines.

## Classic-Mac goldens: extra emulators

The Windows and Intel Mac OS X (10.6) goldens run on the host's x86 QEMU through libvirt
(`RVMC_EMULATOR`, default `/usr/bin/qemu-system-x86_64`). The classic-Mac goldens need emulators
that a distribution QEMU does not provide. Which one a golden uses is set per base in the catalog
(`bases/catalog.yaml`, keys under `hw`):

| Golden family | Catalog keys | Emulator | How to provide it |
|---------------|-------------|----------|-------------------|
| PowerPC Mac (`machine: mac99`: Mac OS 9.2.2, Mac OS X Tiger) | `hw.emulator` = path of the binary, e.g. `/opt/qemu-screamer/bin/qemu-system-ppc` | `qemu-system-ppc` with the Screamer onboard-audio device (not in upstream QEMU) | **Host build.** These guests run under host libvirt. vmctl-core `emulators/qemu-ppc-screamer/` is a Docker build that only compiles; extract the install prefix onto the host (it installs to a versioned `/opt/qemu-screamer-<version>`) and point `hw.emulator` at its `bin/qemu-system-ppc`; a symlink `/opt/qemu-screamer` to the current build keeps the catalog path stable across upgrades. |
| 68k Mac (`backend: q800`: Quadra 800 with System 7.5.3) | `hw.emulator_image` (registry reference) and `hw.emulator_image_id` (image id that runs) | `qemu-system-m68k -M q800` with the vmctl patches, run as a process with QMP and VNC (libvirt does not run m68k domains) | **Container image.** The catalog pins `harbor.zkm.de/mutech/vmctl-emu/qemu-m68k:11.1.1-zkm2`; build it yourself from vmctl-core `emulators/qemu-m68k/`. rvmc starts it with `RVMC_DOCKER_CMD` (or `VMCTL_DOCKER_BIN`). With no image set, the host's `qemu-system-m68k` (`VMCTL_QEMU_M68K_BIN`) is used. |

A golden pins the emulator image id it was built and verified on, so older goldens keep their own
QEMU. Build instructions and the host runtime libraries are in the header of each `Dockerfile`.

**The Apple ROM is a host prerequisite and is never shipped**, not in a golden, a bundle or an
emulator image. Put your own ROM on the host and point the setting at it:

- `VMCTL_ROM_68K` for the `q800` backend (and Basilisk II); the catalog pins its checksum
  (`hw.rom_checksum`, `hw.rom_sha256`).
- `VMCTL_NEWWORLD_ROM` / `VMCTL_OLDWORLD_ROM` for the SheepShaver backend.

A base can also set its own path with `hw.rom`. The PowerPC `mac99` goldens boot with OpenBIOS and
need no Mac ROM. Without a required ROM the backend refuses to start. See
[Configuration reference](/reference/configuration/#classic-mac-emulator-settings-vmctl_).

## + Docker — helper services

- **code-server** (in-workbench editing) and the **wayback-cache proxy** (serve archived responses
  to a guest that expects a dead server) run as containers.
- Add Docker only if you want these.

### Wayback cache proxy image

rvmc starts one wayback cache proxy per project from the image in `RVMC_WBC_IMAGE`. The setting is
empty by default; build the image yourself from
[github.com/zkmkarlsruhe/wayback-cache-proxy](https://github.com/zkmkarlsruhe/wayback-cache-proxy)
and push it to a registry your host can pull from:

```bash
git clone https://github.com/zkmkarlsruhe/wayback-cache-proxy
cd wayback-cache-proxy
docker build -t <registry>/wayback-cache-proxy:<tag> proxy/
docker push <registry>/wayback-cache-proxy:<tag>
```

Then set `RVMC_WBC_IMAGE=<registry>/wayback-cache-proxy:<tag>` (a `@sha256:` digest pins it).
rvmc runs this image with `python -m wayback_proxy --config /app/config.yaml`; the proxy serves
its own landing and admin pages on `RVMC_WBC_PORT`.

`admin_service/` has its own `Dockerfile` (`docker build -t <registry>/wayback-cache-admin:<tag>
admin_service/`) for a standalone admin service. rvmc does not start it; it is only needed for the
repository's own `docker-compose.yml` setup.

The two other containers of the stack are public images and need no build:
`RVMC_WBC_REDIS_IMAGE` (default `redis:7-alpine`, the cache backend, always started) and
`RVMC_WBC_PYWB_IMAGE` (default `webrecorder/pywb:latest`, WARC replay, started only when the
project archives).

## + An OpenAI-compatible endpoint — the AI

- The autopsy analyst and the rvmc chat agent need an LLM. Provide **your own** OpenAI-compatible
  endpoint + key (cloud, or a local Ollama/vLLM). See [Bring your own AI](/guides/bring-your-own-ai/).
- No AI, no analysis or agent — but the manual VM workbench still works.

## + Autopsy — PostgreSQL

- The autopsy service analyzes bundles as **jobs**, and its job runner uses a **PostgreSQL-backed
  queue** (a `SELECT … FOR UPDATE SKIP LOCKED` claim loop — no Redis/broker needed).
- So enabling autopsy adds **PostgreSQL** to the requirements.
- Storage for artifacts is pluggable: local filesystem or an artwork drive. An S3 backend is not implemented.

## + Multi-tenant server — the full edge

For a shared, internet-reachable deployment (`RVMC_AUTH_MODE=forward`):

- **Traefik** (the reverse proxy / edge) + **Authentik** (OIDC forward-auth), and Authentik's own
  **Postgres + Redis**.
- This is the ZKM production posture; skip it entirely for solo self-hosting.
- Setup: [Multi-tenant server](/operations/multi-tenant/).

## Summary

| Tier | Adds | Needed for |
|------|------|-----------|
| Core | libvirt/KVM | booting x86 VMs (single-user) |
| + Classic Mac | screamer `qemu-system-ppc` (host build), `qemu-m68k` image + Docker, your own Apple ROM | PowerPC and 68k Mac goldens |
| + Docker | Docker | code-server, wayback-cache |
| + AI | OpenAI-compatible endpoint + key | autopsy analysis, agent |
| + Autopsy | PostgreSQL | analyzing bundles as jobs |
| + Multi-tenant | Traefik + Authentik (+ PG/Redis) | shared internet deployment |

Language runtimes: rvmc and autopsy are Python services with a React SPA for the workbench UI;
exact versions are pinned per repo (see each repo's `pyproject.toml` / `package.json`).
