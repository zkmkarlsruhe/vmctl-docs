# vmctl Documentation

[![ZKM](https://img.shields.io/badge/ZKM-Karlsruhe-blue)](https://zkm.de)
[![ZKM Open Source](https://img.shields.io/badge/ZKM-Open%20Source-blue)](https://github.com/zkmkarlsruhe)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **Made with and by AI.** The code, tests and documentation were written by AI agents. Verified by automated tests, a CI merge gate and a conservator in the loop. [How this was made](https://vmctl.org/how-this-was-made/)

Documentation for the vmctl born-digital-art conservation platform, and the source for
docs.vmctl.org. Developed at **ZKM | Center for Art and Media Karlsruhe**.

## Overview

**vmctl** is a toolkit for keeping born-digital artworks alive: tear a work apart to
find out what it is, rebuild the machine it needs, and run it again. It was built at
[ZKM | Center for Art and Media Karlsruhe](https://zkm.de) and is released open source.

It has **three parts** — the three stages a work passes through, from a dead bundle of
bytes to a piece running on a gallery wall:

1. **Autopsy** (*analysis*) — [artwork-autopsy](https://github.com/zkmkarlsruhe/artwork-autopsy). It unpacks an artwork
   bundle, works out what the work is, what runtime it needs, and — crucially for a broken
   piece — **every network host it reaches** (so you know what to restore). An agentic
   analyst maps the crucial parts and writes a conservation report.
2. **Research** (*the workbench*) — [rvmc](https://github.com/zkmkarlsruhe/research-vm-controller), the Research VM
   Controller. It clones era-correct virtual machines (Windows 98 … 11, classic Mac OS),
   boots the artwork inside one, captures its network traffic, and lets you fix, verify,
   and save the running state.
3. **Exhibition** (*the locked runner*) — [**evmctl**](https://github.com/zkmkarlsruhe/exhibition-vm-controller), the Exhibition VM
   Controller. A work analyzed and verified in the research
   workbench gets **locked into evmctl**: a frozen, reproducible, long-running exhibition
   instance a museum can switch on every morning without touching the research tooling.
   rvmc is in fact built *on top of* evmctl's foundation.

The lifecycle: **bring your artwork → autopsy → rebuild & verify in the
research workbench → lock it into evmctl for exhibition.**

> **Where this actually stands (built in steps).** Today the working, documented system is
> **parts 1 and 2 — autopsy + the rvmc research workbench.** Autopsy is in good shape; rvmc
> already ships a broad library of era-correct golden images and is being refined on the
> *agentic* side (the analyst/agent that drives a VM). **The hand-off to evmctl is built**:
> promotion, the baking catalog and `evmctl-import`, proven end to end against a real golden
> image; carrying the baked image to the gallery machine is a manual copy. These docs describe
> what works now and flag what's planned.

---

## The whitepaper

For the full technical picture of the whole system — the conservation problem, the architecture,
the agentic analysis, and what's built versus planned — read
**[the vmctl whitepaper](whitepaper/whitepaper.md)** (rendered: [PDF](https://research.vmctl.org/whitepaper.pdf)).

## Read this first

- **An artist or art historian?** → [Getting started for artists & historians](getting-started/for-artists-and-historians.md).
  Short version: **you don't have to set any of this up yourself.** ZKM can provide the
  infrastructure — but the AI that reads your artwork costs money, so **you bring your own
  AI key**. See [Bring your own AI](guides/bring-your-own-ai.md).
- **A conservator or researcher?** → [Getting started for conservators](getting-started/for-conservators.md).
- **Want to run it yourself?** → [Self-host quickstart](getting-started/quickstart-self-host.md).
- [How it fits together](getting-started/how-it-fits-together.mdx) — the whole toolkit on one page: the three stages and what they pass between.
- [Archive, workbench, exhibition](getting-started/archive-workbench-exhibition.md) — what is kept permanently and what is a replaceable exhibition copy.

## Guides

- [Bring your artwork](guides/bring-your-artwork.md) — the full lifecycle, step by step.
- [The autopsy](guides/the-autopsy.md) — what the analysis does and how to read the report.
- [The workbench](guides/the-workbench.md) — the research VM controller in use.
- [Network & egress](guides/network-and-egress.md) — what a guest may reach, and how it is captured.
- [The exhibition](guides/the-exhibition.md) — promoting a verified work to the exhibition controller.
- [Bring your own AI](guides/bring-your-own-ai.md) — why, how, which providers, and the security model.
- [Working in the VM](guides/working-in-the-vm.md) — save-points, network capture, exhibition staging.

## Operations (self-hosting / deployment)

- [Install & deploy](operations/install-and-deploy.md)
- [Auth modes](operations/auth-modes.md) — single-user `local` vs. multi-tenant `forward`.
- [AI configuration](operations/ai-configuration.md) — server LLM config, per-group keys, the OWUI boundary.
- [Group AI-key runbook](operations/setup-group-ai-keys.md) — mint a LiteLLM key + set the group's Authentik attribute.
- [Dependencies](operations/dependencies.md) — what you actually need, in tiers.

## Contributing

- [Architecture](contributing/architecture.md)
- [Runtime modules](contributing/runtime-modules.md) — how autopsy learns a new file type, and the per-OS guest agents.
- [MCP tools](contributing/mcp-tools.md) — the agent tool surface.

## Reference

- [Configuration](reference/configuration.md) — every environment variable.
- [Autopsy modules](reference/autopsy-modules.md) — the analysis package, module by module.
- [Goldens & guest agents](reference/goldens-and-guest-agents.md) — the base-image catalog and the per-OS agents.
- [Glossary](reference/glossary.md) — the vocabulary in plain language, with established equivalents.
- [Longevity & exit](reference/longevity-and-exit.md) — swappable parts, leaving the tool, emulator pinning.
- [Licensing & sharing](reference/licensing.md) — what is shared publicly and what is not.

---

## The one thing to understand about cost

Running old software is cheap — a VM is a VM. **Reading and understanding an artwork is
where the cost lives**, because that is done by a large language model, and every serious
work means a lot of tokens. So the deal we offer is simple:

> **We are happy to provide the infrastructure. You bring your own AI.**

The whole system is designed around that: you point it at *your* OpenAI-compatible
endpoint and *your* key, and you pay your provider directly for what your artwork costs
to analyze. See [Bring your own AI](guides/bring-your-own-ai.md).

## Project & credits

**vmctl is a project of [ZKM | Center for Art and Media Karlsruhe](https://zkm.de).**
Head researcher: **Marc Schütze** (ZKM). It grows out of ZKM's work on running born-digital
art, and shares lineage with ZKM's *exhibition-vm-controller* (evmctl).

**Source.** The code is open source on GitHub, under the ZKM org —
**[github.com/zkmkarlsruhe](https://github.com/zkmkarlsruhe)**:
[`artwork-autopsy`](https://github.com/zkmkarlsruhe/artwork-autopsy),
[`research-vm-controller`](https://github.com/zkmkarlsruhe/research-vm-controller),
[`exhibition-vm-controller`](https://github.com/zkmkarlsruhe/exhibition-vm-controller),
[`vmctl-core`](https://github.com/zkmkarlsruhe/vmctl-core) and
[`wayback-mcp`](https://github.com/zkmkarlsruhe/wayback-mcp). These docs are served at
**[docs.vmctl.org](https://docs.vmctl.org)**.

## License

MIT — a ZKM open-source project.
`Copyright (c) 2026 Marc Schütze @ ZKM | Center for Art and Media Karlsruhe`.

## Made with and by AI

**The code, the tests and the documentation in this repository were written by AI agents, directed
by one conservator at ZKM.** Not assisted, not autocompleted. The full statement is at
[vmctl.org/how-this-was-made](https://vmctl.org/how-this-was-made/).

**How it is verified.**

- **Automated tests.** Every change runs the test suite in CI, on synthetic bytes rather than lucky
  fixtures.
- **A CI merge gate.** A change reaches `main` only when its full pipeline is green.
- **A conservator in the loop.** A conservator sets every task, checks the results against real
  artworks and decides what ships.
- **Evidence, not assertions.** Facts are extracted deterministically and carry their evidence.
  Coverage is reported honestly, including where a walk only got halfway. Formats we
  reverse-engineer are written down, so a finding can be re-derived by someone who does not trust
  us.

**Why.** Media-art conservation has an enormous surface and a tiny workforce: every work is a
different decade, a different runtime, a different undocumented format. Covering that by hand, at
the pace works are decaying, is not something a one-person team does. The comparison is not
"AI-written tool vs. hand-written tool". It is "this tool vs. no tool", while the disks keep
failing.

**Limits.** Generated code still carries generated blind spots, so anything these tools assert
about an artwork is a starting point for a conservator, never a verdict.

## ZKM house font

The ZKM house typeface (Serendipity, `src/fonts/*.woff`) is licensed and not part of the public
repository. `astro.config.mjs` loads `src/styles/fonts.css` only when the font files are present;
without them the site falls back to a system font stack.
