---
title: "Self-host quickstart"
---

You can run the whole thing yourself. This is the minimal single-user path — no multi-tenant auth,
no cloud. You bring a Linux box with virtualization and your own AI key.

> This is a quickstart map, not a line-by-line installer. Exact commands live in each published
> repo's README on [github.com/zkmkarlsruhe](https://github.com/zkmkarlsruhe) and in
> [Install & deploy](/operations/install-and-deploy/).

## What you need

- **Linux with KVM/libvirt** — the one hard dependency of the workbench core.
- **Your own AI** — an OpenAI-compatible endpoint + key (cloud or a local Ollama/vLLM). See
  [Bring your own AI](/guides/bring-your-own-ai/).
- For the **autopsy** service: **Docker + Docker Compose** (the easy path — it brings up PostgreSQL,
  the API and a runner for you). Autopsy's own AI endpoint is **optional**: without one it produces a
  complete deterministic report; with one it adds the AI analyst.

See [Dependencies](/operations/dependencies/) for the full tiered picture.

## 1. The research workbench (rvmc), single-user

rvmc runs as one process — no database, no message broker; the one hard dependency is
libvirt/qemu-KVM. For solo self-hosting, use **local auth mode** — a single owner, no Authentik,
no OIDC, no auth database:

```bash
# get the workbench with its shared lib (vmctl-core) as a sibling submodule
git clone --recurse-submodules https://github.com/zkmkarlsruhe/vmctl
cd vmctl/research-vm-controller

# deps: libvirt + qemu/KVM on the host, plus Poetry and Node 20+
poetry install                      # installs vmctl-core (../vmctl-core path dep) + the controller
( cd web && npm ci && npm run build )   # builds the SPA into rvmc/static/ (served by the API)

# the catalog: the repo ships an example, rvmc reads bases/catalog.yaml
cp bases/catalog.example.yaml bases/catalog.yaml

# run in single-user mode: every request is the local owner, no Authentik, no login
RVMC_AUTH_MODE=local poetry run rvmc serve     # http://127.0.0.1:8000
```

That's the keystone that makes rvmc fork-and-run. The default mode is `forward` (hardened
multi-tenant behind a reverse proxy) — see [Auth modes](/operations/auth-modes/). Point it at
your golden-image storage and your libvirt.

### Environment for a first run

rvmc reads `RVMC_*` variables from the environment or from a `.env` file in the directory you
start it in. It reads no `rvmc.yaml`. For a first single-user run:

| Variable | Set to | Why |
|----------|--------|-----|
| `RVMC_AUTH_MODE` | `local` | Required. The default `forward` answers every request without proxy headers with `401`. |
| `RVMC_STATE_DIR` | a folder with room for overlays | Optional. Default `.rvmc` in the start directory. |
| `RVMC_CATALOG_PATH` | your catalog | Optional. Default `bases/catalog.yaml`, the copy made above. |
| `RVMC_LIBVIRT_URI` | your libvirt | Optional. Default `qemu:///system`. |

Only needed for the optional parts:

- code-server or the wayback cache in a project: Docker, `RVMC_TRAEFIK_DYNAMIC_DIR` (no default;
  without it the project's route cannot be written) and, for the wayback cache, `RVMC_WBC_IMAGE`
  (no default; see [Dependencies](/operations/dependencies/#wayback-cache-proxy-image)).
- MCP endpoints: `RVMC_MCP_TOKEN` (empty = not mounted).
- AI chat and agent: `RVMC_OWUI_URL`, `RVMC_LLM_URL`, `RVMC_AGENT_MODEL` and the code-server model
  aliases (all empty by default). See [AI configuration](/operations/ai-configuration/).

All settings: [Configuration reference](/reference/configuration/).

### A bootable golden

rvmc boots only what its catalog lists:

- **Catalog file.** `RVMC_CATALOG_PATH`, default `bases/catalog.yaml` relative to the directory you
  start rvmc in. The repository ships `bases/catalog.example.yaml` instead of a live catalog: copy
  it to `bases/catalog.yaml` and keep only the bases you have disks for. Each entry names a base
  `id`, its `os` label, the disk `path` and the `hw` settings.
- **Disk paths.** A relative `path` resolves against the catalog file's folder, so the qcow2
  files can sit next to the catalog. Per-artwork bases kept outside git go into
  `RVMC_WORK_CATALOG_DIR` and need absolute paths.
- **Where goldens come from.** The repository ships the catalog entries, not the disk images.
  Goldens with a proprietary operating system are not shared: you build them from your own
  installation media and licence, following the shared recipes. See
  [Goldens & guest agents](/reference/goldens-and-guest-agents/) and
  [Licensing & sharing](/reference/licensing/).
- **Classic-Mac goldens** need extra emulators and a host ROM; see
  [Dependencies](/operations/dependencies/#classic-mac-goldens-extra-emulators).

Then `rvmc vm start --project <pid> --base <id>` (or the web app) clones and boots it. See the
[rvmc command line](/reference/rvmc-cli/).

## 2. The autopsy service

Autopsy analyzes bundles as jobs. The easy path is Docker Compose — clone the superset recursively
and bring the stack up (it provisions Postgres + the API + a runner for you):

```bash
git clone --recurse-submodules https://github.com/zkmkarlsruhe/vmctl.git
cd vmctl/artwork-autopsy
cp .env.example .env          # works as-is: default runs deterministic-only (no AI key needed)
./docker/vendor-core.sh       # copy the sibling vmctl-core into the build context (the image needs it)
docker compose up -d --build  # db (Postgres) + api + runner on http://localhost:8099
```

`make up` runs both steps in one go (in the foreground, without `-d`).

**AI is optional.** The default `.env` uses the sentinel key `sk-nokey` and produces a complete
deterministic report (formats, run-graph, entry point, dead-endpoint flags) — no LLM calls. To add
the AI analyst, set a reachable endpoint + real key in `.env`
(`AUTOPSY_LLM__BASE_URL`, `AUTOPSY_LLM__API_KEY`, and the `analysis/*` aliases — see
[Bring your own AI](/guides/bring-your-own-ai/)).

Prefer bare processes? Run your own PostgreSQL, set `AUTOPSY_JOBSTORE__DATABASE_URL`, and start the
API + a `autopsy runner`; or analyze one bundle without the queue via `autopsy analyze --no-llm <zip>`.
See the autopsy README and [Configuration reference](/reference/configuration/).

## 3. Analyze and run

Upload an artwork (or point the CLI at a bundle), let the autopsy run — confirming the preflight
checkpoint if it asks — then clone the suggested golden(s) in the workbench and boot the work.

## Running fully offline

Use a **local model** (Ollama/vLLM) as your AI endpoint and everything stays on your machine — no
external calls, no per-token cost. Golden images and captured archives are local too. This is the
air-gapped conservation setup.

## Where to go deeper

- [Install & deploy](/operations/install-and-deploy/)
- [Auth modes](/operations/auth-modes/)
- [AI configuration](/operations/ai-configuration/)
- [Dependencies](/operations/dependencies/)
