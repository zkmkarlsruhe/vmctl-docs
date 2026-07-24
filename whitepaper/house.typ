$if(highlighting-macros)$
$highlighting-macros$
$endif$
$definitions.typst()$

// House Typst template for vmctl papers — clean SANS preprint look (no serifs).
// pandoc --template target: fills title/subtitle/author/date + body, appends the
// References bibliography. Fira Sans body (system font; vendor to fonts/ + --font-path
// for reproducible CI). Citations [@key] → Typst chicago-notes → page-bottom footnotes
// + a References list built from references.bib.
#let sansfont = ("Fira Sans", "Noto Sans", "DejaVu Sans")
#let monofont = ("Fira Mono", "DejaVu Sans Mono")
#let accent = rgb("#14506b")

#set document(title: "$title$"$if(author)$, author: ($for(author)$"$author$"$sep$, $endfor$)$endif$)
#set page(paper: "a4", margin: (top: 24mm, bottom: 22mm, x: 26mm), numbering: "1", number-align: center)
#set text(font: sansfont, size: 10pt, lang: "en", hyphenate: true)
#set par(justify: true, leading: 0.7em, spacing: 1.15em)

#set heading(numbering: none)
#show heading: set text(weight: 600)
#show heading.where(level: 1): set text(size: 1.18em)
#show heading.where(level: 2): set text(size: 1.02em)
#show heading.where(level: 1): it => it + v(-0.4em) + line(length: 100%, stroke: 0.5pt + luma(210))

#show link: set text(fill: accent)
#show raw: set text(font: monofont, size: 0.88em)
#show raw.where(block: true): block.with(fill: rgb("#f4f6f8"), inset: 8pt, radius: 4pt, width: 100%)
#show quote.where(block: true): it => block(
  fill: rgb("#f4f7f9"), inset: (x: 12pt, y: 9pt),
  stroke: (left: 2.5pt + rgb("#b9c7cf")), radius: (right: 3pt), width: 100%,
)[#it.body]
#set table(stroke: 0.5pt + rgb("#d0d5da"), inset: 6pt)
#show table.cell.where(y: 0): strong

#set footnote.entry(separator: line(length: 30%, stroke: 0.5pt + luma(160)))
#show footnote.entry: set text(size: 8pt)

// ---- title block (centred, rule-bracketed preprint style, all sans) ----
#{
  set align(center)
  set par(justify: false)
  line(length: 100%, stroke: 0.9pt + black)
  v(4pt)
  text(size: 1.75em, weight: 700)[$title$]
  $if(subtitle)$
  linebreak(); v(3pt)
  text(size: 0.95em, style: "italic", fill: rgb("#555"))[$subtitle$]
  $endif$
  v(5pt)
  line(length: 100%, stroke: 0.9pt + black)
  v(10pt)
  text(weight: 600)[$for(author)$$author$$sep$, $endfor$]
  linebreak()
  text(size: 0.9em)[ZKM | Center for Art and Media Karlsruhe]
  linebreak()
  text(size: 0.88em, fill: rgb("#555"))[$date$]
}
#v(16pt)

$body$

#pagebreak()
= References
All online sources below were recorded on 2026-07-22.
#v(0.4em)
#bibliography("references.bib", title: none, style: "chicago-notes")
