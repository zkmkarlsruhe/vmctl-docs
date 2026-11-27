---
title: "Install & deploy"
---

This is the deployment overview. Exact, current commands live in each repo's README on
[github.com/zkmkarlsruhe](https://github.com/zkmkarlsruhe) — treat this as the map, not the script.

## Two services

| Service | Repo | Role | Needs |
|---------|------|------|-------|
| **rvmc** (research workbench) | [`research-vm-controller`](https://github.com/zkmkarlsruhe/research-vm-controller) | clone & boot VMs, workbench UI, agent | libvirt/KVM |
| **autopsy** (analysis) | [`artwork-autopsy`](https://github.com/zkmkarlsruhe/artwork-autopsy) | analyze bundles as jobs, write reports | PostgreSQL |

Both are Python services; rvmc serves a React SPA for the workbench. They talk over HTTP — rvmc
dispatches autopsy jobs and reads the deliverables back.

## Self-hosted (single user)

The minimal path:

1. Host with **KVM/libvirt**.
2. `RVMC_AUTH_MODE=local rvmc serve` (see [Auth modes](/operations/auth-modes/)).
3. For analysis: PostgreSQL + the autopsy API and a runner, with your storage backend and
   [AI configuration](/operations/ai-configuration/).

See the [self-host quickstart](/getting-started/quickstart-self-host/).

## Server (multi-tenant)

- `RVMC_AUTH_MODE=forward` behind a reverse proxy (e.g. **Traefik**) + **Authentik** forward-auth.
  The full setup (Traefik dynamic config, Authentik, the rvmc systemd unit and its environment) is
  in [Multi-tenant server](/operations/multi-tenant/).
- rvmc runs on the host as a systemd user unit, not in a container: it drives libvirt/KVM
  directly. The services around it (Traefik, Authentik, the optional chat service) are best
  deployed via **GitOps**: keep their compose definitions in a separate gitops repo and deploy
  tag-pinned images from your container registry with git-poll or webhook redeploys.
- The SPA build (`web/`) is produced at deploy time; the workbench serves the built assets.

## CI / build

CI runs the tests and the web checks below. There is no container image of the workbench: rvmc is
installed from its checkout (`poetry install`, SPA built with Vite). The one image a deployment
builds for rvmc is the wayback cache proxy, see
[Dependencies](/operations/dependencies/#wayback-cache-proxy-image).

### Web lint/format uses Biome

The workbench SPA lints and formats with **Biome** (not eslint + prettier). This is deliberate and
must not be reverted: the project runs **TypeScript 7**, and `typescript-eslint` hard-caps
`typescript < 6.1.0`, so it cannot run on TS 7 (no release supports it) — and downgrading TypeScript
is not an option. Biome is Rust-based and TS7-native.

- `npm run check` — the CI gate (`biome ci`: lint + format).
- `npm run typecheck` — `tsc`, the type gate.
- `npm run build` — the Vite production build.

The CI web job runs those three; `npm run lint` / `npm run format` are the local conveniences.

## Deliverables & durability

Autopsy writes its deliverables (manifest, runbook, suggestions, KB docs) to the project's storage
(a local directory or an artwork drive; both are local disk, an S3 backend is not implemented). The **disk record is the source of truth** — a job's artifacts
survive a restart of either service, and old reports remain readable independently of the tooling.
