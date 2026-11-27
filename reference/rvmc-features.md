---
title: "Workbench features: web store, bug reports, plugins, guest-OS modules, save-points, tool CDs, pre-crawl"
---

Parts of the research workbench (rvmc) that have their own configuration, file format or routes.
Settings are listed in full in the [Configuration reference](/reference/configuration/#rvmc-research-workbench).

## Guest web store

The web store serves a project's files to its own guests at `http://vmctl.local/`, for the guest's
own browser, down to very old ones: plain HTML, HTTP/1.0, no TLS, no JavaScript
(`rvmc/webstore.py`). It is the always-on complement to the data-link CD: no CD to insert or eject.

- **What a guest sees:** read-only, from the project's artwork drive: `datalink/` (what the data-link
  CD carries), `artwork/` (the unchanged original) and `helpers/`.
- **Upload back:** a plain HTML form puts files into the data-link folder, marked `source=guest`
  (`RVMC_WEBSTORE_UPLOAD_ENABLE`, cap `RVMC_WEBSTORE_UPLOAD_MAX_MB`).
- **Scoping:** every guest reaches the same address. rvmc maps the guest's IP address to its
  instance and project, so a guest only sees its own project's drive. An unknown address gets `403`.
- **How it is reached:** the server listens on the libvirt gateway
  (`RVMC_WEBSTORE_BIND_IP`, default `192.168.122.1`) on a high port (`RVMC_WEBSTORE_PORT`, default
  `18080`). At start, rvmc adds an iptables redirect from gateway port 80 to that port
  (`RVMC_WEBSTORE_REDIRECT_PORT80`, through `RVMC_SUDO_CMD`) and a DNS host record for
  `RVMC_WEBSTORE_HOSTNAME` to the libvirt network.
- **Turning it off:** `RVMC_WEBSTORE_ENABLE=false`, for example when rvmc may not call `sudo`.

## Bug reports

"Report a problem" in the web app sends a bundle to `POST /api/v1/bug-reports`
(`rvmc/bugreport.py`). The bundle holds the current route and app version, an optional title and
note, the trail of recent route changes, actions and API calls, the current chat transcript and
the client errors the web app collected. The server adds the caller's identity from
authentication (not from the request body), a backend log snapshot and a VM screenshot when an
instance is named.

- **Who may file:** any authenticated user. If the report names a project or instance, the caller
  must have access to it.
- **Who may read:** global admins only (`GET /api/v1/bug-reports`, `…/{rid}`,
  `…/{rid}/screenshot`).
- **Storage:** JSON files, no database: `<RVMC_STATE_DIR>/bugs/index.json` (the list),
  `<RVMC_STATE_DIR>/bugs/<id>/report.json` (the bundle) and `screenshot.png` when one was taken.

## Plugins (`manifest.yaml`)

A plugin is the unit that moves a work from research to exhibition: a directory that both the
research workbench and the exhibition runtime load in the same way (vmctl-core
`vmctl_core/plugins/`):

```text
my-plugin/
  manifest.yaml   # the manifest below
  plugin.py       # defines setup(registry)
  web/            # optional static files the plugin serves
```

### Manifest fields

| Field | Default | Meaning |
|-------|---------|---------|
| `id` | required | Plugin id. |
| `name` | required | Display name. |
| `version` | `0.1.0` | Plugin version. |
| `author` | none | Author. |
| `license` | `MIT` | Licence. |
| `entrypoint` | `plugin.py` | File with `setup(registry)`, relative to the plugin folder. An absolute path or `..` is rejected. |
| `description` | none | What the plugin does. |
| `target.os` | none | The guest OS the plugin is for (informational, for filtering). |
| `target.base_id` | none | A specific catalog base, if the plugin is tied to one. |
| `capabilities` | `[]` | Capability strings, e.g. `backend-shim`. |
| `backend_host` | none | For a backend-shim plugin: the network host it stands in for (fnmatch pattern). Short form of one HTTP(S) claim on that host. |
| `claims` | `[]` | Explicit network claims; each has `host` (fnmatch), `ports` (default `[80, 443]`), `protocols` (default `["http", "https"]`), `methods` (empty = any) and `paths` (fnmatch, empty = any). When set, `claims` replaces the `backend_host` short form. |

A backend-shim plugin answers the requests a recovered work makes to its original server. rvmc
puts it first in the project's guest-proxy chain, before the wayback and archive backends.

### `setup(registry)`

`plugin.py` registers handlers on the registry it is given: `register_web_handler`,
`register_request_handler`, `register_state_provider`, `register_poll_provider`,
`register_signal_handler`, `register_startup_hook`, `register_shutdown_hook`,
`register_pre_restart_hook` and `register_post_restart_hook`. The live contract, with signatures,
is returned by `GET /api/v1/plugins/spec`.

### Where plugins live

- **Global plugins:** `RVMC_PLUGINS_DIR` (one subfolder per plugin). `rvmc plugin new NAME`
  scaffolds a working skeleton there; `POST /api/v1/plugins/reload` reloads them.
- **Project plugins:** the project's plugin workspace, which is the artwork drive's `work/plugin/`
  folder and the root of the project's code-server. Write files there (editor or
  `PUT /api/v1/projects/{pid}/plugins/file`), then bind them with
  `POST /api/v1/projects/{pid}/plugins/bind`. Bound plugin pages are served at
  `/plugins/<pid>/…`.

See [Runtime modules](/contributing/runtime-modules/) and the plugin routes in the
[rvmc HTTP API](/reference/rvmc-api/#plugins).

## Guest-OS modules (`guestos`)

A guest-OS module is the adapter for one family of guest operating systems (vmctl-core
`vmctl_core/guestos/`). Everything that differs between operating systems sits behind it:
reading logs, installing a root CA, the certificate profile for the archive proxy, drivers,
proxy and browser settings, dialog handling, audio, the data-link mount, display resolution and
the golden recipe. A module declares which of these it supports as capabilities; rvmc hides or
refuses (`422`) what the guest cannot do.

**Where it is configured:** nowhere separately. rvmc picks the module from the base's `os` label
in the catalog. The longest matching label wins; an unknown label falls back to the modern-Windows
module. For a guest without an agent, the capabilities that need the agent are removed.

| Module | Catalog `os` labels it matches |
|--------|----------------------------------------------|
| Windows XP | `windows-xp`, `winxp`, `windows-2000`, `win2000`, `windows-nt`, `windows-9x` |
| Windows Server 2003 | `windows-2003`, `win2003`, `windows-server-2003`, `server-2003`, `windows-xp-x64` |
| Windows 7 | `windows-7`, `win7` |
| Windows (modern) | `windows-modern`, `windows-8`, `win8`, `windows-8.1`, `windows-10`, `win10`, `windows-11`, `win11`; also the fallback |
| Linux | `linux`, `debian`, `ubuntu`, `fedora`, `arch` |
| System 7 (68k Mac) | `system-7`, `system-6` |
| Mac OS 9 / Classic | `mac-os-9`, `macos9`, `mac-os`, `system-8` |
| Mac OS X (Intel) | `macos-10.6`, `mac-os-x`, `macosx`, `osx`, `snow-leopard`, `snowleopard`, `darwin` |
| Mac OS X Tiger (PowerPC) | `mac-os-x-tiger`, `osx-tiger`, `tiger` |

`GET /api/v1/instances/{iid}/capabilities` returns the module and capability list of a running
instance.

## Save-points

A save-point is one git commit of a project's workspace on its artwork drive (`rvmc/savepoints.py`).
The git repository lives at the drive root and is created on the first save-point.

- **What is versioned:** `work/plugin/`, `work/notes/`, `analysis/` and `drive.yaml`. Not versioned
  (`.gitignore`): `artwork/`, `unpacked/`, `helpers/`, `exhibition/`, `work/uploads/`,
  `work/datalink/`, `work/captures/` and `work/archive/`.
- **VM state:** each save-point writes the current VM snapshot IDs of the project's instances into
  `.savepoint.json`. Restoring a save-point does not revert a VM; revert the snapshot separately if
  needed.
- **Create:** `POST /api/v1/projects/{pid}/savepoints` with an optional `label`. When nothing
  changed since the last save-point, no new commit is made (`clean: true`).
- **List:** `GET /api/v1/projects/{pid}/savepoints` returns `commit`, `at` and `label` per save-point.
- **Restore:** `POST /api/v1/projects/{pid}/savepoints/{commit}/restore`. The current state is
  committed first as a safety net (`pre-restore of …`); then the workspace is set to the save-point's
  files exactly, and versioned files added after it are removed. The reply names `restored`,
  `safety_net` and `head`.
- **Promotion:** every promotion creates a save-point and records its commit in the bundle's
  provenance.

## Tool CDs (fakeCD)

A fakeCD is an ISO packed from selected files of the tools library, for guests that get software
from a CD (`rvmc/controller.py`).

- **Build:** `POST /api/v1/tools/fakecd` with `name` and `tool_ids` (global admin). Every tool must
  have its file on disk. The ISO is written to the ISO directory as `<name>.iso`; a sidecar
  `fakecds.json` records the contents, source tool IDs, build time and builder.
- **List and inspect:** `GET /api/v1/tools/fakecd` and `GET /api/v1/tools/fakecd/{name}`. The ISO
  files present are the source of truth; a sidecar entry without its ISO is hidden.
- **Use:** built fakeCDs appear in `GET /api/v1/isos`; insert one with
  `POST /api/v1/instances/{iid}/cdrom/insert`.
- **Delete:** `DELETE /api/v1/tools/fakecd/{name}` (global admin) removes the ISO and its sidecar
  entry.

## Wayback cache pre-crawl (wbc spider)

The pre-crawl fills a project's curated cache in the wayback-cache-proxy (wbc) before the work runs,
so its web dependencies are captured ahead of time (`rvmc/wbc.py`). The crawl fetches from the live
Wayback backend into the curated tier; the result can be exported to a `.warc.gz`. See
[Network & egress](/guides/network-and-egress/) for the proxy itself.

- **Start:** `POST /api/v1/projects/{pid}/wbc/spider` with `url` (must start with `http://` or
  `https://`), `depth` (link depth from the seed, default `1`) and `recrawl` (default `false`;
  `true` clears the hot tier and fetches again). The project's wbc must be enabled first.
- **Seed check:** a seed that resolves to a loopback, private, link-local, reserved, multicast or unspecified address, or a
  host ending in `.localhost`, `.local`, `.internal`, `.lan` or `.docker`, is refused with `400`.
- **Progress:** `GET /api/v1/projects/{pid}/wbc/spider/status` returns `state`, `progress`, the
  seeds with their depth and the last 50 log lines. If the proxy's store is unreachable, `state` is
  `unknown` with a `detail`.
