---
title: "rvmc command line"
---

`rvmc` is the command-line entry point of the research workbench (package `rvmc`, script
`rvmc = "rvmc.cli:main"`). It is the only console script the package installs. Every command
reads the same configuration as the web controller (environment variables with the `RVMC_`
prefix, plus a `.env` file in the working directory; see
[Configuration reference](/reference/configuration/#rvmc-research-workbench)).

Run `rvmc` without a command to print the help. `rvmc --version` prints the rvmc and the
vmctl-core version.

## Commands

| Command | Purpose |
|---------|---------|
| `rvmc serve [--host HOST] [--port PORT]` | Run the web controller (REST API, MCP endpoints, web app). `--host`/`--port` override `RVMC_API_HOST`/`RVMC_API_PORT` (default `127.0.0.1:8000`). |
| `rvmc project create NAME` | Create a project. Runs the full, idempotent provisioning (registry, Authentik groups, chat tool server, wayback-cache settings), the same as creating it in the web app; on a second run it reports `ensured`. |
| `rvmc project list` | List projects with their instance count. |
| `rvmc vm start --project PID --base BASE` | Clone a base from the catalog into a project and boot it. Both options are required. |
| `rvmc vm list [--project PID]` | List instances (id, state, base, VNC address, project, libvirt domain), optionally for one project. |
| `rvmc vm stop INSTANCE [--force]` | Shut an instance down cleanly; after a timeout (`RVMC_GRACEFUL_STOP_TIMEOUT`) it is powered off. `--force` powers off at once. |
| `rvmc vm destroy INSTANCE` | Destroy an instance: its copy-on-write overlay and its libvirt domain are removed. The golden is not touched. |
| `rvmc vm snapshot create INSTANCE --name NAME` | Create a named snapshot of an instance. |
| `rvmc vm snapshot list INSTANCE` | List an instance's snapshots. |
| `rvmc vm snapshot revert INSTANCE --name NAME` | Revert an instance to a named snapshot. |
| `rvmc plugin new NAME` | Scaffold a plugin directory (`manifest.yaml`, `plugin.py`, `web/index.html`) in `RVMC_PLUGINS_DIR`. See [Plugins](/reference/rvmc-features/#plugins-manifestyaml). |
| `rvmc docker-cleanup [--dry-run]` | Remove orphaned per-project containers, networks, volumes, route files and images. Driven by the project registry; the live stack and VMs are kept. Containers younger than `RVMC_JANITOR_MIN_AGE_MIN` minutes are skipped. `--dry-run` prints the plan and removes nothing. |

Errors are printed as `rvmc: …` on standard error with exit code 1. An unknown project,
instance or base is such an error.

## Examples

Start the workbench for a single user on your own machine (no identity provider; see
[Auth modes](/operations/auth-modes/)):

```bash
RVMC_AUTH_MODE=local rvmc serve
# reachable on the local network instead of loopback only:
RVMC_AUTH_MODE=local rvmc serve --host 0.0.0.0 --port 8000
```

Create a project, boot a golden into it, work, and take a snapshot:

```bash
rvmc project create demo
rvmc vm start --project demo --base winxp-fresh
rvmc vm list --project demo
rvmc vm snapshot create <instance-id> --name before-install
rvmc vm snapshot revert <instance-id> --name before-install
rvmc vm stop <instance-id>
rvmc vm destroy <instance-id>
```

`--base` takes a base `id` from the catalog (`RVMC_CATALOG_PATH`, plus `RVMC_WORK_CATALOG_DIR`).

See what the container janitor would remove before it removes anything:

```bash
rvmc docker-cleanup --dry-run
```

The same janitor is available to global admins as `POST /api/v1/admin/docker/cleanup` (see
[rvmc HTTP API](/reference/rvmc-api/)).
