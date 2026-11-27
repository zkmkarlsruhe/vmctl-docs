# AGENTS.md: vmctl-docs

Engineering rules for all vmctl repos: https://docs.vmctl.org/contributing/engineering/
(source: `vmctl-docs/contributing/engineering.md`). They apply here in full: size limits,
structure, code style, tests, workflow. This file adds only what is specific to this repo.

docs.vmctl.org (Astro Starlight). Public; `contributing/engineering.md` is the canonical rule set for all vmctl repos.

## Gate

Run before every push. These are the commands of the CI `check` job; the pipeline is the authority.

```sh
npm ci
npm run build
```

## Repo specifics

- Public site: no internal hostnames, credentials, artwork data or unreleased plans.
- A new page needs its sidebar entry in `astro.config.mjs`.
- Changing `contributing/engineering.md` changes the rules for every repo: keep it short and keep each repo's `AGENTS.md` consistent with it.
