---
title: "Runtime modules & guest agents"
---

Two extension points that most contributions touch: teaching **autopsy** to understand a new kind of
file, and giving **rvmc** a guest agent for another operating system.

## Autopsy: per-kind extractors

Autopsy handles each kind of code with its own module, and every module obeys the same doctrine:

> **A module EXTRACTS generic signals. It never JUDGES, never validates, never fits one artwork.**

That is the load-bearing rule. A module surfaces facts (formats, strings, references, network-protocol
indicators) fairly and hands them up; the analyst reconstructs and decides. Concretely:

- **No validation / no scheme-matching.** Don't "clean" or regex-filter URLs — a work may construct a
  URL over several steps, and a scheme filter would drop it. Surface the protocol indicator and let the
  analyst read the code.
- **No set-fitting.** A rule that happens to be true for one artwork (drop this extension, prefer that
  file) must not be hardcoded — build something that can't *starve* one source in favor of another
  (fair, round-robin allocation; normalized dedup).
- **No starvation.** Every source gets a fair share of attention even in a huge tree; if you must cap,
  **log what was dropped** — never silent truncation.

Practical shape of a new extractor:

1. It registers itself (side-effect import) and runs over the unpacked members it recognizes.
2. It emits **findings** (kind/layer/summary/evidence) — generic signals, deduped.
3. If it can go deeper on demand, it exposes a deep-read the analyst can call as a tool.
4. Reuse the shared network probe rather than writing a parallel URL extractor.

Existing modules (Director/Lingo, PE/ELF, installers, media, etc.) are the templates. Add tests that
assert *extraction*, not classification — the AI does classification, so don't bake a verdict into a
deterministic test.

### Installers are not automatically "not art"

An installer can be the artwork (a self-installing or packed work). Detection feeds **preflight**,
which *asks*; a module must not decide an installer is runtime bloat and drop it.

### Scoping: artwork vs. bundled runtime (distinct from preflight)

Preflight is a whole-bundle question asked once, up front. Separately, a **scoping specialist** works
*inside the analysis graph* on works that ship their whole runtime beside themselves — a JRE/JDK tree,
a `node_modules`, a Python `site-packages`, a Processing or .NET runtime. Graphed member by member,
that buries the artwork in thousands of nodes and mis-resolves the entry point into the runtime.

The same extract-then-judge split applies to scope:

- A **deterministic detector** recognises the unambiguous vendored runtimes from structural signals
  alone and **collapses each to a single opaque node** — **in the analysis graph only**. Nothing is
  deleted; the runtime still ships into the VM.
- A **scoping specialist sub-agent** judges the harder cases across ecosystems (JVM / Processing,
  .NET, JS, Python), and **prefers to keep when unsure** — excluding the artwork is worse than graphing
  a few extra dependency files.

A new extractor must respect this: don't drop or hide files a scoping decision owns. Surface them; the
graph and the specialist decide what is opaque runtime and what is the work.

## rvmc: guest agents

Every golden image ships a **guest agent** — an in-VM helper the controller talks to, so it can act
inside the guest (run commands, read/write files, send keys, screenshot, read the event log). A golden
without a working, reachable agent is not a usable golden.

Contributing a guest agent for an OS:

- Match the era. Old guests need era-appropriate runtimes (e.g. an older Python, or a native helper) —
  don't assume a modern toolchain is available in the guest.
- Provide the same capability surface the controller expects, so per-OS quirks stay behind the agent
  (cursor/mouse handling, event-log access, networking transport).
- Networking into old guests is often the hard part (NIC driver availability); document the working
  NIC and transport for the tier.

The per-OS agent builds live alongside the controller; use an existing tier (e.g. the Windows agents)
as the template and follow its capability contract.

## Testing

- Autopsy: deterministic tests over real fixtures; assert extracted signals. LLM-touching paths must
  degrade to a trace line and never crash the pipeline.
- rvmc: exercise the controller/bridge against fakes; guest-agent changes want an actual boot on the
  target tier before calling them done.
