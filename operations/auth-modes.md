---
title: "Auth modes"
---

rvmc (the research workbench) runs in one of two authentication modes, set by
`RVMC_AUTH_MODE`. The mode decides who the workbench trusts and how much infrastructure you need
around it.

## `local` — single-user self-host

```bash
RVMC_AUTH_MODE=local rvmc serve
```

- **One owner, no identity provider.** No Authentik, no OIDC, no auth database.
- The keystone that makes rvmc **fork-and-run**: clone
  [research-vm-controller](https://github.com/zkmkarlsruhe/research-vm-controller), point it at
  libvirt + your golden storage, start it. Nothing else to stand up.
- Intended for a researcher on their own machine or a small institution running a single instance.
- Use this for the [self-host quickstart](/getting-started/quickstart-self-host/).

## `forward` — multi-tenant (default)

The hardened, production posture used at ZKM:

- The app trusts the **edge**: a reverse proxy (Traefik) enforces **forward-auth** against
  **Authentik** (OIDC), plus IP allowlisting where appropriate.
- The app itself carries no in-app login — every request is authenticated before it arrives.
- Projects are scoped to groups, so each user sees only their own project's VMs and tools; the MCP
  tool endpoints are scoped per project the same way. Access is granted via the project's registry
  `groups` **or** the convention groups `proj-<pid>` / `proj-<pid>-admin` — the convention groups
  count even when the registry's stored list is empty, so membership in the Authentik group a
  provision creates is always enough.
- Needs the surrounding infrastructure: Traefik + Authentik (and Authentik's own Postgres/Redis).

This is the right mode for a shared, internet-reachable deployment with several users.

### The trusted-proxy secret (`RVMC_PROXY_SECRET`)

In `forward` mode rvmc does not trust the Authentik headers alone. A request is authenticated only
when it also carries the header `X-RVMC-Proxy` with the value of `RVMC_PROXY_SECRET`
(`rvmc/auth.py`, `_proxy_ok` and `current_user`). The comparison is constant-time.

- **Secret missing or wrong:** the request is answered `401 untrusted proxy` before any identity
  header is read.
- **`RVMC_PROXY_SECRET` empty (the default):** every forward-auth request is `401`. Set it before
  you start a `forward` deployment.

This closes a direct path to the app port: a project container or a LAN peer that reaches rvmc
without going through the proxy could otherwise send its own `X-authentik-username`.

The proxy must therefore:

1. remove any client-supplied `X-authentik-*` and `X-RVMC-Proxy` headers at the edge, and
2. set `X-RVMC-Proxy: <secret>` on every request it forwards to rvmc, overwriting a client copy.

With Traefik these are two `headers` middlewares with `customRequestHeaders`, placed in front of the
rvmc router together with forward-auth: `strip-ak` blanks the client-supplied identity headers, and
`inject-proxy` sets the secret. Keep `inject-proxy` in its own file in the dynamic folder and never
put a second definition (for example a template) there, because Traefik loads every file in that
folder. See [Multi-tenant deployment](/operations/multi-tenant/) for the full chain.

```yaml
http:
  middlewares:
    strip-ak:
      headers:
        customRequestHeaders:
          X-authentik-username: ""
          X-authentik-groups: ""
          X-authentik-email: ""
          X-authentik-name: ""
          X-authentik-uid: ""
          X-authentik-jwt: ""
    inject-proxy:
      headers:
        customRequestHeaders:
          X-RVMC-Proxy: "<the value of RVMC_PROXY_SECRET>"
```

Keep the secret out of the repository, like any other credential. The same secret gates three
other things:

- the MCP endpoints accept an `X-authentik-username` only together with a matching `X-RVMC-Proxy`
  (API tokens and the MCP token work without it);
- a chat-forwarded admin role is honoured only behind the trusted proxy;
- `/plugins/…` serves the plugin UI only to requests that carry the secret; guests on
  `RVMC_GUEST_NETWORK_CIDRS` get the backend request handler only.

`local` mode does not read the secret for the REST API.

## Choosing

| | `local` | `forward` |
|---|---|---|
| Users | one owner | many, group-scoped |
| Identity provider | none | Authentik (OIDC) |
| Extra infra | none | Traefik + Authentik (+ its PG/Redis) |
| Reachability | your machine / LAN | internet, behind the edge |
| Setup effort | minimal | full stack |

Default is `forward` (safe for a public deployment). Switch to `local` deliberately for solo use.
The scoped-per-project MCP tool surface and the read-only token scope apply in `forward`; `local`
is a single trusted owner.

## Note on the autopsy service

Autopsy runs as its own service and is typically reached by rvmc (or the CLI), not exposed directly
to end users. When you expose its API, put it behind the same edge you use for rvmc.
