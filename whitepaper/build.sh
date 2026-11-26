#!/usr/bin/env bash
# Build the vmctl whitepaper: render the architecture figure, then the PDF.
#
#   ./build.sh          figure + PDF -> vmctl-docs/whitepaper/ and the vmctl-web site asset
#   ./build.sh --no-fig skip the figure render (PDF only)
#
# ONE source of truth: vmctl-docs/whitepaper/whitepaper.md lives here, at the superproject
# level, because the paper describes the whole vmctl system (autopsy + rvmc + evmctl +
# the shared core), not one submodule. This script writes whitepaper.pdf here and syncs
# the single build artifact into the sibling vmctl-web repo's docker build context
# (shared/whitepaper.pdf); vmctl-web's site-src/build.py copies that into the research
# docroot. Commit vmctl-web separately to publish.
#
# Pipeline (2026-07-22): pandoc → Typst → PDF. Typst gives true page-bottom footnotes
# and a managed bibliography (references.bib, note style → footnote citations + a
# References list). Renderer is the `typst` PyPI lib via `uv run --with typst` — no
# tarball, `uv`-cached + upgradeable (marc: no tarball installs).
#
# Requires: d2, pandoc (>=3.0, typst writer), uv  (all on marc's laptop).
# Citations: [@key] in the Markdown resolve against references.bib via house.typ's
# #bibliography() call; add/verify sources in references.bib (url + urldate = recorded date).
set -euo pipefail

cd "$(dirname "$0")"                 # vmctl-docs/whitepaper/
DIA=diagrams
VMCTL_WEB=../../vmctl-web            # sibling submodule — the live site's docker build context

FIG=1
for a in "$@"; do
  case "$a" in
    --no-fig) FIG=0 ;;
    *) echo "unknown flag: $a" >&2; exit 2 ;;
  esac
done

if [ "$FIG" = 1 ]; then
  echo "==> rendering Figure 1 (architecture.d2)"
  # Print conventions live in the .d2 header; keep this command in sync with it.
  d2 --layout elk --theme 1 --pad 40 --scale 3 "$DIA/architecture.d2" "$DIA/architecture-paper.png"
  d2 --layout elk --theme 1 --pad 40        "$DIA/architecture.d2" "$DIA/architecture.svg"
fi

echo "==> building PDF (pandoc -> Typst -> PDF)"
# 1) Markdown -> Typst markup, house template fills title/body + appends the bibliography.
#    NO --citeproc: [@key] stays a native Typst cite so Typst's note style makes it a
#    page-bottom footnote AND builds the reference list from one call.
pandoc whitepaper.md -t typst --template=house.typ -o whitepaper.typ
# 2) Compile Typst -> PDF (references.bib is resolved relative to this dir).
uv run --with typst python3 -c "import typst; typst.compile('whitepaper.typ', 'whitepaper.pdf')"
rm -f whitepaper.typ

PAGES=$(pdfinfo whitepaper.pdf 2>/dev/null | awk '/Pages/{print $2}')
echo "    whitepaper.pdf  (${PAGES:-?} pages)  ->  vmctl-docs/whitepaper/"

# Sync the one build artifact into the live site (sibling vmctl-web repo): shared/ is
# the docker build context; the site build (site-src/build.py) copies it to research/.
if [ -d "$VMCTL_WEB/shared" ]; then
  cp whitepaper.pdf "$VMCTL_WEB/shared/whitepaper.pdf"
  echo "    -> $VMCTL_WEB/shared/whitepaper.pdf"
else
  echo "    (vmctl-web sibling not present — skipped site sync)"
fi

echo "done. (commit vmctl-web separately to publish.)"
