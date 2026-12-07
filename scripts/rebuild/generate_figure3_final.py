#!/usr/bin/env python3
"""Generate a high-resolution, data-labelled Figure 3 in SVG and TikZ."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
FIG.mkdir(parents=True, exist_ok=True)

svg = r'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 900" width="1400" height="900">
  <style>
    .t{font-family:Arial,Helvetica,sans-serif;fill:#111827}
    .h{font-size:30px;font-weight:700}
    .b{font-size:24px;font-weight:700}
    .s{font-size:20px}
    .l{font-size:18px;fill:#374151}
    .box{fill:#f8fafc;stroke:#334155;stroke-width:3;rx:18}
    .blue{fill:#dbeafe;stroke:#1d4ed8;stroke-width:3;rx:16}
    .green{fill:#dcfce7;stroke:#15803d;stroke-width:3;rx:16}
    .orange{fill:#ffedd5;stroke:#c2410c;stroke-width:3;rx:16}
    .arrow{fill:none;stroke:#475569;stroke-width:3;marker-end:url(#a)}
  </style>
  <defs><marker id="a" markerWidth="10" markerHeight="10" refX="9" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="#475569"/></marker></defs>
  <text x="700" y="50" text-anchor="middle" class="t h">GBA-MKG multilingual RDF architecture (round 3)</text>

  <rect x="470" y="100" width="460" height="110" class="box"/>
  <text x="700" y="145" text-anchor="middle" class="t b">Canonical Entity Universe</text>
  <text x="700" y="182" text-anchor="middle" class="t s">28,122 records · 57,439 language views</text>

  <rect x="80" y="380" width="500" height="360" class="blue"/>
  <text x="330" y="425" text-anchor="middle" class="t b">Language Views</text>
  <text x="330" y="455" text-anchor="middle" class="t s">4 language-specific Turtle graphs · 1,031,033 triples</text>
  <rect x="110" y="490" width="190" height="90" rx="10" fill="#ffffff" stroke="#1d4ed8" stroke-width="2"/>
  <text x="205" y="525" text-anchor="middle" class="t b">zh</text>
  <text x="205" y="555" text-anchor="middle" class="t s">26,755 · 476,167</text>
  <rect x="360" y="490" width="190" height="90" rx="10" fill="#ffffff" stroke="#1d4ed8" stroke-width="2"/>
  <text x="455" y="525" text-anchor="middle" class="t b">en</text>
  <text x="455" y="555" text-anchor="middle" class="t s">26,866 · 481,280</text>
  <rect x="110" y="610" width="190" height="90" rx="10" fill="#ffffff" stroke="#1d4ed8" stroke-width="2"/>
  <text x="205" y="645" text-anchor="middle" class="t b">pt</text>
  <text x="205" y="675" text-anchor="middle" class="t s">2,119 · 36,710</text>
  <rect x="360" y="610" width="190" height="90" rx="10" fill="#ffffff" stroke="#1d4ed8" stroke-width="2"/>
  <text x="455" y="645" text-anchor="middle" class="t b">yue slot</text>
  <text x="455" y="675" text-anchor="middle" class="t s">1,699 · 36,876</text>

  <rect x="820" y="380" width="500" height="150" class="orange"/>
  <text x="1070" y="425" text-anchor="middle" class="t b">Alignment Graph</text>
  <text x="1070" y="460" text-anchor="middle" class="t s">30,985 owl:sameAs · 207 skos:closeMatch</text>
  <text x="1070" y="495" text-anchor="middle" class="t s">207 reified original exactMatch audit records</text>

  <rect x="820" y="590" width="500" height="150" class="green"/>
  <text x="1070" y="635" text-anchor="middle" class="t b">PROV-O Graph</text>
  <text x="1070" y="670" text-anchor="middle" class="t s">28,122 source records · 966,813 triples</text>
  <text x="1070" y="705" text-anchor="middle" class="t s">Entity · Activity · Agent · wasDerivedFrom</text>

  <path d="M560,210 C430,250 330,300 330,380" class="arrow"/>
  <text x="385" y="300" class="t l">language views (57,439)</text>

  <path d="M700,210 C840,250 1010,300 1070,380" class="arrow"/>
  <text x="900" y="300" class="t l">same-source identity + model-assisted links</text>

  <path d="M930,210 C900,360 900,500 1070,590" class="arrow"/>
  <text x="920" y="400" class="t l">prov:wasDerivedFrom</text>

  <path d="M580,570 C700,570 760,560 820,455" class="arrow"/>
  <text x="615" y="615" class="t l">owl:sameAs / skos:closeMatch</text>

  <text x="700" y="815" text-anchor="middle" class="t l">Counts computed from the released RDF graphs; yue is a source-assigned slot and is not linguistically validated.</text>
</svg>
'''

(FIG / "Figure_3_Final.svg").write_text(svg, encoding="utf-8")

tikz = r'''\documentclass[tikz,border=10pt]{standalone}
\usepackage[T1]{fontenc}
\usepackage{tgheros}
\renewcommand{\familydefault}{\sfdefault}
\usepackage{tikz}
\usetikzlibrary{positioning,arrows.meta,calc}
\begin{document}
\tikzset{
  base/.style={draw,rounded corners,line width=1.2pt,align=center,font=\Large,minimum height=14mm},
  canon/.style={base,fill=gray!5,minimum width=95mm},
  lang/.style={base,fill=blue!12,minimum width=105mm,minimum height=75mm},
  align/.style={base,fill=orange!14,minimum width=105mm},
  prov/.style={base,fill=green!12,minimum width=105mm},
  mini/.style={draw=blue!70!black,rounded corners,fill=white,align=center,font=\large,minimum width=38mm,minimum height=17mm},
  arr/.style={-{Latex[length=3mm]},line width=1.2pt,gray!70},
  lab/.style={font=\large,align=center,text=gray!40}
}
\begin{tikzpicture}[node distance=12mm and 20mm]
\node[canon] (c) {Canonical Entity Universe\\28,122 records / 57,439 language views};
\node[lang,below left=25mm and 10mm of c] (l) {Language Views\\4 Turtle graphs / 1,031,033 triples};
\node[mini] (zh) at ($(l.center)+(-55mm,-18mm)$) {zh\\26,755 / 476,167};
\node[mini] (en) at ($(l.center)+(55mm,-18mm)$) {en\\26,866 / 481,280};
\node[mini] (pt) at ($(l.center)+(-55mm,-48mm)$) {pt\\2,119 / 36,710};
\node[mini] (yue) at ($(l.center)+(55mm,-48mm)$) {yue slot\\1,699 / 36,876};
\node[align,below right=25mm and 10mm of c] (a) {Alignment Graph\\30,985 owl:sameAs / 207 skos:closeMatch\\
207 reified exactMatch audit records};
\node[prov,below=42mm of a] (p) {PROV-O Graph\\28,122 source records / 966,813 triples\\
Entity / Activity / Agent / wasDerivedFrom};
\draw[arr] (c) -- node[left,lab] {language views (57,439)} (l);
\draw[arr] (c) -- node[right,lab] {same-source identity + model-assisted links} (a);
\draw[arr] (c) -- node[right,lab] {prov:wasDerivedFrom} (p);
\draw[arr] (l.east) -- node[below,lab] {owl:sameAs / skos:closeMatch} (a.west);
\node[lab,below=18mm of l] {Counts computed from released RDF graphs; yue is a source-assigned slot.};
\end{tikzpicture}
\end{document}
'''
(FIG / "Figure_3_Final.tex").write_text(tikz, encoding="utf-8")
print("wrote", FIG / "Figure_3_Final.svg", FIG / "Figure_3_Final.tex")
