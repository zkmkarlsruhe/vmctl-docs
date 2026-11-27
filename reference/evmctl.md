---
title: "evmctl: the Exhibition VM Controller"
---

**evmctl** is the Exhibition VM Controller, the player of stage 3. It runs one proven work on an
exhibition machine and reverts it to its `ready` snapshot when it fails. The code lives in the
repository `exhibition-vm-controller` (`host-controller/`, Python package `vm_controller`). For the
workflow, see [The exhibition](/guides/the-exhibition/). This page is the reference for its
commands, settings and service routes.

Unit, path and service names keep the short form `evmc` (`evmc-catalog.service`, `/var/lib/evmc`,
`/etc/evmc`). They are listed here verbatim.

## Commands

The package installs these entry points (`host-controller/pyproject.toml`, `[tool.poetry.scripts]`):

| Command | Module | Does |
|---|---|---|
| `evmctl-import` | `vm_controller.importer:main` | Installs one baked artwork zip on the exhibition host. |
| `evmctl-catalog` | `vm_controller.catalog:main` | Runs the catalog service (the "done shelf") on the research host. |
| `exhibition-vm-controller` | `vm_controller.api:main` | Runs the runtime controller for one artwork. `vm-controller` and `vmctl` are aliases of the same entry point. |

### `evmctl-import`

```
evmctl-import [--dry-run] [--force] [--vm-startup-heartbeat-delay SECONDS] <artwork.zip>
```

| Argument | Meaning |
|---|---|
| `zip` | The artwork `.zip` downloaded from the catalog. |
| `--dry-run` | Show the plan, touch nothing. |
| `--force` | Overwrite an existing install. |
| `--vm-startup-heartbeat-delay` | Startup grace in seconds for a process-emulator bundle (default `120`). |

The import verifies every file of the bundle against its manifest, places the disk at
`<install_root>/<id>/disk.qcow2`, rewrites the domain template to the local paths and defines it
in libvirt, creates the `ready` snapshot, installs the plugin, writes the per-artwork runtime
configuration to `<config_dir>/<id>.yaml` and copies the conservation archive when the bundle
carries one. A process bundle (`backend: process`) is copied into place instead, and a cold
`ready` snapshot is created through the process backend. The command prints a YAML summary. A
refused import (failed verification, wrong profile, existing install without `--force`) prints
`import refused: …` and exits with code `2`.

The settings come from `VMCTL_IMPORT_*` environment variables or a `.env` file in the working
directory:

| Variable | Default | Meaning |
|---|---|---|
| `VMCTL_IMPORT_INSTALL_ROOT` | `/var/lib/evmc/artworks` | Per-artwork disk and domain XML. |
| `VMCTL_IMPORT_CONFIG_DIR` | `/etc/evmc/artworks` | Per-artwork runtime `config.yaml` is written here. |
| `VMCTL_IMPORT_PLUGINS_DIR` | `/var/lib/evmc/plugins` | The runtime controller's plugins directory. |
| `VMCTL_IMPORT_ARCHIVE_DIR` | `/var/lib/evmc/archive` | Root of the conservation archive store. |
| `VMCTL_IMPORT_LIBVIRT_URI` | `qemu:///system` | The libvirt the domain is defined in. It must be the one the runtime controller connects to. |
| `VMCTL_IMPORT_VM_STARTUP_HEARTBEAT_DELAY` | `120` | Startup grace in seconds for a process emulator. |

### `evmctl-catalog`

The catalog service lists the bundles that the workbench promoted onto the shared drives and
serves each one as a single self-contained zip. It runs on the research host, next to rvmc, not on
an exhibition machine. Settings come from `VMCTL_CATALOG_*` environment variables or a `.env` file:

| Variable | Default | Meaning |
|---|---|---|
| `VMCTL_CATALOG_DRIVES_ROOT` | `/drives` | Shared drives root that rvmc writes bundles under (`<drive>/exhibition/…`). |
| `VMCTL_CATALOG_CATALOG_PATH` | empty | The golden catalog `catalog.yaml`. Needed to fatten a thin bundle (it resolves the golden by ID) and to bake a bundle with aux disks (macOS/OpenCore): the catalog's directory is the allowed root for those shared bases. The doubled word is correct; `VMCTL_CATALOG_PATH` matches no setting and is ignored. |
| `VMCTL_CATALOG_API_HOST` | `0.0.0.0` | Bind address. |
| `VMCTL_CATALOG_API_PORT` | `8090` | Port. |
| `VMCTL_CATALOG_LOG_LEVEL` | `INFO` | Log level. |

Without `VMCTL_CATALOG_CATALOG_PATH` the service starts with a warning: thin bundles cannot be
fattened and bundles with aux disks refuse to pack.

Routes:

| Route | Returns |
|---|---|
| `GET /` | HTML page listing all promoted bundles on the shared drives. |
| `GET /api/v1/catalog` | Every promoted bundle under the drives root. `?deep=true` re-hashes each bundle (verify and size); slower. |
| `GET /api/v1/catalog/{project}/{bundle}` | Detail of one bundle, verified. |
| `GET /api/v1/catalog/{project}/{bundle}/download.zip` | The bundle as one self-contained zip. `409` when the bundle fails verification or cannot be packed; `500` when a bundle with aux disks needs `VMCTL_CATALOG_CATALOG_PATH`. |

The unit file `deployment/systemd/evmc-catalog.service` runs `python -m vm_controller.catalog`
with the unit and syslog name `evmc-catalog`, read-only over the drives. It bakes the zip under
`TMPDIR=/var/tmp/evmc-catalog`, because the baked zip is several GB and `/tmp` is a RAM disk on
current Debian. Logs: `journalctl -u evmc-catalog -f`.

## Runtime controller

```
exhibition-vm-controller --config <file.yaml>
```

`--config` / `-c` names the configuration file (default `config.yaml`); the path is also passed on
as `VMCTL_CONFIG`. Without the file the controller reads environment variables and defaults. The
unit templates are `deployment/systemd/exhibition-vm-controller.service` and
`exhibition-vm-controller@.service`, where `%i` selects `deployment/configs/%i.yaml`. Examples:
`deployment/configs/example.yaml` (libvirt) and `deployment/configs/process-example.yaml`
(process backend).

### `config.yaml` keys

The keys are the fields of `vm_controller/config.py` `Config`. Keys missing from the file can be
set as `VMCTL_<KEY>` environment variables.

| Key | Default | Meaning |
|---|---|---|
| `vm_name` | required | Name of the VM in libvirt. |
| `backend` | `libvirt` | `libvirt` or `process`. `process` runs an emulator from `process_dir` instead of a libvirt domain. |
| `process_dir` | empty | Instance directory holding `process.json`; required for `backend: process`. |
| `snapshot_name` | `ready` | Snapshot to revert to. |
| `heartbeat_timeout` | `10.0` | Seconds without a heartbeat before the VM counts as failed. |
| `heartbeat_check_interval` | `0.5` | Seconds between heartbeat timeout checks. |
| `heartbeat_recovery_backoff` | `30.0` | Minimum seconds between recovery attempts. |
| `vm_startup_wait_interval` | `10.0` | Seconds between responsiveness checks during startup. |
| `vm_startup_max_attempts` | `30` | Maximum responsiveness checks during startup. |
| `vm_startup_heartbeat_delay` | `10.0` | Seconds to wait after the VM responds before the heartbeat is enabled. |
| `auto_revert_enabled` | `true` | Revert automatically on heartbeat timeout. |
| `guest_guard_fail_open` | `false` | If the VM subnet cannot be discovered, allow the destructive endpoints (snapshot delete/revert, stop) instead of denying them. Leave `false` in production. |
| `trusted_proxies` | `["127.0.0.1", "::1"]` | Reverse proxies whose `X-Real-IP` / `X-Forwarded-For` the guest-origin guard trusts. `[]` for a direct bind. |
| `api_host` | `0.0.0.0` | Bind address of the API. |
| `api_port` | `8000` | API port. |
| `api_reload` | `false` | Auto-reload for development. |
| `log_level` | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR` or `CRITICAL`; lowercase is accepted. |
| `log_format` | `%(asctime)s - %(name)s - %(levelname)s - %(message)s` | Log message format. |
| `plugins` | unset (all) | Plugin names to load, without `.py`. |
| `check_qemu_agent` | `true` | Check VM responsiveness through the QEMU guest agent. |
| `qemu_agent_timeout` | `5.0` | Timeout of QEMU guest agent commands. |

`heartbeat_interval` and `idle_timeout` are not `config.yaml` keys. The heartbeat interval and the
idle timeout are constants in the guest scripts (`guest-scripts/`), for example
`heartbeatInterval` and `idleThresholdSeconds` in the Mac OS 9 AppleScripts and
`$IDLE_TIME_THRESHOLD` in the Windows XP `idle-monitor.au3`. Change them in the guest.

### Backend `process`

With `backend: process` the controller runs an emulator process (for example MAME or FS-UAE)
instead of a libvirt domain. `process_dir` holds `process.json` (vmctl-core `ProcessSpec`) and the
writable images. Nothing runs inside the machine, so the host reports liveness; the example binds
the API to `127.0.0.1` and sets `check_qemu_agent: false` and a long `vm_startup_heartbeat_delay`.

### Runtime routes

The runtime API (`vm_controller/api.py`) serves status, heartbeat, VM control, snapshots, auto-revert
and the plugin routes under `/api/v1/`. The full list with parameters is in the repository's
`docs/api-reference.md`.

| Route | Does |
|---|---|
| `GET /api/v1/status`, `GET /api/v1/heartbeat/status` | Controller and heartbeat state. |
| `GET` or `POST /api/v1/heartbeat` | A heartbeat from the guest. |
| `GET` or `POST /api/v1/vm/start`, `…/vm/stop`, `…/vm/restart` | VM control. |
| `GET /api/v1/snapshots`; `GET` or `POST /api/v1/snapshot/create` | List or create snapshots. |
| `GET /api/v1/snapshot/delete/{name}`, `DELETE /api/v1/snapshot/{name}` | Delete a snapshot. |
| `GET` or `POST /api/v1/revert/enable`, `…/revert/disable` | Switch auto-revert. |
| `GET /api/v1/state`, `GET /api/v1/events` | Plugin state and events. |
| `GET /api/v1/poll/{resource}`, `GET` or `POST …/poll/{resource}/set`, `GET /api/v1/signal/{event}` | Plugin polls and signals. |

## See also

- [The exhibition](/guides/the-exhibition/) — the handoff, the `ready` snapshot and recovery.
- [Architecture](/contributing/architecture/) — why the exhibition stage only plays.
- [Glossary](/reference/glossary/) — evmctl and the stage 3 terms.
