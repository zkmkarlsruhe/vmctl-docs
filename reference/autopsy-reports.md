---
title: "Autopsy reports & export — the record, PDF, re-render"
description: "What a finished artwork-autopsy job writes to its analysis record: the researcher report, the technical annex, their PDFs, the machine-readable files, and the report-pdf and rerender commands."
---

A finished job leaves one directory, the job's **analysis record** (`analysis/` on an artwork
drive). Everything the analysis concluded is in `manifest.json`; every other file is rendered from
it. Because the reports are renderings, they can be rebuilt from the record at any time without
running the analysis again.

## Two reports, two audiences

- **Researcher report** — `researcher-report.html` and `researcher-report.pdf`. The work explained to
  a person who has never seen the tool: an art historian, curator or archivist. About 10–20 pages,
  plain language, every technical term explained on first use, no internal vocabulary (node ids,
  record paths, tool or phase names). Sections: what the work is (title, maker, year, publisher, each
  with source and confidence); how it starts and runs; what is on the carrier (counts and durations,
  not file lists); what it needs to run (only what the evidence backs, otherwise "unknown"); what is
  at risk (observed risks, and inferred ones labelled as such); open questions, each with what would
  answer it; how the report was made. Page 1 answers "what is this work and how does it start".
- **Technical annex** — `report.html` and `report.pdf`. The full record for the people who rebuild
  the work: every finding, graph and table. The PDF expands every collapsible block, adds a table of
  contents with page numbers and running headers, gives each graph its own vector page (sized to the
  graph, capped at A2, labels selectable), folds repeated per-file lines into one line with a count,
  and attaches long tables as CSV and the Graphviz sources as embedded files instead of printing them.

Both are rendered deterministically from the same manifest; no model call is involved in rendering.

## Files in the record

| File | Content |
|---|---|
| `manifest.json` | The full analysis result, machine-readable; the source of everything below. |
| `behavior-map.json` | The behaviour map on its own (the viewer and rvmc read it standalone). |
| `understand.md` | The conservator narration over the map (when a model was configured). |
| `runbook.json` / `runbook.md` | The environment-construction steps and verify checks. |
| `suggestions.json` | The suggested base VM and tool set. |
| `network-config.json` | The network handoff rvmc consumes. |
| `kb/*.md` | The rendered KB documents (`00-overview.md` … `75-behavior-map.md`). |
| `researcher-report.html` / `.pdf` | The researcher report. |
| `report.html` / `report.pdf` | The technical annex. |

While a job is still running, the record is checkpointed under `*.checkpoint.json` names so a killed
run still leaves a readable partial; the final write removes the checkpoint files.

## PDF export

The PDFs are written at the end of the job by a separate child process under a time bound, so a
pathological graph can never hang or fail the job. The researcher report is written first, then the
annex; one failing does not cost the other.

- `AUTOPSY_REPORT_PDF_TIMEOUT` — the bound in seconds (default `900`; `0` disables the PDF export).
- A stale PDF is removed before each export, so a failed export never leaves an old PDF next to a new
  record.
- When the export fails or times out, the job still finishes; the manifest's phase trace records
  `report.pdf: not written — <reason> (re-export: autopsy report-pdf <analysis dir>)`.

## Re-exporting: `autopsy report-pdf`

```bash
autopsy report-pdf <analysis-dir | manifest.json> [-o <path/to/report.pdf>]
```

Re-renders both reports from a written record without re-running the analysis: the technical annex
(`report.pdf`) and the researcher report (`researcher-report.html` and `.pdf`, next to the annex).
`-o` sets the annex path; the default is next to the manifest. Use it after a failed or timed-out
export, or to pick up renderer fixes.

## Re-rendering the record: `autopsy rerender`

```bash
autopsy rerender <analysis-dir | manifest.json> [--workspace <unpacked tree>] [--no-pdf]
```

Rebuilds everything the code derives from the findings and the graph, with the **current** code and
**no model call**: the runtime-catalog steps, the scoping of the work's own installers and system
additions, the host projection (base, CPU, display, requirements), the verdict, the runbook, the
suggestions, the KB documents and the reports. Use it when a fix to the projection should reach an
existing record whose findings did not change.

- **Kept as written:** the model-written parts — `understand.md`, the synthesis, the analyst's
  findings, the artist-note translations.
- **Backup:** the record before the re-render is copied read-only to a sibling
  `<analysis>.pre-rerender-<YYYYMMDD>/` (`-HHMMSS` appended if that exists).
- **Provenance:** the manifest gains a `rerender` entry (time, code version, backup name), and the
  phase trace a `rerender:` line.
- `--workspace` points at the unpacked tree; the default is the `unpacked/` directory next to
  `analysis/` on an artwork drive. `--no-pdf` skips the PDF export.
- The command prints a JSON summary: the backup path, the host projection and verdict before and
  after, the base pick, and the files written.

## Job lifecycle over HTTP

The autopsy API (`src/autopsy/api/routes/`) takes a job from upload to report. Every job route
answers `404` for an unknown job ID.

| Route | Does |
|---|---|
| `POST /jobs` | Upload one `.zip` (multipart `file`) with optional intake fields; answers `202` with `job_id` and status `queued`. |
| `GET /jobs/{id}` | The live view: status and the phase log while the job runs. |
| `GET /jobs/{id}/events?after=N` | The events with an ID greater than `N` (default `0`): `id`, `ts`, `phase`, `message`, `done`, `total`. A UI polls with the last ID it saw and appends the result. |
| `GET /jobs/{id}/preflight` | The stored preflight report of a paused or finished job, with `awaiting_confirmation`. `404` if the job never reached the preflight. |
| `POST /jobs/{id}/confirm` | The researcher's yes at the preflight pause: the job is queued again and resumes on the already unpacked workspace. `409` if the job is not awaiting confirmation. |
| `POST /jobs/{id}/cancel` | A queued job that no runner has claimed ends at once (`failed`, `cancelled: true`). A job awaiting confirmation ends as a declined preflight. A running job gets `cancel_requested: true`; the analyst stops and writes a partial report. |
| `POST /enrich` | Run the enrichment over one known catalog binary and return an enrichment proposal. Form fields: `tool_id` (required), either `file` or `source_uri` (`422` without both), optional `context`, `host_os`, `runtime`, `year`. An upload over the size cap answers `413`. |
| `GET /health` | Liveness: `{"status": "ok"}`. |

Side-car URLs and loop limits are settings, not routes: see
[Configuration](/reference/configuration/#side-car-services-autopsy_sidecars__) for `AUTOPSY_SIDECARS__*` and
`AUTOPSY_BUDGETS__*`.

## Over HTTP

A finished job's record is readable through the API without container access:

| Route | Returns |
|---|---|
| `GET /jobs/{id}/researcher-report.html` / `.pdf` | The researcher report (the HTML opens inline, the PDF downloads). |
| `GET /jobs/{id}/report.html` / `.pdf` | The technical annex. |
| `GET /jobs/{id}/artifacts` | The deliverables as JSON: KB docs and manifest, runbook, suggestions. |
| `GET /jobs/{id}/files` | The names of every file in the record. |
| `GET /jobs/{id}/files/{path}` | One file (or a folder listing) of the record; `?download=true` forces a download. |
| `GET /jobs/{id}/results.zip` | The whole record as one zip. |

A job that is still running answers `409`. A report route answers `202` with `Retry-After: 30` while
the final record is still being written after the job's status was committed (the narration and
PDFs follow the deterministic record), and `404` when the file was never written. Record files are
served inert, and text is masked for personal contact details. Re-export and re-render are CLI
commands only; there is no HTTP route for them.

## See also

- [The autopsy](/guides/the-autopsy/) — what a report contains and how to read it critically.
- [Autopsy modules](/reference/autopsy-modules/) — the `report/` renderers.
