---
title: "Licensing & sharing"
description: "What vmctl shares publicly and what it does not — code, emulators, firmware, operating-system media, goldens — and the German and EU copyright rules behind it."
---

:::caution[Not legal advice]
This page summarises research done for the vmctl project in November 2026 on German and EU copyright
law and on the licence texts involved. It is **not legal advice** and has not been reviewed by a lawyer.
Several questions below are explicitly unresolved. Before sharing anything beyond the first table,
an institution should have its own legal review.
:::

## In short

**Share recipes, not images.** Everything vmctl itself produces &mdash; code, build recipes,
checksums &mdash; can be shared freely. Anything that contains someone else's proprietary software
&mdash; operating-system media, firmware, preinstalled systems, product keys &mdash; cannot. Each
institution builds its own proprietary goldens from its own media and its own licence, using the shared
recipes.

## What is shared and what is not

| Artefact | Public | Why |
|---|---|---|
| vmctl code, plugins, guest agent, build recipes, unattended-install files **without keys** | **Yes** | MIT licence. Tools whose only purpose is to circumvent activation or copy protection are not included (&sect; 69f Abs. 2, &sect; 95a Abs. 3 UrhG). |
| Checksums and source information of installation media (edition, language, where to obtain it) | **Yes** | Contains no manufacturer code. |
| Emulator binaries and container images (QEMU and forks) | **Yes, with full sources** | QEMU is licensed under the GPL version 2. Whoever passes on a binary or image must include the complete corresponding source code, or a written offer valid for at least three years (GPLv2 section 3) &mdash; for every GPL component in every image layer. Using it inside the institution is not distribution; giving it to a partner institution is. |
| Free firmware (SeaBIOS, OVMF, OpenBIOS) | **Yes** | Under each project's own licence. |
| Goldens with a free operating system (Linux, BSD, FreeDOS, Haiku) | **Yes** | Under the licences of the system; source obligations as for emulators. EaaSI fills its public sandbox only with open-source systems. |
| ROM dumps (Apple ROM, manufacturer BIOS) | **No** | No legal basis for passing them on. The vmctl 68k emulator image ships no Apple ROM; the ROM stays on the host as a prerequisite, identified by checksum. |
| Operating-system installation media (Windows, Mac OS ISOs) | **No** | Making them available publicly infringes &sect; 69c Nr. 1, 3 and 4 UrhG and the licence terms. No copyright exception covers it. |
| Goldens with a proprietary operating system | **No** | A golden is a copy of the operating system plus configuration and possibly activation and a product key. |
| Product keys, activation workarounds | **No** | Licence terms; &sect; 69f, &sect; 95a UrhG. |
| Artist images (artwork plus third-party software) | **Only by contract** | Rights in the work come from the artist or estate. The artist cannot grant rights in the operating system or other third-party software inside the image. |

The licence texts are explicit. Windows 7 and Windows 11 OEM licences forbid publishing, renting,
leasing or lending the software and allow one backup copy. The Mac OS X 10.6 licence allows use only
&ldquo;on a single Apple-branded computer at a time&rdquo; and states that the &ldquo;Apple Boot ROM code
and firmware is provided only for use on Apple-branded hardware&rdquo;. The Mac OS 9 licence (Apple form
EA0094) counts the Boot ROM code as part of the licensed software, excludes it from the backup copy,
allows installation only on an Apple-labeled or Apple-licensed computer, and forbids transmitting the
software &ldquo;over a network or from one computer to another&rdquo;. Licence texts for System 7 to Mac
OS 8 were not found.

## The German and EU legal basis

### Preservation copies within the institution

**&sect; 60e Abs. 1 with &sect; 60f Abs. 1 UrhG** allow libraries, archives and publicly accessible
museums to copy a work &ldquo;aus ihrem Bestand oder ihrer Ausstellung&rdquo; for preservation, also
several times and with technically required changes. They implement **Article 6 of the DSM Directive**
(Directive (EU) 2019/790), which requires member states to allow cultural heritage institutions to
copy works &ldquo;that are permanently in their collections, in any format or medium, for purposes of
preservation&rdquo; &mdash; expressly also for computer programs.

**For computer programs, &sect; 69d Abs. 2 Satz 2 UrhG** applies: &ldquo;Für
Vervielfältigungen zum Zweck der Erhaltung sind &sect; 60e Absatz 1 und 6 sowie &sect; 60f Absatz 1 und
3 anzuwenden.&rdquo; Contract clauses that forbid such preservation copies of programs cannot be enforced
(&sect; 69g Abs. 2 UrhG).

The exception covers **copying**, not passing copies on. It does not allow giving a preservation copy to
another institution for that institution's own use, and it does not allow making it publicly available.
It does allow having the copies made by a third party, including another cultural heritage institution,
acting on the institution's behalf and under its responsibility (DSM Directive recital 28;
Gesetzesbegründung BT-Drs. 19/27426, p. 99).

### How &sect; 69a Abs. 4 and &sect; 69d relate

&sect; 69a Abs. 4 UrhG applies the general rules for literary works to programs &ldquo;soweit in diesem
Abschnitt nichts anderes bestimmt ist&rdquo;. The legislator's explanatory memorandum to the 2021 reform
(BT-Drs. 19/27426) reads it that way: the general exceptions apply to programs through &sect; 69a Abs. 4,
and &sect; 69d adds to, modifies or excludes them. It does not describe &sect; 69d as an exhaustive list.

Whether the further parts of &sect; 60e &mdash; Abs. 2 (distribution to other institutions for
restoration), Abs. 3 (exhibition context) and Abs. 4 (terminals on the premises) &mdash; also apply to
programs, the memorandum does not say. EU law speaks against it: the Software Directive is the special
law, and it has no library, terminal or restoration exception (CJEU C-128/11 *UsedSoft*, paras. 51 and
56). No court decision on this was found; commentary literature was not consulted.

### Making software publicly available: out-of-commerce works

The only statutory way to make software available to the public without a licence is the rule for
**out-of-commerce works**: &sect; 61d UrhG together with &sect; 69d Abs. 7 UrhG (Article 8 DSM
Directive). It allows non-commercial publication by a cultural heritage institution after registration in
the EUIPO portal and a six-month wait, and &sect; 69d Abs. 7 additionally allows adapting the program, for
example to run in a browser. The rights holder can object at any time; after an objection the use is no
longer permitted. Works from outside the EU are excluded only for *Werkreihen* &mdash; related series of
works; whether a single operating system is one is unresolved.

## Open questions

These were not resolved by the research and need a legal review:

1. Do &sect; 60e Abs. 2 to 4 apply to programs at all?
2. May institution A make a golden for institution B, which holds its own licence of the same edition,
   under &ldquo;vervielfältigen lassen&rdquo; and recital 28 of the DSM Directive?
3. Is Apple's tie to Apple hardware an effective restriction under German law, also for preservation and
   exhibition?
4. Can &sect; 61d with &sect; 69d Abs. 7 be applied to an individual US operating system?
5. Is visitor interaction with, or streaming of, a running environment a communication to the public of
   the operating system?

## Sources

- UrhG, &sect;&sect; 60e, 60f, 61d, 69a, 69c, 69d, 69f, 69g, 95a
  ([gesetze-im-internet.de](https://www.gesetze-im-internet.de/urhg/)).
- Directive (EU) 2019/790 (DSM Directive), Articles 6, 7, 8; recitals 26 to 29 ([legislation.gov.uk](https://www.legislation.gov.uk/eudr/2019/790)).
- Bundesregierung, Gesetzentwurf zur Anpassung des Urheberrechts an die Erfordernisse des digitalen
  Binnenmarktes, BT-Drs. 19/27426, 2021-03-09
  ([bundestag.de](https://dserver.bundestag.de/btd/19/274/1927426.pdf)).
- CJEU, judgment of 2012-07-03, C-128/11, *UsedSoft*; judgment of 2016-10-12, C-166/15, *Ranks and
  Vasiļevičs* ([publications.europa.eu](http://publications.europa.eu/resource/celex/62011CJ0128)).
- QEMU licence ([qemu.org](https://www.qemu.org/docs/master/about/license.html)); GNU General Public
  License, version 2, sections 2 and 3 ([gnu.org](https://www.gnu.org/licenses/old-licenses/gpl-2.0.html)).
- Microsoft Software License Terms, Windows 7 Professional (OEM)
  ([microsoft.com](https://www.microsoft.com/content/dam/microsoft/usetm/documents/windows/7-professional/oem-pre-installed/Windows_7%20Professional_English.pdf));
  Windows 11 (OEM), April 2024
  ([microsoft.com](https://www.microsoft.com/content/dam/microsoft/usetm/documents/windows/11/oem-%28pre-installed%29/UseTerms_OEM_Windows_11_English.pdf)).
- Apple, Software License Agreement for Mac OS X 10.6
  ([apple.com](https://www.apple.com/legal/sla/docs/macosx106.pdf)); Apple Computer, Inc., Software
  License Agreement (Mac OS 9), form EA0094
  ([apple.com](https://www.apple.com/shop/Catalog/US/Images/MacOS9.htm)).
- EaaSI Program Docs, &ldquo;Introduction to Emulation Workshop, Lesson 6&rdquo;
  ([eaasi.gitlab.io](https://eaasi.gitlab.io/program_docs/intro-emulation-workshop/06-eaasi/index.html)).

## Related pages

- [Longevity & exit](/reference/longevity-and-exit/) &mdash; what a work consists of when it leaves vmctl.
- [Goldens & guest agents](/reference/goldens-and-guest-agents/) &mdash; how goldens are built.
