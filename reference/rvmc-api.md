---
title: "rvmc HTTP API"
---

The research workbench is a FastAPI application (`rvmc.api:app`, started with `rvmc serve`).
The web app uses the same REST API that external clients and coding agents use. This page lists
every route by area, with the access level each route needs. The request and response schemas are
in the live OpenAPI document.

## Live OpenAPI and Swagger

| URL | Available | Content |
|-----|-----------|---------|
| `/api/v1/openapi.external.json` | always | The curated external spec: only the project-scoped operations (tags `instances`, `guest`, `screen`, `snapshots`, `network`, `plugins`, `uploads`, `media`, `datalink`, `files`, `logs`, `catalog`, `meta`), without the admin, hardware and destructive operations. Point an OpenAPI-aware client or agent here. |
| `/docs`, `/redoc`, `/openapi.json` | only with `RVMC_EXPOSE_DOCS=1` | Interactive Swagger UI, ReDoc and the full internal spec with every route. |

The full docs are off by default because they map the complete admin and internal surface. Set
`RVMC_EXPOSE_DOCS=1` in the environment of `rvmc serve` for local debugging only. The value must be
exactly `1`.

## Authentication

How a caller is identified depends on `RVMC_AUTH_MODE` (see [Auth modes](/operations/auth-modes/)):

- **`local`**: every request is the local owner. No headers needed.
- **`forward`** (default): the identity comes from the Authentik forward-auth headers
  (`X-authentik-username`, `X-authentik-groups`), and only if the request also carries the trusted
  proxy secret in `X-RVMC-Proxy` (`RVMC_PROXY_SECRET`). Without it the answer is
  `401 untrusted proxy`.
- **Per-project API token** (in `forward` mode): `Authorization: Bearer rvmctl_<pid>_<hex>`,
  minted in the project's *Connect a coding agent* panel or with
  `POST /api/v1/projects/{pid}/api-tokens`. The token acts as its owner with the owner's current
  Authentik groups. It only reaches routes of its own project (`403` otherwise). A token minted
  with `scopes: ["read-only"]` is refused on every method except `GET`, `HEAD` and `OPTIONS`. A
  token never passes a global-admin route. An invalid or revoked token is `401`; it does not fall
  back to header identity.

### Access levels

The **Access** column in the tables below uses these levels (from `rvmc/auth.py` and the route
dependencies in `rvmc/api.py`):

| Level | Who passes |
|-------|-----------|
| **public** | No identity check. |
| **user** | Any authenticated caller. List routes return only the projects/instances the caller can see. |
| **member** | A member of the project: group `proj-<pid>`, `proj-<pid>-admin`, one of the project's registry groups, or a global admin. |
| **project admin** | `proj-<pid>-admin` of this project, or a global admin. |
| **global admin** | Owner (`RVMC_OWNER_GROUPS`, default `rvmc-owner`) or global admin (`RVMC_ADMIN_GROUPS`, default `rvmc-admin`). API tokens are refused. |

In `local` mode the single user is the owner and passes every level.

Errors: an unknown id is `404`, invalid input `400`, an operation the guest OS does not support
`422`, a state conflict `409`, an unreachable guest or host `503`.

## Meta, identity, catalog

| Method | Path | Access | Purpose |
|--------|------|--------|---------|
| GET | `/api/v1/version` | public | App name and version. |
| GET | `/api/v1/openapi.external.json` | public | Curated external OpenAPI spec. |
| GET | `/api/v1/me` | user | The caller's username, groups and role. |
| POST | `/api/v1/auth/logout` | public | No-op; the web app signs out through Authentik. |
| GET | `/api/v1/catalog` | user | The base images (goldens and work bases) from the catalog. |
| GET | `/api/v1/hosts` | user | The `/etc/hosts` lines the stack needs. |
| POST | `/api/v1/hosts/apply` | global admin | Write that block into the host's `/etc/hosts` (needs root). |

## Projects, members, API tokens

| Method | Path | Access | Purpose |
|--------|------|--------|---------|
| GET | `/api/v1/projects` | user | List the projects the caller can see. |
| POST | `/api/v1/projects` | global admin | Create a project. |
| GET | `/api/v1/projects/{pid}` | member | One project. |
| DELETE | `/api/v1/projects/{pid}` | project admin | Delete a project: its instances, registry entry, then Authentik, chat and container cleanup (`?purge=`). |
| PUT | `/api/v1/projects/{pid}/groups` | global admin | Set the project's registry groups. |
| GET | `/api/v1/projects/{pid}/members` | member | Members and project admins (read from Authentik). |
| POST | `/api/v1/projects/{pid}/members` | project admin | Onboard a user into `proj-<pid>` (or `proj-<pid>-admin`). |
| DELETE | `/api/v1/projects/{pid}/members/{username}` | project admin | Remove a user from the project. |
| PUT | `/api/v1/projects/{pid}/notes` | member | Save the project notes as one field. |
| POST | `/api/v1/projects/{pid}/api-tokens` | member | Mint an API token; the plaintext is returned once. |
| GET | `/api/v1/projects/{pid}/api-tokens` | member | Redacted token list (members see their own, admins all). |
| DELETE | `/api/v1/projects/{pid}/api-tokens/{tid}` | member | Revoke a token (members only their own). |

## Administration

| Method | Path | Access | Purpose |
|--------|------|--------|---------|
| POST | `/api/v1/admin/provision` | global admin | Provision a project idempotently (registry, Authentik, chat tool server, wayback cache, members). |
| POST | `/api/v1/admin/projects/{pid}/reconcile` | global admin | Re-run every provisioning step for an existing project. |
| GET | `/api/v1/admin/projects/{pid}/provision-status` | global admin | Which provisioning steps are done or missing. |
| POST | `/api/v1/projects/{pid}/owui/register` | global admin | Re-register the project's MCP tool server in the chat. |
| POST | `/api/v1/admin/owui/sync-roles` | global admin | Sync chat user roles from Authentik groups now. |
| POST | `/api/v1/admin/docker/cleanup` | global admin | The `rvmc docker-cleanup` janitor (`?dry_run=true`). |
| GET, PUT | `/api/v1/admin/wbc/defaults` | global admin | Stack-wide wayback-cache auto-enable flag and inherited defaults. |
| POST | `/api/v1/admin/wbc/enable-all`, `/api/v1/admin/wbc/disable-all` | global admin | Enable or disable the wayback cache for every project. |

## Instances

| Method | Path | Access | Purpose |
|--------|------|--------|---------|
| POST | `/api/v1/projects/{pid}/instances` | member | Clone a base into the project and boot it. |
| GET | `/api/v1/instances` | user | List visible instances (`?project=`). |
| GET | `/api/v1/instances/{iid}` | member | One instance. |
| DELETE | `/api/v1/instances/{iid}` | project admin | Destroy an instance (overlay and domain). |
| POST | `/api/v1/instances/{iid}/power` | member | Power action; `reset` needs project admin. |
| POST | `/api/v1/instances/{iid}/qmp-backstop` | member | Drive the guest through the hypervisor (screendump, sendkey, reset) when the agent is down; `reset` needs project admin. |
| POST | `/api/v1/instances/{iid}/rename` | member | Rename an instance. |
| POST | `/api/v1/instances/{iid}/send-key` | member | Send key presses. |
| GET | `/api/v1/instances/{iid}/capabilities` | member | Guest-OS module and its capabilities for this instance. |
| GET | `/api/v1/instances/{iid}/work` | member | Latest cached probe of the running work. |
| GET, PUT | `/api/v1/instances/{iid}/settings` | member / project admin (PUT) | Instance settings. |
| GET, PUT | `/api/v1/instances/{iid}/hardware` | member | Memory, vCPUs, display, NIC, sound as a form. |
| GET | `/api/v1/instances/{iid}/domain.xml` | member | Download the raw libvirt domain XML. |
| GET, PUT | `/api/v1/instances/{iid}/xml` | project admin | Read or replace the domain XML. |
| POST | `/api/v1/instances/{iid}/xml/revert` | project admin | Revert the domain XML. |

## Snapshots

| Method | Path | Access | Purpose |
|--------|------|--------|---------|
| GET | `/api/v1/instances/{iid}/snapshots` | member | List snapshots. |
| POST | `/api/v1/instances/{iid}/snapshots` | member | Create a snapshot. |
| POST | `/api/v1/instances/{iid}/snapshots/{name}/revert` | member | Revert to a snapshot. |
| DELETE | `/api/v1/instances/{iid}/snapshots/{name}` | project admin | Delete a snapshot. |

## In-guest agent

| Method | Path | Access | Purpose |
|--------|------|--------|---------|
| GET | `/api/v1/instances/{iid}/guest` | member | Agent status from the heartbeat (`?probe=1` adds a live check). |
| GET | `/api/v1/instances/{iid}/guest/processes` | member | Guest process list. |
| POST | `/api/v1/instances/{iid}/guest/run` | project admin | Run a command in the guest. |
| POST | `/api/v1/instances/{iid}/guest/script` | project admin | Run a script in the guest. |
| POST | `/api/v1/instances/{iid}/guest/conformance` | project admin | Run the agent conformance checks. |
| GET | `/api/v1/instances/{iid}/guest/screenshot` | member | Screenshot taken by the agent. |
| GET | `/api/v1/instances/{iid}/guest/eventlog` | member | Windows event log entries (`?log=System`). |
| GET | `/api/v1/instances/{iid}/logs` | member | Host-side logs (`?source=qemu` or `containers`). |

## Screen, input, media

| Method | Path | Access | Purpose |
|--------|------|--------|---------|
| GET | `/api/v1/instances/{iid}/screenshot` | member | Screenshot of the framebuffer. |
| GET | `/api/v1/instances/{iid}/vnc` | member | VNC/noVNC connection details. |
| POST | `/api/v1/instances/{iid}/input` | member | Relative pointer and keyboard input via QMP. |
| POST | `/api/v1/instances/{iid}/pointer` | member | Absolute pointer move and click. |
| GET | `/api/v1/instances/{iid}/resolutions` | member | Available display resolutions. |
| POST | `/api/v1/instances/{iid}/resolution` | member | Set the display resolution. |
| POST | `/api/v1/instances/{iid}/screenshot/save` | member | Save a screenshot to the instance's media. |
| GET | `/api/v1/instances/{iid}/screenshots` | member | List saved screenshots. |
| GET, DELETE | `/api/v1/instances/{iid}/screenshots/{name}` | member | Download or delete one. |
| GET | `/api/v1/instances/{iid}/screenshot/periodic` | member | Periodic screenshot status. |
| POST | `/api/v1/instances/{iid}/screenshot/periodic/start`, `…/stop` | member | Start or stop periodic screenshots. |
| GET | `/api/v1/instances/{iid}/record` | member | Screen recording status. |
| POST | `/api/v1/instances/{iid}/record/start`, `…/stop` | member | Start or stop a recording. |
| GET | `/api/v1/instances/{iid}/recordings` | member | List recordings. |
| GET, DELETE | `/api/v1/instances/{iid}/recordings/{name}` | member | Download or delete one. |
| GET | `/api/v1/instances/{iid}/audio` | member | Audio capture status. |
| POST | `/api/v1/instances/{iid}/audio/capture` | project admin | Define the VM with a host-capturable audio device (next boot). |
| WebSocket | `/ws/instances/{iid}/audio` | member | Live VM audio (WebM/Opus). |
| GET | `/api/v1/isos` | user | ISO images available for the CD drive. |
| POST | `/api/v1/instances/{iid}/cdrom/insert`, `…/eject` | member | Insert or eject a CD. |

## Network capture

| Method | Path | Access | Purpose |
|--------|------|--------|---------|
| GET | `/api/v1/instances/{iid}/capture` | member | Capture status. |
| POST | `/api/v1/instances/{iid}/capture/start`, `…/stop` | member | Start or stop the packet capture. |
| GET | `/api/v1/instances/{iid}/capture/recent` | member | Recent packets (`?count=`). |
| GET | `/api/v1/instances/{iid}/capture/search` | member | Search packets with a display filter (`?filter=`). |
| GET | `/api/v1/instances/{iid}/capture/summary` | member | What the work tries to reach, as a digest. |
| GET | `/api/v1/instances/{iid}/capture/transactions` | member | HTTP request/response pairs. |

## Files, uploads, data link

| Method | Path | Access | Purpose |
|--------|------|--------|---------|
| GET, POST | `/api/v1/projects/{pid}/files` | member | Unified file list (uploads, data link, artwork); upload a file. |
| GET | `/api/v1/projects/{pid}/files/{source}/{key}/download` | member | Download any project file. |
| POST | `/api/v1/instances/{iid}/files/push` | project admin | Copy a project file into the running guest. |
| POST | `/api/v1/instances/{iid}/files/pull` | member | Copy a file out of the guest into the data-link folder. |
| GET, POST | `/api/v1/projects/{pid}/uploads` | member | List or add uploads. |
| DELETE | `/api/v1/projects/{pid}/uploads/{uid}` | member | Delete an upload (only the uploader or a global admin). |
| POST | `/api/v1/instances/{iid}/push-file` | member | Push a stored upload into the guest. |
| GET, POST | `/api/v1/projects/{pid}/datalink` | member | Data-link folder (the guest CD) and its ISO build status; add a file. |
| DELETE | `/api/v1/projects/{pid}/datalink/{name}` | member | Remove a data-link file. |
| GET | `/api/v1/projects/{pid}/datalink/{name}/download` | member | Download a data-link file. |
| POST | `/api/v1/projects/{pid}/datalink/build` | member | Build the data-link ISO. |
| POST | `/api/v1/instances/{iid}/datalink/attach`, `…/detach` | member | Insert or eject the data-link CD. |
| POST | `/api/v1/instances/{iid}/datalink/pull` | member | Read a file from the guest into the data-link folder. |

Upload size is capped by `RVMC_FILES_MAX_MB`.

## Artwork drive, analysis (autopsy handoff), helpers, promotion

| Method | Path | Access | Purpose |
|--------|------|--------|---------|
| GET, PATCH | `/api/v1/projects/{pid}/drive` | member | Artwork drive manifest; update the identity fields. |
| GET, POST | `/api/v1/projects/{pid}/artwork` | member | List or upload the original artwork files (stored unchanged). |
| DELETE | `/api/v1/projects/{pid}/artwork/{name}` | member | Delete an original file. |
| POST | `/api/v1/projects/{pid}/analysis/start` | member | Send the artwork to the autopsy service (`RVMC_AUTOPSY_URL`). |
| GET | `/api/v1/projects/{pid}/analysis/status` | member | Analysis progress. |
| POST | `/api/v1/projects/{pid}/analysis/confirm` | member | Confirm a paused preflight and continue. |
| POST | `/api/v1/projects/{pid}/analysis/cancel` | member | Cancel (partial report) or decline the preflight. |
| GET | `/api/v1/projects/{pid}/analysis/report` | member | The analysis report. |
| GET | `/api/v1/projects/{pid}/analysis/kb/{name}` | member | One rendered knowledge-base document of the analysis. |
| GET | `/api/v1/projects/{pid}/analysis/pdf/{name}` | member | The report PDFs. |
| GET | `/api/v1/projects/{pid}/helpers` | member | Helper tools on the drive. |
| GET | `/api/v1/projects/{pid}/helpers/suggestions` | member | Suggested runtimes with matching tools-library entries. |
| POST | `/api/v1/projects/{pid}/helpers/resolve` | member | Copy the best candidate for every suggestion onto the drive. |
| POST, DELETE | `/api/v1/projects/{pid}/helpers/{tool_id}` | member | Add or remove a helper. |
| GET, POST | `/api/v1/projects/{pid}/savepoints` | member | List or create workspace save-points. |
| POST | `/api/v1/projects/{pid}/savepoints/{commit}/restore` | member | Restore workspace files from a save-point (VM state untouched). |
| POST | `/api/v1/projects/{pid}/promote` | member | Export plugin and VM as an exhibition bundle onto the drive. |
| GET | `/api/v1/projects/{pid}/bundles` | member | Exhibition bundles with checksum status (and download link when `RVMC_CATALOG_URL` is set). |

## Tools library

| Method | Path | Access | Purpose |
|--------|------|--------|---------|
| GET | `/api/v1/tools` | user | Search and filter the tools library (`?os=` and others). |
| POST | `/api/v1/tools` | global admin | Upload and catalog a tool (sha256-verified). |
| GET | `/api/v1/tools/{tool_id}` | user | One tool with its provenance history. |
| PATCH | `/api/v1/tools/{tool_id}` | global admin | Edit tool metadata. |
| POST | `/api/v1/tools/{tool_id}/events` | global admin | Add a provenance event. |
| DELETE | `/api/v1/tools/{tool_id}` | global admin | Remove a tool (`?remove_file=true` deletes the file). |
| GET | `/api/v1/tools/fakecd`, `/api/v1/tools/fakecd/{name}` | user | Built tool CDs and their contents. |
| POST | `/api/v1/tools/fakecd` | global admin | Pack selected tools into an insertable ISO. |
| DELETE | `/api/v1/tools/fakecd/{name}` | global admin | Delete a built tool CD. |

## Plugins

| Method | Path | Access | Purpose |
|--------|------|--------|---------|
| GET | `/api/v1/plugins` | user | Plugins in the global registry (`RVMC_PLUGINS_DIR`). |
| POST | `/api/v1/plugins/reload` | global admin | Reload the global registry. |
| GET | `/api/v1/plugins/state` | user | State output of the global plugins. |
| GET | `/api/v1/plugins/spec` | user | The plugin contract: manifest schema, registry methods, directory layout. |
| GET | `/api/v1/projects/{pid}/plugins` | member | Plugins bound for this project. |
| GET | `/api/v1/projects/{pid}/plugins/files` | member | Files in the project's plugin workspace. |
| GET, PUT | `/api/v1/projects/{pid}/plugins/file` | member | Read (`?path=`) or write one workspace file. |
| POST | `/api/v1/projects/{pid}/plugins/scaffold` | member | Create a plugin skeleton in the workspace. |
| POST | `/api/v1/projects/{pid}/plugins/bind` | project admin | Load the project's plugins and serve them. |
| GET | `/api/v1/projects/{pid}/plugins/state` | member | State output of the project's bound plugins. |
| GET, POST | `/plugins/{path}` | see below | Plugin content; `/plugins/<pid>/…` for a project's plugins. |
| GET, POST | `/_plugin/{pid}/{path}` | public | Request handler of a project's backend-shim plugin, for the guest proxy chain. |

`/plugins/…` checks the origin: behind the trusted proxy (`X-RVMC-Proxy` matches) the caller is
authenticated and, for a project path, must be a member; a request from a guest network
(`RVMC_GUEST_NETWORK_CIDRS`) reaches only the backend request handler, never the plugin UI; any
other request is `401`. `/_plugin/…` serves only the request handler (the public backend data a
guest gets) and has no authentication.

## Wayback cache (per project)

| Method | Path | Access | Purpose |
|--------|------|--------|---------|
| POST | `/api/v1/projects/{pid}/wbc/enable`, `…/disable` | member | Start or stop the project's wayback-cache proxy. |
| GET | `/api/v1/projects/{pid}/wbc/status` | member | Proxy status. |
| GET, PUT | `/api/v1/projects/{pid}/wbc/config` | member | Target date, speed, access mode, WARC order. |
| GET, POST | `/api/v1/projects/{pid}/wbc/warcs` | member | List or attach WARC files. |
| DELETE | `/api/v1/projects/{pid}/wbc/warcs/{wid}` | member | Remove a WARC. |
| PUT | `/api/v1/projects/{pid}/wbc/warcs/order` | member | Set WARC priority. |
| POST | `/api/v1/projects/{pid}/wbc/spider` | member | Pre-crawl a URL into the cache. |
| GET | `/api/v1/projects/{pid}/wbc/spider/status` | member | Crawl progress. |
| GET | `/api/v1/projects/{pid}/wbc/ca.crt` | member | Download the project's root CA (PEM). |
| POST | `/api/v1/projects/{pid}/instances/{iid}/wbc/ca/install` | member | Install that CA into the guest's trust stores. |

## Workspace, chat, notes

| Method | Path | Access | Purpose |
|--------|------|--------|---------|
| POST | `/api/v1/projects/{pid}/code/start`, `…/stop` | member | Start or stop the project's code-server. |
| GET | `/api/v1/projects/{pid}/code/status` | member | code-server status. |
| GET | `/api/v1/projects/{pid}/authz` | member | Forward-auth target for the per-project code-server and cache routes. |
| GET | `/api/v1/projects/{pid}/chat/models` | member | Model list of the chat (empty when not configured). |
| POST | `/api/v1/projects/{pid}/chat` | member | One chat turn with the project's MCP tools. |
| GET, POST | `/api/v1/projects/{pid}/chats` | member | List or create persisted chats. |
| GET, DELETE | `/api/v1/projects/{pid}/chats/{cid}` | member | Load or delete a chat. |
| POST | `/api/v1/projects/{pid}/chats/{cid}/message` | member | Send a message in a persisted chat. |
| WebSocket | `/ws/projects/{pid}/notes` | member | Live collaborative project notes. |

## Bug reports

| Method | Path | Access | Purpose |
|--------|------|--------|---------|
| POST | `/api/v1/bug-reports` | user (member of the named project/instance) | File a "Report a problem" bundle. |
| GET | `/api/v1/bug-reports` | global admin | List reports. |
| GET | `/api/v1/bug-reports/{rid}` | global admin | The full report bundle. |
| GET | `/api/v1/bug-reports/{rid}/screenshot` | global admin | The VM screenshot taken with the report. |

See [Bug reports](/reference/rvmc-features/#bug-reports).

## MCP

The workbench also serves its tools over MCP (streamable HTTP), mounted at:

- `/mcp/<pid>`: one endpoint per project, scoped to that project.
- `/mcp`: the global operator endpoint (all projects).

The MCP gate is separate from the REST auth and applies in both auth modes. It admits a request
when one of these holds:

- it carries the shared token `RVMC_MCP_TOKEN` in `X-RVMC-MCP-Token` or as `Authorization: Bearer`;
- on `/mcp/<pid>`: it carries that project's derived token or a minted `rvmctl_<pid>_…` API token
  of that project (minted tokens are not accepted on the global `/mcp`);
- it carries `X-authentik-username` together with a matching `X-RVMC-Proxy`.

Otherwise the answer is `401 mcp: unauthorized`. If `RVMC_MCP_TOKEN` is still the shipped default
`changeme-mcp-token`, rvmc does not mount any MCP endpoint; REST stays available. The tools
themselves are listed in [MCP tools](/contributing/mcp-tools/).

## Web app

Every other `GET` path returns the web app (`index.html`); static files are served from `/assets`.
