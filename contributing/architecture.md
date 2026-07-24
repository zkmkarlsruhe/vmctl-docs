---
title: "Architecture"
---

A map for contributors. Two services, each with a clean seam between deterministic machinery and
the LLM layer.

## artwork-autopsy

A pipeline that turns a bundle into a conservation report. Shape:

```
intake → static core (deterministic) → run-graph build + targeted deep-read
       → ANALYST SESSION LOOP (agentic) → synthesis
```

- **Static core** — `domain/` pure logic: unpack, format-ID, hash, entry-point resolution,
  binary/import parsing, and the network-indicator sweep. No framework, no LLM. This layer
  *extracts* and never *decides* (no validation, no set-fitting, no starvation).
- **Preflight (step 1.5)** — `domain/preflight.py`: detects a possible bundled runtime installer and
  asks the researcher (never rejects). On the async path this is a two-phase pause: the pipeline
  returns early at an `awaiting-confirmation` status, and a confirm resumes it over the already-
  unpacked workspace.
- **Run graph + deep-read** — builds a graph of the work (entry point, imports, references,
  containment) and deep-reads the important nodes.
- **Analyst session loop** — `reason/investigate.py`: a tool-using [pydantic-ai](https://ai.pydantic.dev)
  agent with navigation (list/grep/read-slice), graph, and extraction tools. It runs with **no caps**;
  the bound is agent-complete OR researcher cancel (a cooperative flag → graceful partial). Its
  findings merge into the KB, which rides into the next session so it extends rather than restarts.
- **Synthesis** — projects the accumulated KB into the layered manifest, behavior map, runbook, and
  suggestions.

**The seam rule:** pydantic-ai is import-banned outside `reason/` (enforced by a lint rule + a check
script). The LLM lives behind adapters; the deterministic evidence stands even if the AI layer is
degraded.

**Jobs.** Analysis runs as jobs on a **PostgreSQL** store (`SELECT … FOR UPDATE SKIP LOCKED` claim
loop). A dumb runner supervises one child process per job (`autopsy run-job`), heart-beats, enforces
a timeout, and reconciles the exit. Statuses: `queued → running → done | done-partial | failed`, plus
`awaiting-confirmation` (the preflight pause) and `staging` (drive-path bundle staging).

## rvmc (research-vm-controller)

The workbench: clone era-correct VMs, drive the guest, capture the network, save state.

- **Controller** — libvirt/KVM lifecycle: clone a golden into a project, boot/power, snapshot.
- **Golden catalog** — the era-correct base images; each ships a **guest agent**.
- **Guest agent** — a per-OS in-VM helper (Windows 2000 … 10 and Mac OS 9.2.2 today; 11, 98 SE and
  Mac OS X Tiger in progress) exposing run-command, file I/O, keys, screenshots, event log — the
  controller's hands inside the guest.
- **Drive lifecycle** — one project = one artwork; a durable drive carries the stage
  (analysis → workbench → …) and the deliverables, independent of the services.
- **Analysis bridge** — `rvmc/analysis.py`: dispatches autopsy on the project's drive, reads the
  report back, surfaces the preflight pause, and confirms/cancels it.
- **Agent surface (MCP)** — `rvmc/mcp_tools.py`: the workbench capabilities as tools for an LLM
  agent (see [MCP tools](/contributing/mcp-tools/)), exposed via Open WebUI, scoped per project.

## How they connect

rvmc dispatches an autopsy job for a project's artwork (`POST /jobs/drive`), polls status (including
the preflight pause), and reads the deliverables off the shared drive. The report's suggested base VM
pre-fills the golden picker. There is (today) no automatic hand-off onward to the exhibition
controller (evmctl) — that's the roadmap, not the code.

## Contributor entry points

- Teach autopsy a new file type → [Runtime modules](/contributing/runtime-modules/).
- Add or fix a guest agent for an OS → same doc, guest-agent section.
- Extend the agent's abilities → [MCP tools](/contributing/mcp-tools/).
- Config surface → [Configuration reference](/reference/configuration/).
