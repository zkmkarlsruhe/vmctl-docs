---
title: "Configuration reference"
---

The most-used environment variables for both services. Each repo's README and settings module is the
authoritative, current list — this is the working subset. Nested settings use `__` (double
underscore).

## rvmc (research workbench)

rvmc reads its settings from environment variables with the prefix `RVMC_` and from a `.env` file
in the working directory (`rvmc/config.py`, class `RvmcConfig`). The variable name is the setting
name in upper case: `state_dir` is `RVMC_STATE_DIR`. rvmc has no nested settings. List values are
given as a JSON array, for example `RVMC_ADMIN_GROUPS='["rvmc-admin","staff"]'`. Relative paths
resolve against the directory `rvmc serve` is started in, except `RVMC_PLUGINS_DIR`, which is made
absolute at start.

### Storage and catalog

| Variable | Default | Meaning |
|----------|---------|---------|
| `RVMC_STATE_DIR` | `.rvmc` | Where the registry, instance overlays, rendered domain XML, bug reports and other runtime state live. |
| `RVMC_CATALOG_PATH` | `bases/catalog.yaml` | The base-image catalog. Relative disk paths inside it (`path`, `hw.nvram`) resolve against this file's folder. |
| `RVMC_WORK_CATALOG_DIR` | empty (none) | Extra catalogs for per-artwork work bases, kept outside git. Every `*.yaml` in this folder is loaded after the main catalog, in name order. Each base's `path` must be absolute (a relative one fails the load); any other relative path would resolve against the main catalog's folder, so use absolute paths throughout. A base `id` that already exists in an earlier catalog fails the load with an error. Changes are picked up without a restart. |
| `RVMC_PLUGINS_DIR` | `rvmc-plugins/` next to the rvmc checkout | The global plugin folder: one subfolder per plugin, each with a `manifest.yaml`. `rvmc plugin new` scaffolds here. |
| `RVMC_DRIVES_ROOT` | empty (`<state_dir>/drives`) | Root of the per-artwork drives: one folder per project with the original files, helpers and every stage's output. |
| `RVMC_SPAWNER_WORK_DIR` | empty (`<state_dir>/projects`) | Work folder of the per-project container spawner. |

### Web server and screen

| Variable | Default | Meaning |
|----------|---------|---------|
| `RVMC_API_HOST` | `127.0.0.1` | Listen address of `rvmc serve` (also `--host`). |
| `RVMC_API_PORT` | `8000` | Listen port (also `--port`). |
| `RVMC_WEBSOCKIFY_PORT` | `6080` | Port of the noVNC websocket proxy. |
| `RVMC_WEBSOCKIFY_LISTEN` | `127.0.0.1` | Listen address of the websocket proxy. |
| `RVMC_EXPOSE_DOCS` | unset | `1` turns on `/docs`, `/redoc` and the full `/openapi.json`. Read directly from the environment (not from `.env`). See [rvmc HTTP API](/reference/rvmc-api/#live-openapi-and-swagger). |

### Authentication and access

| Variable | Default | Meaning |
|----------|---------|---------|
| `RVMC_AUTH_MODE` | `forward` | `local` (single user, no identity provider) or `forward` (Authentik forward-auth). Any value other than `local` counts as `forward`. See [Auth modes](/operations/auth-modes/). |
| `RVMC_PROXY_SECRET` | empty | Shared secret the trusted reverse proxy sends in `X-RVMC-Proxy`. In `forward` mode, identity headers are trusted only when it matches; empty means every forward-auth request is `401`. |
| `RVMC_ADMIN_GROUPS` | `["rvmc-admin"]` | Groups that make a user a global admin. |
| `RVMC_OWNER_GROUPS` | `["rvmc-owner"]` | Groups that make a user the owner (all projects, all operations). |
| `RVMC_GUEST_NETWORK_CIDRS` | `["192.168.122.0/24"]` | Guest networks whose requests may reach a plugin's backend request handler under `/plugins/…` without authentication. Takes a JSON array or a comma-separated list, e.g. `10.0.0.0/8,192.168.122.0/24`. |
| `RVMC_MCP_TOKEN` | `changeme-mcp-token` | Shared token for the MCP endpoints (`X-RVMC-MCP-Token`). While it has the default value, no MCP endpoint is mounted. |
| `RVMC_AUTHENTIK_URL` | empty | Base URL of the Authentik admin API (project provisioning, group lookups). |
| `RVMC_AUTHENTIK_HOST` | empty | `Host:` header for that API. |
| `RVMC_AUTHENTIK_TOKEN` | empty | Authentik admin API token. |
| `RVMC_AUTHENTIK_EXTERNAL_HOST` | empty (`https://app.<stack_domain>`) | Public origin the project routes live under. |
| `RVMC_STACK_DOMAIN` | `vmctl.local` | Domain the stack routes on (`auth.`, `chat.`, `llm.`, `app.<domain>`); used by the `/etc/hosts` helper. |

### libvirt, network and guests

| Variable | Default | Meaning |
|----------|---------|---------|
| `RVMC_LIBVIRT_URI` | `qemu:///system` | libvirt connection. |
| `RVMC_NETWORK` | `default` | Shared libvirt network, used when per-project networks are off. |
| `RVMC_EMULATOR` | `/usr/bin/qemu-system-x86_64` | Default QEMU binary. A base can override it with `hw.emulator` in the catalog. |
| `RVMC_PER_PROJECT_NET` | `true` | Each project's guests join their own isolated libvirt network, so guests of different projects cannot reach each other. `0` turns this off. |
| `RVMC_MAC9_NET_BRIDGE` | `virbr0` | Bridge the Mac OS 9 tier uses (the shared libvirt NAT bridge). |
| `RVMC_AGENT_TCP_PORT` | `9009` | TCP port of the in-guest agent. |
| `RVMC_AGENT_HEARTBEAT_INTERVAL` | `10.0` | Seconds between agent pings to each running instance; `0` is off. |
| `RVMC_AGENT_UNREACHABLE_MISSES` | `3` | Missed pings before the agent counts as unreachable; fewer read as "slow". |
| `RVMC_GUEST_CALL_MAX_ATTEMPTS` | `2` | Attempts for one agent call. |
| `RVMC_GUEST_CALL_RETRY_BACKOFF` | `0.25` | Seconds between those attempts. |
| `RVMC_GRACEFUL_STOP_TIMEOUT` | `90.0` | Seconds to wait for a clean guest shutdown before the hard power-off. |
| `RVMC_FILES_MAX_MB` | `512` | Size cap for host-side uploads and for a file pulled out of a guest. |
| `RVMC_FILES_CHUNK_KB` | `128` | Bytes per agent read/write call in a chunked file transfer. |

### Host tools and containers

| Variable | Default | Meaning |
|----------|---------|---------|
| `RVMC_DOCKER_CMD` | `docker` | How rvmc calls Docker. Also used for the m68k emulator containers unless `VMCTL_DOCKER_BIN` is set. |
| `RVMC_SUDO_CMD` | `sudo -n` | Prefix for root-only host calls (iptables, root-owned logs). |
| `RVMC_CODE_SERVER_IMAGE` | `codercom/code-server:latest` | Image of the per-project code-server. |
| `RVMC_STACK_NETWORK` | `vmctl_default` | Docker network the reverse proxy is on. |
| `RVMC_TRAEFIK_CONTAINER` | `vmctl-traefik-1` | Reverse-proxy container that is connected to each project network. |
| `RVMC_TRAEFIK_DYNAMIC_DIR` | `deploy/traefik/dynamic` | Where the spawner writes per-project routes. |
| `RVMC_JANITOR_MIN_AGE_MIN` | `30` | `docker-cleanup` skips per-project containers younger than this (minutes). |

### Connected services and AI

| Variable | Default | Meaning |
|----------|---------|---------|
| `RVMC_AUTOPSY_URL` | empty (analysis off) | Base URL of the autopsy service rvmc sends artworks to and reads reports from. |
| `RVMC_CATALOG_URL` | empty (link off) | Base URL of the exhibition catalog service; bundle lists then carry a download link. |
| `RVMC_OWUI_URL` | empty (chat off) | Chat service (Open WebUI) the project chat uses. |
| `RVMC_OWUI_API_KEY` | empty | Service key for that chat service. |
| `RVMC_OWUI_ROLE_SYNC_INTERVAL` | `120` | Seconds between chat-role syncs from Authentik groups; `0` is off. |
| `RVMC_LLM_URL` | empty (`https://llm.<domain>/v1`) | OpenAI-compatible endpoint for the rvmc agent and code autocomplete. |
| `RVMC_LLM_KEY` | empty | Fallback key for that endpoint (the project's group key is used first). |
| `RVMC_AGENT_MODEL` | site model alias | Model alias the rvmc agent drives. |
| `RVMC_CODE_AI_ENABLE` | `true` | Pre-configure a coding assistant in each project's code-server. |
| `RVMC_CODE_AI_EXTENSION` | `Continue.continue` | Open VSX id of that extension. |
| `RVMC_CODE_AI_CHAT_MODEL` | site model alias | Model alias for chat/edit in code-server. |
| `RVMC_CODE_AI_AUTOCOMPLETE_MODEL` | site model alias | Model alias for autocomplete. |
| `RVMC_CODE_AI_OWUI_PANEL` | `true` | Add a chat panel to code-server. |

The model defaults are aliases of the ZKM gateway; set your own. See
[AI configuration](/operations/ai-configuration/).

### Wayback cache and guest web access

| Variable | Default | Meaning |
|----------|---------|---------|
| `RVMC_WBC_IMAGE` | pinned `harbor.zkm.de/mutech/wayback-cache-proxy` image (version and digest) | Image of the per-project wayback-cache proxy. |
| `RVMC_WBC_REDIS_IMAGE` | `redis:7-alpine` | Cache backend image. |
| `RVMC_WBC_PYWB_IMAGE` | `webrecorder/pywb:latest` | Image that replays the project's WARC files. |
| `RVMC_WBC_PORT` | `8888` | Proxy and admin UI port inside the stack. |
| `RVMC_WBC_PYWB_PORT` | `8080` | pywb replay port inside the stack. |
| `RVMC_WBC_PLUGIN_BASE_URL` | `http://host.docker.internal:8000/_plugin` | Where the proxy reaches rvmc's plugin backends. |
| `RVMC_WBC_TARGET_DATE` | `20010911` | Default snapshot date (`YYYYMMDD`). |
| `RVMC_WBC_ACCESS_MODE` | `open` | `open` or `allowlist`. |
| `RVMC_WBC_SPEED` | `56k` | Throttle: `14.4k`, `28.8k`, `56k`, `isdn`, `dsl`, `none`. |
| `RVMC_WBC_SPEED_USER_OVERRIDE` | `true` | Visitors may change the speed. |
| `RVMC_WBC_HTTPS` | `true` | Terminate TLS at the proxy with a per-project root CA, installed into the guest. |
| `RVMC_WBC_GUEST_DISABLE_HSTS` | `true` | Turn off HSTS in the guest's Firefox. |
| `RVMC_WBC_GUEST_RELAX_TLS` | `true` | Allow old TLS and mixed content in the guest's Firefox. |
| `RVMC_WBC_AUTO_ENABLE` | `false` | Enable a wayback cache for every new project. The admin setting in `state/wbc-global.json` takes precedence once written. |
| `RVMC_WBC_GUEST_GATEWAY` | `192.168.122.1` | Gateway address the guest reaches the proxy on. |
| `RVMC_WBC_HOST_PORT_BASE` | `28800` | First published per-project proxy port. |
| `RVMC_WBC_HOST_PORT_SPAN` | `1000` | Range the per-project ports wrap in. |
| `RVMC_WBC_TRANSPARENT_ENABLE` | `true` | Run the transparent listener that catches guest traffic at the host firewall. |
| `RVMC_WBC_TRANSPARENT_PORT` | `28700` | Port the redirected guest `:80` lands on. |
| `RVMC_WBC_TRANSPARENT_PORTS` | `["80"]` | Guest destination ports that are redirected. |
| `RVMC_WBC_TRANSPARENT_CONNECT_TIMEOUT` | `20.0` | Upstream connect timeout (seconds). |
| `RVMC_WBC_TRANSPARENT_TLS_PORT` | `28701` | Port for redirected `:443`. |
| `RVMC_WBC_TRANSPARENT_TLS_IDLE_TIMEOUT` | `300.0` | Idle timeout of a TLS connection (seconds). |
| `RVMC_ROUTER_GATEWAY_ENABLE` | `true` | Run the in-process front-door router. |
| `RVMC_ROUTER_GATEWAY_PORT` | `28080` | Port of that router. |
| `RVMC_ROUTER_PRIMARY` | `false` | Send redirected guest traffic to the router first (plugins, then the proxy). |
| `RVMC_WEBSTORE_ENABLE` | `true` | Serve the [guest web store](/reference/rvmc-features/#guest-web-store) at `http://vmctl.local/`. |
| `RVMC_WEBSTORE_HOSTNAME` | `vmctl.local` | Host name added to the libvirt DNS. |
| `RVMC_WEBSTORE_BIND_IP` | `192.168.122.1` | Address the web store listens on. |
| `RVMC_WEBSTORE_PORT` | `18080` | Port the web store listens on. |
| `RVMC_WEBSTORE_REDIRECT_PORT80` | `true` | Add an iptables redirect from gateway `:80` to that port at start. |
| `RVMC_WEBSTORE_UPLOAD_ENABLE` | `true` | Allow uploads from the guest through the web store. |
| `RVMC_WEBSTORE_UPLOAD_MAX_MB` | `512` | Size cap of a web-store upload. |

### Classic-Mac emulator settings (`VMCTL_*`)

The classic-Mac backends read their host prerequisites from `VMCTL_`-prefixed variables
(vmctl-core, `MacEmuSettings`), never from the catalog:

| Variable | Default | Meaning |
|----------|---------|---------|
| `VMCTL_ROM_68K` | empty | 68k Quadra/Performa ROM (1 MB) for the `q800` and Basilisk II backends. |
| `VMCTL_NEWWORLD_ROM` | empty | NewWorld PowerPC ROM for SheepShaver. |
| `VMCTL_OLDWORLD_ROM` | empty | Old World PowerPC ROM; preferred when set. |
| `VMCTL_QEMU_M68K_BIN` | `qemu-system-m68k` | Host m68k QEMU, used when a base pins no emulator image. |
| `VMCTL_QEMU_IMG_BIN` | `qemu-img` | `qemu-img` for the `q800` backend. |
| `VMCTL_DOCKER_BIN` | `docker` (rvmc: `RVMC_DOCKER_CMD`) | Docker command for emulator containers. |
| `VMCTL_Q800_DOCKER_USER` | empty (the rvmc process's uid:gid) | `--user` of the emulator containers. |

Without a ROM, a backend that needs one refuses to start with an error. See
[Dependencies](/operations/dependencies/#classic-mac-goldens-extra-emulators).

## artwork-autopsy

### LLM (`AUTOPSY_LLM__*`)

| Variable | Meaning |
|----------|---------|
| `AUTOPSY_LLM__API_KEY` | Your key. Empty or `sk-nokey` → stub reasoner (deterministic-only). Never logged. |
| `AUTOPSY_LLM__BASE_URL` | OpenAI-compatible endpoint (`https://api.openai.com/v1`, a gateway, or a local Ollama/vLLM `…/v1`). |
| `AUTOPSY_LLM__ALIAS_AGENT` | The model the analyst (agent) drives. |

The analyst runs with **no token/step caps** — your provider's budget is the limit. See
[AI configuration](/operations/ai-configuration/) and [Bring your own AI](/guides/bring-your-own-ai/).

### Storage (`AUTOPSY_STORAGE__*`)

| Variable | Meaning |
|----------|---------|
| `AUTOPSY_STORAGE__BACKEND` | `local` (default) or `drive` (an artwork drive). Both are local disk. `s3` is accepted by the config but not implemented; selecting it fails with an error. |
| `AUTOPSY_STORAGE__ROOT` | Root path for `local`/`drive` backends. |

### Jobs (`AUTOPSY_JOBSTORE__*`)

| Variable | Meaning |
|----------|---------|
| `AUTOPSY_JOBSTORE__DATABASE_URL` | PostgreSQL URL for the job store (the `SKIP LOCKED` claim loop). |
| `AUTOPSY_JOBSTORE__MAX_ATTEMPTS` | Retries before a job is failed. |

### Investigation (`AUTOPSY_INVESTIGATE__*`) & logging

| Variable | Meaning |
|----------|---------|
| `AUTOPSY_INVESTIGATE__MAX_SESSIONS` | Max analyst sessions per run (the loop retries on an incomplete picture). |
| `AUTOPSY_INVESTIGATE__PROMPT` | Which analyst prompt to use. |
| `AUTOPSY_IDENTITY_RESEARCH__ENABLED` | Default `true`: the analyst may look up identity clues (names, titles, an ISBN, a domain) in the Internet Archive, Wikidata and Open Library. `false` turns this off for every job. A single job can opt out with `autopsy analyze --offline-identity` or the `offline_identity` field of `POST /jobs`. |
| `AUTOPSY_LOG_LEVEL` / `--log-level` | `error`/`warning`/`info`/`debug`. At `debug` the analyst emits its full tool transcript (every read-slice/grep/deep-read) — useful for dev. |

## CLI vs. service

Autopsy can analyze a single bundle directly from the CLI (no queue) or run as an API + runner over
the Postgres job store. The CLI supports `--yes` (auto-confirm the preflight checkpoint in
non-interactive use) and a graceful cancel (SIGINT/SIGTERM → partial report). See the autopsy README.

## Precedence

Environment variables override defaults. In a hosted deployment the project's group
**bring-your-own-AI** key replaces `AUTOPSY_LLM__API_KEY` for that run; base URL and model aliases
are always the server's. See [AI configuration](/operations/ai-configuration/).
