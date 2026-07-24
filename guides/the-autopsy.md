---
title: "The autopsy — what the analysis does and how to read it"
---

Autopsy takes an artwork bundle and produces a **conservation-grade description**: what the work
is, what it needs to run, and everything it reaches on the network. It is deliberately split into
two layers, and understanding that split is the key to trusting the output.

## Two layers: extract vs. judge

**Deterministic layer — extracts, never decides.** Unpacking, format identification, hashing,
entry-point resolution, binary/import parsing, and a fair sweep for **every network-protocol
indicator** in the code. This layer does **no validation, no scheme-matching, no set-fitting, and
no starvation** — it surfaces generic signals fairly and hands them up. It never classifies a URL
or guesses what a work "is"; that would bias the evidence.

**Agentic layer — the analyst — judges.** A tool-using agent reads the flagged evidence (list the
tree, grep sources, read slices, unpack/deep-read on demand, walk the run graph) and reconstructs
the work: what it is, its crucial components, every network endpoint judged in context, its
unknowns, and what it deliberately left unexplored. It runs with **no step or time caps** — until
it reaches a coherent picture or you cancel.

This separation is doctrine: **deterministic tools flag files fairly; the AI reconstructs and
judges.** It's why a report about your work isn't shaped to fit some other work.

## The network mandate

For a broken artwork, its network reach is the thing you most need and most easily lose. So it's a
hard requirement:

- Every distinct network indicator is put in front of the analyst as a one-line lead with a pointer
  to the code, and the analyst **must look at all of them** — even if that means sifting many false
  positives.
- The analyst may not state where an endpoint comes from **without citing the code slice it read** —
  so it classifies each as a real endpoint, a constructed one (built up over several steps), or a
  field default, on evidence rather than a regex.
- A safety net records URLs the analyst read even if it forgot to formally note them, so nothing
  slips out of the final report.

The result: for a work dying because a host is gone, you get the host — to restore it or serve it
from an archive.

## From "endpoint gone" to a revival contract — wayback-mcp

Naming a dead host is only half the answer; the other half is *what it served*. The analyst settles
that **during the analysis**, using a **shared `wayback-mcp`** MCP server over the Internet Archive's
Wayback Machine. It exposes four read-only tools:

- **`wayback_snapshots`** — the CDX index: every capture of a URL, with timestamp, status and
  content-type, scoped to the work's own era.
- **`wayback_available`** — the single capture closest to a chosen moment.
- **`wayback_fetch`** — the **ground truth**: the archived capture's actual bytes and content-type.
- **`wayback_prognosis`** — a cheap triage that sizes up a whole cluster of a work's dead URLs at once.

Resolving a dead endpoint is a search-and-judge loop, not a lookup, so a **wayback specialist
sub-agent** drives these tools while the server stays dumb and factual. The analyst spawns it for a
dead endpoint, it picks the era- and request-matched capture and fetches the real archived bytes, and
the finding turns from "this URL is gone" into a concrete **revival contract**: the actual format a
revival must reproduce.

This is distinct from the guest-side **wayback-cache-proxy** that replays archived responses *into the
running VM* (see [Working in the VM](/guides/working-in-the-vm/#network-capture)). `wayback-mcp`
answers *what the dead server served*; the cache proxy *serves it back* to the artwork. rvmc points
the proxy at the same archive the analyst reasoned from.

## What's in a report

- **Verdict & work kind** — what the work is, in a sentence.
- **Entry point** — the file that starts it, with authority (deterministic beats AI-guess).
- **Layers** — host (machine/OS/display), guest (runtime, dependencies), network (endpoints, each
  with an origin: artwork / constructed / field-default).
- **Components** — the crucial parts, each with cited evidence.
- **Fidelity risks** — identity-defining properties at risk (timing, resolution, input…).
- **Suggested base VM + tools** — the era-correct machine and what to stock.
- **Revival runbook** — the ordered plan to reconstruct the environment.
- **Unknowns & unexplored** — what the analyst couldn't resolve or chose not to chase, stated openly.

From the same evidence the analysis composes three audience-specific views:

- **Dependency manifest** — for the conservator: what must be provisioned to run the work.
- **Asset catalogue** — for the researcher: what the work is actually made of.
- **The artist's hand** — for the art historian: the artist's own words harvested from the source and
  the decompiled code — comments, authorship and copyright lines, contact URLs, the voice inside the
  work. Deterministic and interpretive in equal measure: the pass *extracts* the words, the historian
  reads them.

## Special cases the analysis handles

- **Director / Flash / Lingo** — decompiles and harvests scripts, casts, and Xtras; carves the
  embedded movie out of a projector `.exe` so the analysis works on the artwork, not the runtime bloat.
- **Java / .NET / Unity** — decompiled to source-level evidence like the above.
- **Native binaries** — PE/ELF import parsing and, where available, deeper reverse-engineering.
- **Modern web art** — the same machinery reaches contemporary web-based pieces:
  - **Electron applications** — a Chromium + Node runtime; the analysis unpacks it and pins it to its
    bundled version, then reads the app the same way it reads any other bundle.
  - **Browser extensions** — read across their format eras.
  The preservation problem is identical: a runtime frozen at one moment, servers that may already be gone.
- **Installers** — detected and surfaced to preflight (see below), never silently treated as the art.

## Preflight (step 1.5)

Before the expensive analysis, preflight checks whether the *whole upload* bundles a runtime installer
or install tree alongside the art and, if so, **asks you** rather than analyzing the runtime by
mistake. It never rejects. See [Bring your artwork](/guides/bring-your-artwork/#step-15--preflight-the-checkpoint).

## The scoping specialist — artwork vs. runtime inside the graph

Preflight is a whole-bundle question asked once, up front. A distinct **scoping specialist** works
*inside the analysis graph*: a work often ships its whole runtime beside itself — a JRE/JDK tree, a
`node_modules`, a Python `site-packages`, a Processing or .NET runtime — and graphed member by member
that buries the artwork in thousands of nodes and mis-resolves the entry point into the runtime.

A deterministic detector recognises the unambiguous vendored runtimes from structure alone and
**collapses each to a single opaque node** — **in the analysis graph only**. Nothing is deleted; the
runtime still ships into the VM. A **scoping specialist sub-agent** judges the harder cases from the
evidence — which subtree is the work and which is dependency it merely carries — across ecosystems
(JVM / Processing, .NET, JS, Python). It **prefers to keep when unsure**: excluding the artwork is
worse than graphing a few extra dependency files. This is why the run-graph can show the work rather
than the library it came wrapped in.

## Reading it critically

The report states its own uncertainty — trust the cited components, read the *unknowns*, and treat
`observed-unjudged` endpoints as leads, not conclusions. The deterministic evidence stands on its
own even if the AI layer is degraded; the two are kept separable on purpose.

## You bring the AI

The analyst is an LLM you supply. See [Bring your own AI](/guides/bring-your-own-ai/).
