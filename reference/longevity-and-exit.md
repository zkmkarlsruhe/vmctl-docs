---
title: "Longevity & exit"
description: "Which parts of vmctl can be swapped, how a work leaves the tool, how emulator versions are pinned, and what is still open about running an emulator inside a VM."
---

Every preservation tool eventually changes, is replaced, or stops being maintained. This page states,
for vmctl as it is today, which parts can be swapped for others, what a work looks like when it leaves
vmctl, how emulator versions are held still, and which questions are open.

## What can be swapped

| Component | How it is swapped | State today |
|---|---|---|
| **The emulator / hypervisor** | The controller talks to every machine through one interface, `VMBackend` (`vmctl-core`, `vmctl_core/backends/base.py`): start, stop, snapshots, screen, keyboard, CD, guest agent, network. Which backend a golden needs is decided from its catalog entry (`hw.backend`, architecture, machine type) in `vmctl_core/backends/registry.py`. | `vmctl-core` ships five backends: **libvirt** (QEMU/KVM, and QEMU for PowerPC), **q800** (QEMU 68k Macintosh as a process), **process** (any emulator started from one command line, for example MAME), **SheepShaver** and **Basilisk II**. The research workbench (rvmc) wires libvirt, q800 and process. SheepShaver and Basilisk II exist in `vmctl-core` but are **not wired** into the rvmc controller. The exhibition controller imports libvirt and process bundles. |
| **The emulator version per golden** | Each golden names its own emulator: a binary path (`hw.emulator`) or a container image (`hw.emulator_image`). Old goldens keep their own emulator while new ones move on. | See [Emulator pinning](#emulator-pinning) below. |
| **The AI model** | The analysis talks to any OpenAI-compatible endpoint; the model is a setting, not part of the code. | See [Bring your own AI](/guides/bring-your-own-ai/) &mdash; hosted, self-hosted, or a fully local model. |
| **The archive behind dead servers** | Stand-in servers are plugins, routed ahead of the archive backends. | See [Network & egress](/guides/network-and-egress/). |

Prior art for the same idea: EaaS/EaaSI packages every emulator as its own container image &ldquo;to
allow for swapping in new emulators (or different versions of an emulator)&rdquo;, and an environment
records which emulator image it uses
([EAASI user handbook, emulators](https://github.com/eaasi/user-handbook/blob/HEAD/source/overview/emulators.rst);
[administration](https://gitlab.com/eaasi/eaasi_user_handbook/-/blob/main/source/guide/administration.rst)).

## Leaving the tool

What a work consists of when it leaves vmctl:

- **Disks in an open format.** Machines are stored as **qcow2** disk images. qcow2 is openly specified by
  the QEMU project ([qcow2 specification](https://qemu.readthedocs.io/en/master/interop/qcow2.html)).
  When a promoted libvirt work is downloaded for exhibition, it is baked into a single standalone qcow2
  with no backing chain, so it does not depend on vmctl's golden library. Neither the Library of Congress format descriptions nor PRONOM list qcow2,
  VMDK or VHD; for qcow2 the QEMU specification is the only reference. *Raw* disk images are not a
  container format and can be read without any specific tool.
- **Checksums.** Every promoted bundle carries `CHECKSUMS.sha256`, so a receiving archive can verify it
  without vmctl.
- **Plain-text documentation.** Report, runbook, dependency manifest and machine definition are text
  files on the artwork's drive and read without the tooling.

How the environment can be described for another system: **PREMIS 3.0** models the environment as an
entity of its own &mdash; &ldquo;Technology (software or hardware) supporting a Digital Object in some way
(e.g. rendering or execution). Environments can be described as Intellectual Entities and captured and
preserved in the preservation repository as Representations, Files and/or Bitstreams.&rdquo;
([PREMIS Data Dictionary 3.0](https://www.loc.gov/standards/premis/v3/premis-3-0-final.pdf), 2015.)
vmctl does not export PREMIS today.

**There is no exchange standard for emulation environments.** Rosenthal called for &ldquo;standardization
of the format of preserved system images, the way they are obtained by emulators, and the means by which
emulations of them are exposed to readers&rdquo;, so that images need not be repackaged for every emulator,
version or framework (David S. H. Rosenthal, *Emulation &amp; Virtualization as Preservation
Strategies*, Mellon Foundation / LOCKSS, 2015,
[digital.library.unt.edu](https://digital.library.unt.edu/ark:/67531/metadc799755/m2/1/high_res_d/rosenthal-emulation-2015.pdf)).
The research behind this page found no such standard. The EaaS environment description, the closest
existing format, states in its own documentation: &ldquo;This schema is not stable and may be updated.&rdquo;
([eaas-docs, environments](https://gitlab.com/emulation-as-a-service/eaas-docs/-/blob/master/source/reference/metadata/environments.rst).)
A move from vmctl to another emulation platform therefore means re-describing each environment by hand
from the runbook and the machine definition.

## Emulator pinning

Upstream QEMU changes. Rosenthal (2015, section 5.1): &ldquo;as QEMU evolves to meet current demands,
its ability to emulate older systems tends to degrade&rdquo;. QEMU's own deprecation policy removes
versioned machine types after six years
([QEMU deprecated features](https://www.qemu.org/docs/master/about/deprecated.html)). How vmctl holds
each emulator still:

| Emulator | How it is pinned |
|---|---|
| **QEMU for 68k Macs** (`qemu-system-m68k`, q800) | Built from source in a container image (`vmctl-core/emulators/qemu-m68k/`) with vmctl's patches. The Debian base image is pinned **by digest**, and its packages come from **snapshot.debian.org** at that image's build date, so a rebuild years later resolves the same dependencies. The QEMU source tarball is checked by SHA-256. A golden records the image it was built and verified on, so old goldens keep their own QEMU. |
| **QEMU for PowerPC Macs** (Mac OS 9) | A patched QEMU build (the &ldquo;screamer&rdquo; audio fork) installed on the host and named per golden by path. It is not packaged as a container image. |
| **QEMU for x86_64** (Windows guests) | Taken from the **host's operating-system package** (`/usr/bin/qemu-system-x86_64`). **It is not pinned**: it changes when the host is updated. |

For comparison: EaaS/EaaSI pins its emulator images by tag (for example `v3-1` or `git-<sha>`), not by
digest, and builds them on `ubuntu:20.04` without a dated package source. A digest fixes the result; a
dated package source makes the build repeatable. Neither makes the rebuild bit-identical by itself. (Tags
and Dockerfiles:
[qemu-eaas](https://gitlab.com/emulation-as-a-service/emulators/qemu-eaas/-/blob/master/Dockerfile);
digests: [Docker documentation](https://docs.docker.com/dhi/core-concepts/digests/);
[snapshot.debian.org](https://snapshot.debian.org/).)

## Open question: an emulator inside a VM

One proposal for keeping an emulator stable is to run it, with its whole frozen operating system, inside
another virtual machine (&ldquo;QEMU in QEMU&rdquo;). vmctl does not do this today. The literature is
divided:

- **In favour.** &ldquo;If there is no possibility to port the emulator on to a new host platform, the
  recently outdated host platform for which the emulator was created can be emulated. This is referred to
  as nested emulation. This is a considerable advantage to avoid the complexity of a migration
  approach.&rdquo; (von Suchodoletz, Rechert, Schr&ouml;der, van der Hoeven, &ldquo;Seven Steps for
  Reliable Emulation Strategies&rdquo;, iPRES 2010, [phaidra.univie.ac.at](https://phaidra.univie.ac.at/o:185512).)
- **Against, or with cost.** Chaining emulators introduces &ldquo;a new risk of degrading functionality
  and performance each time the emulation process has to adapt to new circumstances&rdquo; (van der
  Hoeven, Lohman, Verdegem, &ldquo;Emulation for Digital Preservation in Practice: The Results&rdquo;,
  *IJDC* 2(2), 2007, [ijdc.net](https://ijdc.net/index.php/ijdc/article/download/35/35)). Nesting
  &ldquo;leads to diminishing returns, as nesting emulations within each other incurs performance
  costs&rdquo; (Kaltman et al., *An Overview of Emulation as a Preservation Method*, CLIR pub194, 2025,
  [zenodo.org](https://zenodo.org/records/15978918)).
- **Considered and rejected for snapshots.** Gieschke, Rechert and Cochrane considered running emulators
  without snapshot support inside an &ldquo;outer&rdquo; emulator to take snapshots, and chose process
  snapshots instead, because &ldquo;the forward-compatibility of virtual machine snapshots to later
  versions of the same emulator/hypervisor will likely decrease over time&rdquo; (&ldquo;Long-Term
  Preservation of a Software Execution State&rdquo;, iPRES 2023,
  [ideals.illinois.edu](https://www.ideals.illinois.edu/items/128297)).
- **An alternative.** Rosenthal (2015) proposes instead &ldquo;maintaining a version of QEMU with
  consistent versioning&rdquo;.

What has been measured:

- **VM inside a VM, both hardware-virtualised (KVM in KVM).** The Turtles Project measured 14.5 %
  longer kernbench runtime and 7.8 % lower SPECjbb score for the nested guest compared with a
  single-level guest (Ben-Yehuda et al., &ldquo;The Turtles Project: Design and Implementation of
  Nested Virtualization&rdquo;, OSDI 2010, Table 2,
  [usenix.org](https://www.usenix.org/legacy/event/osdi10/tech/full_papers/Ben-Yehuda.pdf)).
- **Emulation on one level (QEMU's TCG).** About 4 times slower than native on integer code and 10 times
  on floating point (Bellard, &ldquo;QEMU, a Fast and Portable Dynamic Translator&rdquo;, USENIX ATC 2005,
  [usenix.org](https://www.usenix.org/legacy/event/usenix05/tech/freenix/full_papers/bellard/bellard.pdf)).
  Both figures are old.
- **An emulator inside a KVM virtual machine (TCG in KVM)** &mdash; the case that matters for classic Mac
  guests &mdash; **no published measurement was found**. Without one, any statement about its cost is an
  inference from architecture, not a result.

The KVM documentation adds one constraint: saving or migrating an outer VM while an inner VM is running
is supported on Intel but &ldquo;undefined behavior&rdquo; on AMD
([Running nested guests with KVM](https://www.kernel.org/doc/html/latest/virt/kvm/x86/running-nested-guests.html)).

## Related pages

- [Bring your own AI](/guides/bring-your-own-ai/) &mdash; choosing and swapping the model.
- [Goldens & guest agents](/reference/goldens-and-guest-agents/) &mdash; the base-image catalog.
- [Licensing & sharing](/reference/licensing/) &mdash; what may be shared when a work leaves the tool.
