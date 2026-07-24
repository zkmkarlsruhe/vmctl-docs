# Cartography of an unknown: prior art for the autopsy run-graph / page-graph cartographer

Working note (2026-07-23). Feeds whitepaper §11 (related work) and the cartographer design. The
run-graph cartographer — build a grounded, typed directed graph of an unknown artifact's components
and let an LLM overlay the runtime flow — is **not a new mechanism**. It sits at the join of three
mature lineages that have never been combined for born-digital art. Every citation below was
web-verified; a few (marked) need a confirm before print.

---

## Lineage A — software architecture recovery / program comprehension

The founding tradition. Core loop: **extract entities + relations → abstract/cluster into a model →
reconcile against a hypothesis**. Our "deterministic skeleton + LLM overlay" is a direct descendant.

- **Software Reflexion Model** — Murphy, Notkin, Sullivan. FSE 1995; TSE 2001. An engineer posits a
  high-level model + a mapping to source; the tool computes where the model *agrees / diverges / is
  absent* vs. the extracted source graph. → *This is exactly our pattern:* the LLM proposes the
  runtime flow (the high-level model), the deterministic extraction is the source model, and the
  value is the reconciliation. https://www.cs.ubc.ca/~murphy/papers/rm/fse95.html
- **Rigi** — Hausi Müller (UVic), 1988→; SCP 2010. Parsers → facts → scripted abstraction →
  interactive **typed, directed, hierarchical graph**. → The canonical "extract to a typed directed
  graph, then navigate/collapse it." Our component graph is the same object.
- **Bunch / software clustering** — Mancoridis & Mitchell (Drexel), IWPC 1998 / ICSM 1999. Treats the
  Module Dependency Graph as an optimisation: cluster into subsystems (high cohesion, low coupling).
  → The "cluster the graph into modules" step we do *not* yet do (we rank, don't cluster).
- **SEI Dali (Kazman & Carrière) / Symphony (van Deursen et al., 2004)** — crystallised the field's
  shared **extract → abstract → present** pipeline. → Names the three stages our pipeline implements;
  Symphony's "view-driven" framing maps onto our host / guest / network layered views.

## Lineage B — the web graph, crawling, and archive replay

The closest domain to the *page* graph: an entry page + a frontier of references, resolved and
scoped. Our HTML parser is a **scoped, offline Heritrix/Scrapy** run against local files.

- **Crawler traversal model** — Heritrix (Internet Archive, 2004: Scope + Frontier + Processing
  Chains) and Scrapy (`LinkExtractor` + `allowed_domains`). → seed → extract links → resolve relative
  refs → bounded frontier. Our intra-bundle edge set is this loop with a local-path allow-list.
- **The web as a graph** — Brin & Page 1998 (the hyperlink graph; importance from link structure);
  Broder et al. 2000 **"Graph Structure in the Web"** (the *bow-tie*: strongly-connected core, IN,
  OUT, tendrils, disconnected). → **The reachability characterisation we should add:**
  entry-reachable core vs. **orphans** (members nothing references) vs. **dangling-out** (refs that
  leave the bundle = the dead external deps). Boldi & Vigna WebGraph (2004): the locality assumption
  (most links stay within-host/dir) mirrors our intra-bundle edge concentration.
- **Archive replay = reference rewriting** — WARC (ISO 28500), Memento (RFC 7089, Van de Sompel),
  pywb / Browsertrix / WACZ (Kreymer), oldweb.today (Espenschied). → Replay *rewrites* every
  frame/include/embed reference from the (dead) origin host to the archive. That rewrite pass is
  structurally our path-resolution + missing-ref flag — but they **stop at rewriting**; they never
  reason about what the dead host *was*.
- **Static asset-graphing / dead-link checking (closest analog)** — webpack's **entry-point recursive
  dependency graph** (start at entry, follow every `<script>/<link>/import` into a directed asset
  graph) is the exact shape of the algorithm we want; the **W3C Link Checker** and **LinkChecker**
  (which emits a sitemap graph with broken edges) are the canonical "flag the missing referenced
  file" tools — validating the missing-local-ref flag we just shipped.

## Lineage C — binary structure recovery, behavioral graphs, and forensic triage

The deterministic-extraction stage, matured on native code and unknown media.

- **Static structure recovery** — angr / **Shoshitaishvili et al., "SoK: (State of) The Art of War,"
  IEEE S&P 2016** (recover CFG + call graph + resolve imports over a lifted IR); Ghidra (NSA, 2019);
  IDA Pro (FLIRT library-signature naming); BinDiff (call-graph isomorphism). → The mature template
  for "entry point → imports → call graph," built for ELF/PE — *not* for the interpreted/multi-runtime
  mix (Flash, Director, Java, browser bundles) an artwork is.
- **Behavioral graphs** — **Kolbitsch et al., "Effective and Efficient Malware Detection at the End
  Host," USENIX Security 2009** (nodes = syscalls, edges = data-flow dependencies — a program's
  behaviour as a dependency graph); CWSandbox (Willems/Holz/Freiling, 2007); Cuckoo Sandbox (2010). →
  The runtime file/network graph. Our rvmc golden-image VMs are, methodologically, a
  preservation-domain sandbox; this is the closest cousin for turning execution into a resource-access
  graph.
- **Digital-preservation characterisation — and the confirmed gap** — PRONOM/DROID, JHOVE, Siegfried
  (Lehane), FITS all answer *what a file IS*, **per file, in isolation** — never the inter-component
  reference graph or runtime behaviour. **OAIS Representation Information (ISO 14721)** names the
  missing concept (the structure + dependencies needed to render a bitstream); **W3C PROV-DM (2013)**
  gives a citable entity/relation vocabulary to serialise our graph. → The field has *named the slot*
  our component graph fills but ships no tool that produces it.
- **Forensic triage — the doctrine** — **bulk_extractor (Garfinkel, 2013)**: scan raw bulk data for
  salient "features" (URLs, emails, network artifacts) to hand an investigator a fast salience map of
  unknown media; **The Sleuth Kit + Autopsy (Brian Carrier)**: ingest modules surface an unknown
  disk's structure for a human. → The strongest *philosophy* match: extract salient structure
  deterministically, hand a human (or an LLM) a navigable map, not a verdict.

---

## Where autopsy is genuinely new (the joins nobody has made)

1. **The reasoner over the grounded graph.** Crawlers, link-checkers, and RE tools *stop at the
   graph*; replay tools *rewrite* references but don't reason. Feeding the resolved, path-jailed
   skeleton to an LLM that judges *what a dead host was, which runtime a work wants, what breaks its
   identity* is the step none of the prior art takes.
2. **Three lineages joined for one target.** Static structure recovery (A/C-static) + behavioral
   sandboxing (C-dynamic) as deterministic extractors, feeding an LLM, **inside the digital-
   preservation domain** (C-preservation) that named the gap but never filled it.
3. **Born-digital art, not source repos or ELF/PE.** The 2024–25 agentic code-graph line (RepoGraph,
   ICLR 2025, +32.8% on SWE-bench; CodexGraph, NAACL 2025; Microsoft GraphRAG, 2024) proves a grounded
   graph beats raw text for an agent — but on *source repos*. We retarget it to opaque, multi-runtime,
   undocumented artworks.

**One-line positioning:** reflexion-model architecture recovery (Murphy/Notkin/Sullivan) mechanised
with Aider-style personalised PageRank (Gauthier, on Brin–Page 1998) over a Rigi-style typed directed
graph, with the LLM as the human-supplied high-level model — in the 2024–25 agentic code-graph
lineage, retargeted from source repos to born-digital artworks, inside the preservation domain that
named the gap.

## What to borrow into the cartographer (actionable)

- **Reachability analysis from the entry (Broder bow-tie).** After building the page/run graph,
  classify: entry-reachable core / **orphans** (members nothing references — unused assets, dead code)
  / **dangling-out** (references leaving the bundle = dead external deps). Cheap, deterministic, high
  signal. *Best candidate for the next slice.*
- **Recursive entry-point traversal (webpack / Heritrix frontier)** rather than the current
  scan-all-members-and-link — gives reachability + orphan detection for free and a true "open the
  entry, follow it" model.
- **Personalised PageRank seeded at the entry** — already in `_pagerank` ("Aider-style"); the new page
  edges now feed it. Confirm the entry is the teleport seed.
- **Serialise as OAIS Representation Information / W3C PROV** — frames the run-graph in the
  preservation field's own vocabulary; strengthens the paper and interop.

## Naming caution — surface before the public GitHub mirror

**Brian Carrier's "Autopsy" (+ The Sleuth Kit) is a major, trademark-strength open-source digital-
forensics tool in an ADJACENT domain** — it literally builds artifact maps via ingest modules, the
same shape as our tool. Our `artwork-autopsy` / `autopsy` component collides with it directly. Given
the pending `github.com/zkmkarlsruhe` public mirror, this needs a deliberate call: disambiguate
(keep `artwork-autopsy`, never bare `autopsy`, in public copy), rename, or accept. Worth deciding
before Phase E publish. (See `[[no-real-artwork-names-public]]`, `[[vmctl-github-migration]]`.)

## Citations to add to references.bib (verified)

murphy1995reflexion · muller2010rigi · mancoridis1998clustering · vandeursen2004symphony ·
gauthier2023repomap (aider) · brinpage1998 · broder2000webgraph · boldivigna2004webgraph ·
vandesompel2013memento (RFC 7089) · kreymer/webrecorder · shoshitaishvili2016sok (angr) ·
kolbitsch2009behavior · willems2007cwsandbox · garfinkel2013bulkextractor · carrier_sleuthkit ·
iso14721_oais · w3c_prov_dm_2013 · ouyang2025repograph · liu2025codexgraph · edge2024graphrag

**Confirm before print:** Haveliwala "Topic-Sensitive PageRank" WWW 2002; exact arXiv ids for
GraphRAG (2404.16130) and CGM (2505.16901); "Websites as Graphs" (aharef.info 2006) authorship;
wget manual URL; Xenu's Link Sleuth.
