---
title: "Multi-tenant server"
---

This guide sets up rvmc as a shared server: several users, each seeing only their own projects,
behind **Traefik** and **Authentik** forward-auth (`RVMC_AUTH_MODE=forward`). It follows the
reference deployment in the `vmctl-deploy` repository (`traefik/dynamic/`, `authentik-bootstrap.py`,
`host/rvmc.service`) and the rvmc code that reads it (`rvmc/auth.py`, `rvmc/spawner.py`,
`rvmc/wbc.py`, `rvmc/authentik.py`).

For one user on one machine you need none of this: use `RVMC_AUTH_MODE=local` and the
[self-host quickstart](/getting-started/quickstart-self-host/).

The examples use these names. Replace them with your own:

| Name | Role |
|------|------|
| `app.example.org` | the workbench (rvmc SPA, API, WebSockets, screen, per-project routes) |
| `sso.example.org` | Authentik, with its embedded outpost |
| `chat.example.org` | optional chat service (Open WebUI), see [AI configuration](/operations/ai-configuration/) |

## Topology

- **rvmc runs on the host**, not in a container, because it drives libvirt/KVM directly. It is a
  systemd user unit that runs `rvmc serve` on port `8000`; the noVNC websocket proxy listens on
  port `6080`.
- **Traefik runs in Docker** and reaches the host as `host.docker.internal`. All vmctl routers use
  an entrypoint named `web` and carry no `tls:` section; TLS is terminated in front of it (an edge
  proxy, or a TLS entrypoint you add yourself).
- **Authentik** authenticates every browser request through its embedded outpost. It only proves
  identity and passes the group claim; rvmc decides per project from the groups.
- **Per-project containers** (code-server, wayback cache proxy) are started by rvmc with
  `docker compose`, each project on its own Docker network. rvmc writes their Traefik routes into
  the Traefik file-provider folder at runtime.

```
browser ──TLS──> edge ──> Traefik (entrypoint "web", file provider = RVMC_TRAEFIK_DYNAMIC_DIR)
                            │  strip-ak → authentik (forward-auth to sso.example.org) → inject-proxy
                            ├─ app.example.org/            → host.docker.internal:8000  (rvmc)
                            ├─ app.example.org/ws/…        → host.docker.internal:8000  (rvmc WebSockets)
                            ├─ app.example.org/websockify/ → host.docker.internal:6080  (noVNC)
                            ├─ /project_<pid>/code/        → code-project_<pid>:8080    (network proj_<pid>)
                            └─ /project_<pid>/wbc/         → wbc-project_<pid>:8888     (network proj_<pid>)
```

## How identity reaches rvmc

In `forward` mode rvmc reads the user only from forward-auth headers (`rvmc/auth.py`,
`current_user`):

1. **Trusted hop first.** The request must carry `X-RVMC-Proxy` equal to `RVMC_PROXY_SECRET`
   (constant-time compare). Missing, wrong, or an empty `RVMC_PROXY_SECRET` gives
   `401 untrusted proxy` before any identity header is read. Traefik sets this header with the
   `inject-proxy` middleware and overwrites any copy the client sent. A container or LAN peer that
   reaches port `8000` directly cannot produce it.
2. **User name** from `X-authentik-username` (fallbacks: `X-forwarded-preferred-username`,
   `X-forwarded-user`). No user name gives `401 not authenticated`.
3. **Groups** from `X-authentik-groups`, split on `|` (Authentik's separator) or `,`.
4. **Global role** from the groups: a group in `RVMC_OWNER_GROUPS` (default `["rvmc-owner"]`)
   makes the user owner, a group in `RVMC_ADMIN_GROUPS` (default `["rvmc-admin"]`) makes a global
   admin, anything else is a researcher.
5. **Per-project authority** from the convention groups: `proj-<pid>` is a member of project
   `<pid>`, `proj-<pid>-admin` an admin of that project only (and also a member). A project admin
   gets `403` on other projects.

Requests with `Authorization: Bearer <token>` (API tokens issued by rvmc) take a separate router
that skips Authentik; rvmc validates and project-scopes the token itself. See
[Auth modes](/operations/auth-modes/) for the mode itself.

## Traefik dynamic configuration

Point Traefik's file provider at one folder and let it watch for changes. That folder is also
`RVMC_TRAEFIK_DYNAMIC_DIR`: rvmc must be able to write into it, and Traefik loads **every** `*.yml`
in it. The Traefik container needs `host.docker.internal` mapped to the host gateway
(`extra_hosts: ["host.docker.internal:host-gateway"]`).

The files below are the reference files with the site-specific parts removed.

### `authentik-fa.yml` — forward-auth middleware and outpost route

```yaml
http:
  routers:
    authentik-outpost:
      rule: "PathPrefix(`/outpost.goauthentik.io/`)"
      entrypoints: [web]
      priority: 100
      service: authentik-outpost
  middlewares:
    authentik:
      forwardAuth:
        address: "https://sso.example.org/outpost.goauthentik.io/auth/traefik"
        trustForwardHeader: true
        authResponseHeaders:
          - X-authentik-username
          - X-authentik-groups
          - X-authentik-email
          - X-authentik-name
          - X-authentik-uid
          - X-authentik-jwt
          - X-authentik-meta-provider
          - X-authentik-meta-app
  services:
    authentik-outpost:
      loadBalancer:
        servers:
          - url: "https://sso.example.org"
```

The `/outpost.goauthentik.io/` route carries the login redirect and callback to the outpost. If this
file is missing, rvmc writes it on the first project create, with the host taken from
`RVMC_AUTHENTIK_HOST`. It never overwrites an existing file.

### `security-headers.yml` — header hygiene and rate limits

`strip-ak` removes every identity header a client could forge, before the forward-auth middleware
adds the verified ones. `strip-ak-token` is the same for the Bearer router, except that the
`X-OpenWebUI-User-*` headers pass: the chat service calls `/mcp/<pid>` server-to-server with them,
and rvmc honours them only together with the MCP token.

```yaml
http:
  middlewares:
    ratelimit-auth:
      rateLimit:
        average: 10
        burst: 20
        period: 1s
        sourceCriterion:
          ipStrategy:
            depth: 0

    strip-ak:
      headers:
        customRequestHeaders:
          X-authentik-username: ""
          X-authentik-groups: ""
          X-authentik-email: ""
          X-authentik-name: ""
          X-authentik-uid: ""
          X-authentik-jwt: ""
          X-authentik-meta-provider: ""
          X-authentik-meta-app: ""
          X-forwarded-user: ""
          X-forwarded-preferred-username: ""
          X-OpenWebUI-User-Name: ""
          X-OpenWebUI-User-Email: ""
          X-OpenWebUI-User-Role: ""
          X-OpenWebUI-User-Groups: ""

    strip-ak-token:
      headers:
        customRequestHeaders:
          X-authentik-username: ""
          X-authentik-groups: ""
          X-authentik-email: ""
          X-authentik-name: ""
          X-authentik-uid: ""
          X-authentik-jwt: ""
          X-authentik-meta-provider: ""
          X-authentik-meta-app: ""
          X-forwarded-user: ""
          X-forwarded-preferred-username: ""
```

The reference file also defines `sec-headers` / `sec-headers-app` (HSTS, `nosniff`, frame deny,
referrer and permissions policy, a CSP) and a general `ratelimit`. Add them as hardening if you
want them.

### `proxy-secret.yml` — the trusted-hop secret

```yaml
http:
  middlewares:
    inject-proxy:
      headers:
        customRequestHeaders:
          X-RVMC-Proxy: "REPLACE_WITH_RVMC_PROXY_SECRET"
```

Generate the value with `openssl rand -hex 32`, use the same value for `RVMC_PROXY_SECRET`, and
keep the file out of git (`chmod 600`). Keep any template of this file **outside** the dynamic
folder: a second `inject-proxy` definition in the folder can shadow the real one, and then every
authenticated request is `401`. If the file is missing, Traefik reports the middleware as missing
and the routers that use it do not load.

### `controller.yml` — the workbench

Two routers. Requests with a Bearer token skip Authentik and win by priority; everything else (the
browser SPA) goes through forward-auth.

```yaml
http:
  routers:
    controller-api-token:
      rule: "HostRegexp(`app\\..+`) && HeaderRegexp(`Authorization`, `Bearer `)"
      priority: 200
      entrypoints: [web]
      middlewares: [ratelimit-auth@file, strip-ak-token@file, inject-proxy@file]
      service: controller
    controller:
      rule: "HostRegexp(`app\\..+`)"
      entrypoints: [web]
      middlewares: [strip-ak@file, authentik@file, inject-proxy@file]
      service: controller
  services:
    controller:
      loadBalancer:
        servers:
          - url: "http://host.docker.internal:8000"
```

The rules match any host that starts with `app.`. Use ``Host(`app.example.org`)`` if Traefik
serves other sites with that prefix.

### `ws.yml` — rvmc WebSockets

rvmc serves its WebSocket routes under `/ws/` (for example the per-instance audio stream). No prefix
is stripped.

```yaml
http:
  routers:
    controller-ws:
      rule: "HostRegexp(`app\\..+`) && PathPrefix(`/ws`)"
      priority: 100
      entrypoints: [web]
      middlewares: [strip-ak@file, authentik@file, inject-proxy@file]
      service: controller-ws
  services:
    controller-ws:
      loadBalancer:
        servers:
          - url: "http://host.docker.internal:8000"
```

### `vnc.yml` — the screen

The browser opens the noVNC WebSocket at `/websockify/`; Traefik strips the prefix and forwards to
websockify on port `6080`. The session token in the query string survives the strip.

```yaml
http:
  routers:
    vnc:
      rule: "HostRegexp(`app\\..+`) && PathPrefix(`/websockify`)"
      priority: 100
      entrypoints: [web]
      service: vnc
      middlewares: [strip-ak@file, authentik@file, inject-proxy@file, vnc-strip]
  middlewares:
    vnc-strip:
      stripPrefix:
        prefixes: ["/websockify"]
  services:
    vnc:
      loadBalancer:
        servers:
          - url: "http://host.docker.internal:6080"
```

### Files rvmc writes at runtime

When a project starts its code-server, rvmc writes `project_<pid>.yml` into
`RVMC_TRAEFIK_DYNAMIC_DIR`; when it starts the project's wayback cache proxy, it writes
`project_<pid>_wbc.yml`. `down` removes them again. Both use the same chain plus a per-project
membership check against rvmc:

```yaml
# project_<pid>.yml (code-server); project_<pid>_wbc.yml is the same with
# p-<pid>-wbc, /project_<pid>/wbc/ and http://wbc-project_<pid>:8888
http:
  routers:
    p-<pid>-code:
      rule: "PathPrefix(`/project_<pid>/code/`)"
      entrypoints: [web]
      service: p-<pid>-code
      middlewares: [strip-ak@file, authentik@file, inject-proxy@file, p-<pid>-authz, p-<pid>-code-strip]
  middlewares:
    p-<pid>-code-strip:
      stripPrefix:
        prefixes: ["/project_<pid>/code"]
    p-<pid>-authz:
      forwardAuth:
        address: "http://host.docker.internal:8000/api/v1/projects/<pid>/authz"
        trustForwardHeader: true
  services:
    p-<pid>-code:
      loadBalancer:
        servers:
          - url: "http://code-project_<pid>:8080"
```

The code-server runs with `--auth none`; the route is its only gate. These files reference
`strip-ak@file`, `authentik@file` and `inject-proxy@file`, so the static files above must be in
the same folder.

`RVMC_TRAEFIK_DYNAMIC_DIR` has no default. While it is unset, writing a route fails with an error
and the project's code-server or wayback cache gets no route.

## Per-project containers and networks

For each project rvmc keeps a work folder under `RVMC_SPAWNER_WORK_DIR` (default
`<RVMC_STATE_DIR>/projects`):

| Item | Name |
|------|------|
| compose file, code-server | `<work dir>/project_<pid>/compose.yml` |
| compose file, wayback cache | `<work dir>/project_<pid>/wbc.compose.yml` |
| compose project | `project_<pid>` (shared by both files) |
| Docker network | `proj_<pid>` |
| containers | `code-project_<pid>`, `wbc-project_<pid>`, `wbc-redis-project_<pid>`, `wbc-pywb-project_<pid>` (pywb only when archiving is on) |

Each project's containers sit only on `proj_<pid>`, so project A cannot reach project B's
containers. To route to them, rvmc runs `docker network connect proj_<pid> <RVMC_TRAEFIK_CONTAINER>`
on start (default container name `vmctl-traefik-1`) and disconnects and removes the network after
the last container of the project is gone. Set `RVMC_TRAEFIK_CONTAINER` to the name of your Traefik
container. The containers reach rvmc as `host.docker.internal`.

The wayback cache proxy is also published on the libvirt gateway (`RVMC_WBC_GUEST_GATEWAY`) at a
per-project port from `RVMC_WBC_HOST_PORT_BASE`, so the guest VM, which is not on the Docker network,
can use it. Its image comes from `RVMC_WBC_IMAGE`, see
[Dependencies](/operations/dependencies/#wayback-cache-proxy-image).

## Authentik

### Bootstrap script

`authentik-bootstrap.py` in `vmctl-deploy` prepares Authentik through its API. It is idempotent.
It needs an admin API token in `AKTOK` and reads `STACK_DOMAIN`, `AK_BASE` (API base URL, default
`http://127.0.0.1`), `AK_HOST` (`Host:` header, default `auth.<STACK_DOMAIN>`) and `CHAT_HOST`
(default `chat.<STACK_DOMAIN>`). It:

1. looks up the default implicit-consent authorization flow, the default invalidation flow, a
   signing key pair and the `openid` / `email` / `profile` scope mappings;
2. creates a `groups` scope mapping (`rvmc-groups`) that returns the user's group names, if none
   exists;
3. creates the OAuth2/OpenID provider `rvmc-owui` for the chat service, with a strict redirect URI
   `http://<CHAT_HOST>/oauth/oidc/callback` (change it to `https://` in Authentik if the chat
   service runs under TLS), or updates the scope mappings of an existing one;
4. creates the application `rvmc-owui` for that provider;
5. creates the groups `rvmc-master`, `rvmc-admin`, `rvmc-users`, `proj-demo` and `proj-demo-admin`;
6. prints `OAUTH_CLIENT_ID`, `OAUTH_CLIENT_SECRET` and `OPENID_PROVIDER_URL` for the chat service.

Its header describes how to give the `akadmin` user a password and mint a non-expiring API token
with `ak shell`.

The script creates `rvmc-master`, but rvmc's default owner group is `rvmc-owner`. Either set
`RVMC_OWNER_GROUPS='["rvmc-master"]'` or put the owner into a group named `rvmc-owner`.
`rvmc-users` gives no project access by itself; it marks chat users.

### What rvmc provisions itself

With `RVMC_AUTHENTIK_URL`, `RVMC_AUTHENTIK_HOST` and `RVMC_AUTHENTIK_TOKEN` set, rvmc maintains the
rest through the Authentik API on every project create (`rvmc/authentik.py`):

- one shared proxy provider `rvmc-app-proxy` in mode `forward_single` with the external host
  `RVMC_AUTHENTIK_EXTERNAL_HOST` (default `https://app.<RVMC_STACK_DOMAIN>`), the application
  `rvmc-app` for it, and its attachment to the embedded outpost. The application is open to any
  authenticated user;
- the two groups of the project, `proj-<pid>` and `proj-<pid>-admin`.

These calls are best-effort: if Authentik is unreachable, the project is still created and the
result reports the failure. Users are added to a project through the workbench ("onboard"), which
puts them into these groups.

The embedded outpost needs its `authentik_host` set to the public Authentik URL
(`https://sso.example.org`), otherwise logins are redirected to the outpost's internal address.

## The rvmc service

rvmc runs as a systemd **user** unit. Example for a user `vmctl` with everything under
`/home/vmctl/vmctl`:

```ini
# ~/.config/systemd/user/rvmc.service
[Unit]
Description=Research VM Controller
After=network.target libvirtd.service

[Service]
Type=simple
WorkingDirectory=/home/vmctl/vmctl/research-vm-controller
Environment=PATH=/home/vmctl/.local/bin:/usr/bin:/bin
Environment=RVMC_STATE_DIR=/home/vmctl/vmctl/state
Environment=RVMC_CATALOG_PATH=/home/vmctl/vmctl/research-vm-controller/bases/catalog.yaml
Environment=RVMC_WORK_CATALOG_DIR=/home/vmctl/vmctl/works
Environment=RVMC_PLUGINS_DIR=/home/vmctl/vmctl/rvmc-plugins
Environment=RVMC_STACK_DOMAIN=example.org
ExecStart=/home/vmctl/.local/bin/poetry run rvmc serve --host 0.0.0.0 --port 8000
Restart=on-failure
RestartSec=3

[Install]
WantedBy=default.target
```

Put the deployment settings and secrets into a drop-in that only the service user can read
(`chmod 600`):

```ini
# ~/.config/systemd/user/rvmc.service.d/10-forward.conf
[Service]
Environment=RVMC_AUTH_MODE=forward
Environment=RVMC_API_HOST=0.0.0.0
Environment=RVMC_WEBSOCKIFY_LISTEN=0.0.0.0
# same value as X-RVMC-Proxy in proxy-secret.yml
Environment=RVMC_PROXY_SECRET=<openssl rand -hex 32>
# Traefik file-provider folder and container
Environment=RVMC_TRAEFIK_DYNAMIC_DIR=/home/vmctl/vmctl/traefik/dynamic
Environment=RVMC_TRAEFIK_CONTAINER=<your traefik container>
# Authentik admin API (project groups, shared gate)
Environment=RVMC_AUTHENTIK_URL=https://sso.example.org
Environment=RVMC_AUTHENTIK_HOST=sso.example.org
Environment=RVMC_AUTHENTIK_TOKEN=<authentik admin API token>
Environment=RVMC_AUTHENTIK_EXTERNAL_HOST=https://app.example.org
# single quotes keep the JSON quotes intact
Environment='RVMC_OWNER_GROUPS=["rvmc-master"]'
# MCP endpoints stay unmounted while this is empty
Environment=RVMC_MCP_TOKEN=<openssl rand -hex 32>
# per-project wayback cache proxy, see Dependencies
Environment=RVMC_WBC_IMAGE=<registry>/wayback-cache-proxy:<tag>
```

Optional, for the AI features (see [AI configuration](/operations/ai-configuration/)):
`RVMC_OWUI_URL`, `RVMC_OWUI_API_KEY`, `RVMC_LLM_URL`, `RVMC_LLM_KEY`, `RVMC_AGENT_MODEL`,
`RVMC_CODE_AI_CHAT_MODEL`, `RVMC_CODE_AI_AUTOCOMPLETE_MODEL`. The model variables are empty by
default; each feature stays off until you set its model. All variables are listed in the
[Configuration reference](/reference/configuration/).

Then:

```bash
systemctl --user daemon-reload
systemctl --user enable --now rvmc
loginctl enable-linger vmctl    # keep the user unit running without a login session
```

The service user must be in the `docker` group (rvmc calls `docker` and `docker compose`) and
needs access to libvirt (`qemu:///system`). Root-only host calls (iptables for the guest web store
and the transparent intercept) go through `RVMC_SUDO_CMD` (default `sudo -n`).

### Binding and the host firewall

rvmc and websockify bind `0.0.0.0` so that Traefik, inside a Docker network, can reach them through
`host.docker.internal`. Restrict ports `8000` and `6080` with a default-deny host firewall that
accepts them only from the Docker bridge networks. Do not bind them to the default Docker bridge
gateway: Traefik on a compose network does not reach it.

## Optional hardening

The reference deployment adds more that is not needed for a working setup:

- an IP reputation / intrusion-prevention middleware (for example a CrowdSec bouncer) in front of the
  controller routers;
- IP allowlists for administrative routes;
- the `sec-headers` / `sec-headers-app` header middlewares and the general `ratelimit`;
- TLS certificates managed by your own certificate tooling.

## Checklist

1. DNS for `app.example.org` and `sso.example.org` points at the edge.
2. Authentik runs; bootstrap script done; outpost `authentik_host` set.
3. Traefik file provider watches `RVMC_TRAEFIK_DYNAMIC_DIR`, which holds `authentik-fa.yml`,
   `security-headers.yml`, `proxy-secret.yml`, `controller.yml`, `ws.yml` and `vnc.yml`.
4. `RVMC_PROXY_SECRET` equals the `X-RVMC-Proxy` value.
5. rvmc unit runs; `https://app.example.org/` redirects to the Authentik login and then shows the
   workbench.
6. A user in `proj-<pid>` sees project `<pid>` and only that one.
