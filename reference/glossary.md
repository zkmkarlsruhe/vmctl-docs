---
title: "Glossary"
description: "The words these docs use, in plain language, with the established term from conservation and digital preservation where one exists."
---

These docs grew out of software work, so they sometimes use two or three words for the same thing.
This page fixes one meaning per term, says which other words in the docs mean the same, and names the
**established term** from conservation and digital-preservation practice where one exists. Where no
established term exists, the entry says so.

The established terms come from these vocabularies:

- **EaaSI** &mdash; the EaaSI User Handbook glossary
  ([eaasi-user-handbook.readthedocs-hosted.com](https://eaasi-user-handbook.readthedocs-hosted.com/en/latest/resources/glossary.html)).
- **PREMIS** &mdash; PREMIS Data Dictionary for Preservation Metadata, version 3.0, June 2015
  ([loc.gov/standards/premis](https://www.loc.gov/standards/premis/v3/premis-3-0-final.pdf)).
- **Tate 2016** &mdash; Rechert, Falc&atilde;o, Ensom, *Introduction to an emulation-based preservation
  strategy for software-based artworks*, Tate / PERICLES, 2016, section &ldquo;Terms and Definitions&rdquo;
  ([tate.org.uk](https://www.tate.org.uk/documents/1184/tate-report-sba-emulation.pdf)).
- **DPC** &mdash; Digital Preservation Coalition, *Digital Preservation Handbook*, glossary
  ([dpconline.org](https://www.dpconline.org/handbook/glossary)).
- **NDSA** &mdash; NDSA Levels of Digital Preservation v2.1, Working Definitions, March 2026
  ([osf.io/4ctsv](https://osf.io/4ctsv/)).
- **Museum documentation practice** &mdash; Matters in Media Art, FAQ
  ([mattersinmediaart.org](http://web.archive.org/web/20260116055912/http://mattersinmediaart.org/faq.html));
  The Met, Time-Based Media Working Group templates
  ([metmuseum.org](https://www.metmuseum.org/about-the-met/conservation-and-scientific-research/time-based-media-working-group/documentation));
  Smithsonian American Art Museum, *TBMA FormSet Workflow*, 2016
  ([si.edu](https://www.si.edu/content/tbma/documents/SAAM_TBMA_FormSet_Workflow.pdf)).

## Computing basics

Six words the rest of the glossary relies on.

**Operating system.** The base program a computer starts first &mdash; Windows 98, Mac OS 9 &mdash;
that every other program runs on top of. An artwork made for Windows 98 expects Windows 98 around it.

**Library.** A ready-made piece of program that many programs share instead of each bringing its own,
for example the part that plays a video or draws a window. If an artwork needs a library that is
missing, it does not start.

**Runtime.** Everything a work needs installed around it in order to run: the operating system plus
the libraries and players it relies on (a Director projector, a Flash player, a Java version). Tate
2016 calls this the *software runtime*: &ldquo;applications, libraries and operating system, installed
and configured&rdquo;. An everyday comparison: a film needs the right projector; the runtime is the
projector.

**Disk image.** A complete copy of a hard disk or CD stored as one single file, bit for bit (Tate Disk
Imaging Guide; DPC Handbook, *Digital forensics*). The workbench stores machines as disk images in the
open **qcow2** format.

**Virtual machine (VM).** A computer simulated as a program on a present-day computer. It has its own
virtual disk (a disk image), its own screen and its own network card, and the old operating system
inside it believes it is running on real hardware.

**Emulator.** The program that imitates old hardware in software, so that an operating system made
for a different processor &mdash; a PowerPC or 68k Mac on a modern PC &mdash; can run. Tate 2016:
&ldquo;Emulation imitates hardware and its functionality in software.&rdquo; **Virtualisation** is the
related case where the old system uses the same kind of processor as the host (a Windows guest on a PC),
so the host's processor runs it directly and only the rest of the machine is simulated. vmctl uses
QEMU for both: QEMU with KVM virtualisation for Windows guests, emulated PowerPC and 68k for classic Mac
OS. The docs use &ldquo;VM&rdquo; for both cases.

## Terms used in these docs

### The artwork and what comes in

| Term in these docs | Plain meaning | Also called in the docs | Established term |
|---|---|---|---|
| **Artwork / project** | One artwork and everything vmctl keeps about it. The work is more than its files: program, machine and installation instructions together. | project | &ldquo;the artwork&rdquo; (Tate 2016); *Intellectual Entity* (PREMIS) |
| **Bundle** (original bundle) | The files exactly as they arrived from the artist or collection. They are never changed; everything else is derived from them. | the original, the upload | *digital artefact* (Tate 2016); *Object* (EaaSI); *master* / *archival master* (Matters in Media Art); for software &ldquo;master copy of the executable file&rdquo; and &ldquo;master copy of the source code&rdquo; (Met, *Acquisition Procedures for Software-Based Artworks*, 2017) |
| **Preflight** | A short check at upload time: is this only the artwork, or did an installer or a whole runtime come along? It asks, it never rejects. | step 2.5 | *Testing and Acceptance* (SAAM FormSet Workflow, 2016) |

### Stage 1 &mdash; the autopsy

| Term in these docs | Plain meaning | Also called in the docs | Established term |
|---|---|---|---|
| **Autopsy** | The technical examination of a work without running it and without changing it: what it is made of, what it needs to run, what is at risk. | analysis | *condition checking* (Tate, *Guidance for Condition Checking Software-based Artworks*, Ensom, 2025) plus *reverse engineering* &mdash; source code analysis, decompilation and binary analysis (Ensom, &ldquo;Revealing Hidden Processes&rdquo;, *Electronic Media Review* 5, 2017&ndash;18) |
| **Deterministic tools** | The programs that measure and list without interpreting. The same input gives the same result. | deterministic layer | *static analysis*; forensic principle that analysis is &ldquo;accountable and repeatable&rdquo; (DPC Handbook, *Digital forensics*) |
| **AI analyst** | A language model that reads the measurements and writes a reasoned assessment, citing the file it relies on for each statement. | analyst, agentic analyst | No established term. Nearest precedent: a language model that plans and carries out steps in an emulated machine and checks each step (Rechert, Gieschke, &ldquo;Preserving Secondary Knowledge&rdquo;, *IJDC* 18(1), 2024, [ijdc.net](https://ijdc.net/index.php/ijdc/article/view/930)) |
| **Autopsy report** | The examination report on the work. | report, manifest, verdict | *Software-based Artwork Conservation Report* (Tate SBAPP template); *condition reports* (Getty AAT 300266009) |
| **Dependency manifest** | The list of what must be present for the work to start. | &mdash; | *software dependencies* (Ensom 2017&ndash;18); *Dependency Relationship* (PREMIS); *Dependencies*, *Content characteristics* (NDSA) |
| **Asset catalogue** | The inventory: which images, sounds and programs the work is made of. | &mdash; | component inventory (Tate Condition Checking Guidance); *Inventory* (NDSA); *List of Deliverables* (Met) |
| **Fidelity risks** | The properties without which it would no longer be the same work &mdash; speed, resolution, how it is operated. | identity-defining properties | *work-defining properties* (Laurenson, &ldquo;Authenticity, Change and Loss in the Conservation of Time-Based Media Installations&rdquo;, *Tate Papers* 6, 2006); *significant properties* |
| **Runbook / revival plan** | The step-by-step instructions to build the work's environment again. | runbook, revival plan | *Emulation Report* (Tate SBAPP template) |
| **The artist's hand** | What the artist left in the program text: comments, authorship and copyright lines, contact addresses. | &mdash; | artist documentation as a source (Falc&atilde;o, *Preserving Digital Art*, DPC Technology Watch Guidance Note, 2024, 4.3); compare the Met *Artist Questionnaire for Software-based Artworks* (2018) |

### Stage 2 &mdash; the workbench

| Term in these docs | Plain meaning | Also called in the docs | Established term |
|---|---|---|---|
| **Workbench** (rvmc) | The workplace where the work is started inside a simulated old computer and repaired. | research workbench, research VM controller | No established term. Functionally an emulation platform (compare EaaSI) plus a treatment workplace (Ensom, Falc&atilde;o, *Electronic Media Review* 7, 2021&ndash;22, &ldquo;Identifying Treatments&rdquo;) |
| **VM** | One running copy of an old computer, simulated on a present-day one. | machine, instance, guest | *Environment* (EaaSI; PREMIS); *(rendering) environment* (Tate 2016) |
| **Golden** | A clean, prepared template of an old operating system. It is never changed itself; every project gets a copy. | golden image, golden base image, base VM, base machine, base | *Base Environment* (EaaSI): an environment with the operating system only, no work-specific software. Its disk is an *Image* (EaaSI) |
| **Clone / overlay** | A project's working copy of a golden. Only the changes are stored, on top of the untouched golden. | &mdash; | *Derivative* (EaaSI), stored as a difference to its base |
| **In-guest agent** | A small helper program inside the old system that lets the workbench operate it remotely. | guest agent, agent | IT term; no conservation equivalent |
| **Data-link CD** | A virtual CD on which the work and its helpers are &ldquo;inserted&rdquo; into the old computer. | &mdash; | virtual media; Tate 2016 section &ldquo;Virtual Media Imaging&rdquo; |
| **Technique catalog** | A collection of tried repair steps for recurring problems. | revival techniques | *treatment* / *intervention* (Falc&atilde;o 2024, 4.2) |
| **Network capture** | A recording of which servers the running work talks to. | &mdash; | *process analysis* / *dynamic analysis* (Ensom 2017&ndash;18) |
| **Backend shim / archive proxy** | A stand-in for a server that is gone: it serves the old answers from an archive. | plugin, wayback-cache proxy, egress doors | handling of *external dependencies* (Tate 2016, &ldquo;Managing external Dependencies&rdquo;) |
| **Promote gate** | A checklist of measured signals that must be met before the result counts as running. | revival signals | *quality control* (Ensom, Falc&atilde;o 2021&ndash;22); *Testing and Acceptance* (SAAM) |
| **Save-point** | A saved state of the project's working files (plugin, notes, analysis) that you can return to. | &mdash; | version control as a preservation and documentation tool (AIC EMG TechFocus III, 2015) |
| **`ready` snapshot** | A frozen state of the running old computer, including its memory, that can be resumed without booting. | ready-snapshot | IT term (snapshot); not defined in the EaaSI glossary |
| **Plugin** | A small conservation unit that travels with one work: how to bring it up, and any stand-in servers it needs. | conservation plugin | No established term |

### Stage 3 &mdash; the exhibition

| Term in these docs | Plain meaning | Also called in the docs | Established term |
|---|---|---|---|
| **Promotion** | The formal release of a checked state of the work for exhibition. | promote | No fixed term. Museum practice: updating the *Identity Report* and writing an *Iteration Report* per presentation (Met; SAAM) |
| **Exhibition bundle** | The copy made for showing the work. It can be made again; it is not the archival object. | promotion bundle, done shelf (the catalog that lists them), baked image | *exhibition copy* &mdash; &ldquo;should be considered replaceable&rdquo; (Matters in Media Art, FAQ); &ldquo;derivatives of the artist-provided file(s) for use in exhibitions and loans&rdquo; (Met, 2017); *Dissemination Information Package* (DPC) |
| **Exhibition controller** (evmctl) | The player in the gallery that runs one work and heals it when it fails. | exhibition runner, exhibition-vm-controller | *equipment for playback and display* / *display equipment* (Falc&atilde;o 2024, 2.1.2; Laurenson 2006) |
| **evmctl** | The Exhibition VM Controller: the software that is the exhibition controller. Repository `exhibition-vm-controller`; commands `evmctl-import` and `evmctl-catalog`. | Exhibition VM Controller; unit and path names keep the short form `evmc` (`evmc-catalog.service`, `/var/lib/evmc`) | see *Exhibition controller* |
| **Stage / variant** | One concrete realisation of the work with specific hardware and software. | stage | *variants* (Ensom, Falc&atilde;o 2021&ndash;22); variant types including &ldquo;emulated instance&rdquo; (Rhizome ArtBase User Guide) |
| **Checksum-signed** | Every file carries a digital fingerprint; if a file changes, the fingerprint no longer matches. | re-hash, verified | *Fixity*, *Fixity Check* (PREMIS); *File fixity*, *Integrity information* (NDSA) |

## Terms with no established equivalent

The research behind this page found no established conservation term for: **in-guest agent**,
**promote gate**, **technique catalog**, **data-link CD** and **&ldquo;bring your own AI&rdquo;**. These
docs keep the project names for them and explain them where they are used.

## Related pages

- [Archive, workbench, exhibition](/getting-started/archive-workbench-exhibition/) &mdash; what is kept
  permanently and what is a replaceable exhibition copy.
- [How it fits together](/getting-started/how-it-fits-together/) &mdash; the three stages on one page.
- [Goldens & guest agents](/reference/goldens-and-guest-agents/) &mdash; the base images in detail.
