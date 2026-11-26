---
title: "Configuration reference"
---

The most-used environment variables for both services. Each repo's README and settings module is the
authoritative, current list — this is the working subset. Nested settings use `__` (double
underscore).

## rvmc (research workbench)

| Variable | Meaning |
|----------|---------|
| `RVMC_AUTH_MODE` | `local` (single-user, no IdP) or `forward` (multi-tenant behind Traefik+Authentik). See [Auth modes](/operations/auth-modes/). |
| `RVMC_AUTOPSY_URL` | Base URL of the autopsy service rvmc dispatches to / reads reports from. |
| *(golden storage, libvirt connection, ports)* | Per the rvmc README — the controller needs libvirt/KVM and a golden-image store. |

The rvmc chat agent's LLM is configured per the rvmc README (an OpenAI-compatible endpoint + key,
same "bring your own" rule as autopsy).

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
