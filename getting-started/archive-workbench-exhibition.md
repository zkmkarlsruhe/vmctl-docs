---
title: "Archive, workbench, exhibition"
description: "Three purposes, three kinds of holdings: what vmctl keeps permanently, what is a working copy, and what is a replaceable exhibition copy."
---

A born-digital work in vmctl exists in three forms at once, for three different purposes: to **keep**
it, to **understand and treat** it, and to **show** it. Each form has its own rules about who may
change it and how long it lives. Mixing them up is the most common source of confusion, so this page
sets them side by side.

The split follows established museum practice:

- **The work is more than its material.** Laurenson describes time-based media installations as
  &ldquo;created as a two-part process&rdquo;; conservation aims to make &ldquo;different possible
  authentic installations of the work&rdquo; possible in future, guided by its *work-defining
  properties*, and names what cannot be kept as loss. (Pip Laurenson, &ldquo;Authenticity, Change and
  Loss in the Conservation of Time-Based Media Installations&rdquo;, *Tate Papers* 6, 2006,
  [tate.org.uk](https://www.tate.org.uk/research/tate-papers/06/authenticity-change-and-loss-conservation-of-time-based-media-installations).)
- **A hierarchy of copies.** Museums keep the original; from it a *reference copy* of the best quality
  is held, and &ldquo;the museum may make one or more exhibition copies from the reference copy&rdquo;.
  (Canadian Heritage Information Network, *Media Art and Museums*, Module II, 2018,
  [canada.ca](https://www.canada.ca/en/heritage-information-network/services/collections-documentation-standards/media-art-museums/acquisition-management-media-art.html).)
  Matters in Media Art puts it plainly: &ldquo;The exhibition copy is the copy of the media used for
  display &hellip; and should be considered replaceable.&rdquo;
  ([FAQ](http://web.archive.org/web/20260116055912/http://mattersinmediaart.org/faq.html).)
- **A display specification.** Information about how a work is presented is gathered in a *display
  specification document* that guides future presentations; every presentation, loan and intervention
  is documented. (Patr&iacute;cia Falc&atilde;o, *Preserving Digital Art*, DPC Technology Watch Guidance
  Note, 2024, sections 2.1.4 and 4.3, DOI [10.7207/twgn24-02](https://doi.org/10.7207/twgn24-02).)

## The three side by side

| | Archive &mdash; keep | Workbench &mdash; understand and treat | Exhibition &mdash; show |
|---|---|---|---|
| **The question** | What is the work, unchanged? | What does it need, and how does it run again? | Does it run reliably in front of an audience today? |
| **What it holds** | The original bundle; the autopsy report and runbook; the golden it was revived on (by checksum); the promoted bundle with its plugin, overlay and provenance | Working copies (clones / overlays) of a golden, network captures, save-points, `ready` snapshots | One promoted, baked image of the work, installed on a gallery machine |
| **Can it change?** | No. It is only checked against its checksums. | Yes, freely. A clone can be thrown away and made again. | No. The machine reverts to its `ready` snapshot on every fault. |
| **Who changes it** | Nobody edits it. Promotion writes each bundle version into its own folder; promoting the same version again replaces that version. | The conservator or researcher, optionally helped by the AI agent | Nobody. The exhibition controller only plays and heals it. |
| **How long it lives** | Permanently | For the duration of the research | For the run of the exhibition |
| **Is AI involved?** | No | Optional. The deterministic autopsy report is complete without it; the AI analyst's interpretation of the findings needs a model | No &mdash; no analysis, no LLM, no rebuilding |
| **Established term** | master / archival master, *Archival Information Package* (OAIS), conservation report | treatment, variant, emulation report | exhibition copy, *Dissemination Information Package* (OAIS), display equipment, iteration report |

## Which vmctl tool does what

| Purpose | Tool | What it does with the work |
|---|---|---|
| Archive | [artwork-autopsy](/guides/the-autopsy/) | Stores the original bundle untouched and examines it without running it. Writes the report, the dependency manifest, the asset catalogue and the runbook to the artwork's drive. |
| Archive and workbench | [research-vm-controller](/guides/the-workbench/) (rvmc) | Clones a golden, boots the work, captures its network traffic, records save-points and `ready` snapshots. **Promotion** writes a sealed, checksum-signed exhibition bundle to the drive's `exhibition/` folder. |
| Exhibition | [exhibition-vm-controller](/guides/the-exhibition/) (evmctl) | Its catalog lists the promoted bundles and bakes one into a single self-contained zip on download; `evmctl-import` installs it on the gallery machine, which then runs it behind a heartbeat watchdog. |

## The exhibition copy is replaceable

The baked zip that goes to the gallery is an **exhibition copy**, not the archival object. It is made
from the promoted bundle on the drive each time it is downloaded: the catalog flattens the bundle's
overlay onto its golden into one standalone disk and re-signs it. If a gallery machine fails or its
copy is lost, a new copy is baked from the same bundle. Nothing is changed on the drive by doing so.

A promoted bundle on the drive is sealed: its files are made read-only once its checksums are written,
so a later edit fails at the moment it is attempted instead of showing up years later as a checksum
mismatch. (Source: exhibition-vm-controller, `docs/exhibition-handoff.md`.)

## What is not defined yet

- **Hand-over to a long-term repository.** vmctl keeps its permanent material on the artwork's drive.
  How that material is packaged and handed to an institution's long-term digital repository (for
  example as an OAIS Archival Information Package) is not defined by vmctl.
- **A report per exhibition.** Museum practice writes an *Iteration Report* for each presentation:
  which equipment, which decisions, what deviated (The Met, *Artwork Iteration Report*; SAAM, *TBMA
  Installation Iteration form*). vmctl has no such document. The promote gate's findings are its
  technical half.

## Related pages

- [Glossary](/reference/glossary/) &mdash; every term on this page in plain language.
- [How it fits together](/getting-started/how-it-fits-together/) &mdash; the three stages and their handoffs.
- [The exhibition](/guides/the-exhibition/) &mdash; how a baked image runs on the wall.
