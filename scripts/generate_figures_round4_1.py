#!/usr/bin/env python3
"""Generate Round 4.1 Figure 2 and Figure 3 SVG sources with explicit arrowheads."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"


def svg_wrap(title: str, body: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 900" width="1400" height="900">
  <style>
    .t{{font-family:Arial,Helvetica,sans-serif;fill:#111827}}
    .title{{font-size:34px;font-weight:700}}
    .h{{font-size:26px;font-weight:700}}
    .s{{font-size:21px}}
    .xs{{font-size:18px;fill:#374151}}
    .l{{font-size:19px;fill:#374151}}
    .box{{fill:#f8fafc;stroke:#334155;stroke-width:3;rx:16}}
    .blue{{fill:#dbeafe;stroke:#1d4ed8;stroke-width:3;rx:16}}
    .green{{fill:#dcfce7;stroke:#15803d;stroke-width:3;rx:16}}
    .orange{{fill:#ffedd5;stroke:#c2410c;stroke-width:3;rx:16}}
    .purple{{fill:#ede9fe;stroke:#6d28d9;stroke-width:3;rx:16}}
    .arrow{{fill:none;stroke:#475569;stroke-width:3;marker-end:url(#a)}}
  </style>
  <defs><marker id="a" markerWidth="10" markerHeight="10" refX="9" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="#475569"/></marker></defs>
  <text x="700" y="52" text-anchor="middle" class="t title">{title}</text>
{body}
</svg>
'''


def figure1() -> str:
    body = '''
  <rect x="60" y="100" width="560" height="190" class="blue"/>
  <text x="340" y="140" text-anchor="middle" class="t h">18 contributing sources</text>
  <text x="340" y="171" text-anchor="middle" class="t s">17 official open-data datasets + Wikidata</text>
  <rect x="90" y="200" width="120" height="65" rx="10" fill="#ffffff" stroke="#1d4ed8" stroke-width="2"/>
  <text x="150" y="225" text-anchor="middle" class="t xs">DATA.GOV.HK</text>
  <text x="150" y="252" text-anchor="middle" class="t xs">5 · 18,916</text>
  <rect x="220" y="200" width="120" height="65" rx="10" fill="#ffffff" stroke="#1d4ed8" stroke-width="2"/>
  <text x="280" y="225" text-anchor="middle" class="t xs">CSDI</text>
  <text x="280" y="252" text-anchor="middle" class="t xs">5 · 1,251</text>
  <rect x="350" y="200" width="120" height="65" rx="10" fill="#ffffff" stroke="#1d4ed8" stroke-width="2"/>
  <text x="410" y="225" text-anchor="middle" class="t xs">Macao</text>
  <text x="410" y="252" text-anchor="middle" class="t xs">7 · 2,021</text>
  <rect x="480" y="200" width="110" height="65" rx="10" fill="#ffffff" stroke="#1d4ed8" stroke-width="2"/>
  <text x="535" y="225" text-anchor="middle" class="t xs">Wikidata</text>
  <text x="535" y="252" text-anchor="middle" class="t xs">1 · 5,634</text>

  <rect x="650" y="100" width="300" height="190" class="box"/>
  <text x="800" y="150" text-anchor="middle" class="t h">Excluded from source count</text>
  <text x="800" y="190" text-anchor="middle" class="t xs">3 archived zero-record sources</text>
  <text x="800" y="222" text-anchor="middle" class="t xs">LSHK Jyutping auxiliary reference</text>
  <text x="800" y="254" text-anchor="middle" class="t xs">not contributing / no provider agent</text>

  <rect x="990" y="100" width="350" height="190" class="green"/>
  <text x="1165" y="160" text-anchor="middle" class="t h">28,122 source records</text>
  <text x="1165" y="205" text-anchor="middle" class="t s">retrieved 2026-12-04</text>
  <text x="1165" y="240" text-anchor="middle" class="t xs">source URLs · snapshots · SHA-256</text>

  <path d="M620,195 C645,195 645,195 650,195" class="arrow" marker-end="url(#a)"/>
  <path d="M950,195 C965,195 975,195 990,195" class="arrow" marker-end="url(#a)"/>

  <rect x="360" y="330" width="680" height="120" class="box"/>
  <text x="700" y="378" text-anchor="middle" class="t h">Entity integration and language evidence</text>
  <text x="700" y="416" text-anchor="middle" class="t s">28,122 canonical entities · 57,439 language views · no machine translation</text>
  <path d="M1165,290 C1165,320 900,320 860,330" class="arrow" marker-end="url(#a)"/>

  <rect x="90" y="500" width="530" height="110" class="purple"/>
  <text x="355" y="542" text-anchor="middle" class="t h">Candidate generation</text>
  <text x="355" y="580" text-anchor="middle" class="t s">3,238 deterministic candidate pairs</text>

  <rect x="780" y="500" width="530" height="110" class="orange"/>
  <text x="1045" y="538" text-anchor="middle" class="t h">Annotation</text>
  <text x="1045" y="572" text-anchor="middle" class="t s">240 pairs · 173/240 A/B agreement</text>
  <text x="1045" y="600" text-anchor="middle" class="t xs">76 recorded human decisions · Model C curation</text>

  <path d="M620,390 C500,430 420,465 355,500" class="arrow" marker-end="url(#a)"/>
  <path d="M780,390 C900,430 980,465 1045,500" class="arrow" marker-end="url(#a)"/>
  <path d="M620,555 C680,555 720,555 780,555" class="arrow" marker-end="url(#a)"/>

  <rect x="60" y="680" width="390" height="140" class="blue"/>
  <text x="255" y="725" text-anchor="middle" class="t h">Four language graphs</text>
  <text x="255" y="765" text-anchor="middle" class="t s">1,031,033 RDF triples</text>
  <text x="255" y="796" text-anchor="middle" class="t xs">zh · en · pt · yue slot</text>

  <rect x="505" y="680" width="390" height="140" class="orange"/>
  <text x="700" y="725" text-anchor="middle" class="t h">Alignment graph</text>
  <text x="700" y="765" text-anchor="middle" class="t s">30,985 same-source owl:sameAs</text>
  <text x="700" y="796" text-anchor="middle" class="t xs">207 model-assisted skos:closeMatch</text>

  <rect x="950" y="680" width="390" height="140" class="green"/>
  <text x="1145" y="725" text-anchor="middle" class="t h">PROV-O graph</text>
  <text x="1145" y="765" text-anchor="middle" class="t s">966,813 triples</text>
  <text x="1145" y="796" text-anchor="middle" class="t xs">18 agents · 7 activities</text>

  <path d="M300,610 C270,650 255,660 255,680" class="arrow" marker-end="url(#a)"/>
  <path d="M1045,610 C830,650 720,660 700,680" class="arrow" marker-end="url(#a)"/>
  <path d="M1165,610 C1170,650 1150,660 1145,680" class="arrow" marker-end="url(#a)"/>

  <text x="700" y="865" text-anchor="middle" class="t l">Counts recomputed from packaged CSV, RDF and provenance files; the yue slot is source-assigned and not linguistically validated.</text>
'''
    return svg_wrap("GBA-MKG dataset construction workflow", body)


def figure2() -> str:
    body = '''
  <rect x="70" y="190" width="330" height="180" class="blue"/>
  <text x="235" y="235" text-anchor="middle" class="t h">Source Record</text>
  <text x="235" y="275" text-anchor="middle" class="t xs">gba:sourceId</text>
  <text x="235" y="305" text-anchor="middle" class="t xs">dcterms:source · retrievedDate</text>
  <text x="235" y="335" text-anchor="middle" class="t xs">snapshot · license</text>

  <rect x="535" y="190" width="330" height="180" class="box"/>
  <text x="700" y="235" text-anchor="middle" class="t h">Canonical Entity</text>
  <text x="700" y="275" text-anchor="middle" class="t xs">urn:gba-mkg:entity:{id}</text>
  <text x="700" y="305" text-anchor="middle" class="t xs">gba:canonicalEntityId</text>
  <text x="700" y="335" text-anchor="middle" class="t xs">prov:Entity</text>

  <rect x="1000" y="190" width="330" height="180" class="green"/>
  <text x="1165" y="235" text-anchor="middle" class="t h">Language Views</text>
  <text x="1165" y="275" text-anchor="middle" class="t s">57,439 views</text>
  <text x="1165" y="305" text-anchor="middle" class="t xs">zh · en · pt · yue slot</text>
  <text x="1165" y="335" text-anchor="middle" class="t xs">same-source identity</text>

  <rect x="70" y="500" width="330" height="170" class="purple"/>
  <text x="235" y="545" text-anchor="middle" class="t h">Provider Agent</text>
  <text x="235" y="585" text-anchor="middle" class="t s">18 agents</text>
  <text x="235" y="620" text-anchor="middle" class="t xs">prov:Agent</text>

  <rect x="535" y="500" width="330" height="170" class="orange"/>
  <text x="700" y="545" text-anchor="middle" class="t h">Processing Activity</text>
  <text x="700" y="585" text-anchor="middle" class="t s">7 activities</text>
  <text x="700" y="620" text-anchor="middle" class="t xs">collection · integration · RDF · rights</text>

  <rect x="1000" y="500" width="330" height="170" class="box"/>
  <text x="1165" y="545" text-anchor="middle" class="t h">Rights and Reuse</text>
  <text x="1165" y="585" text-anchor="middle" class="t xs">source-specific conditions</text>
  <text x="1165" y="620" text-anchor="middle" class="t xs">no blanket dataset licence</text>

  <path d="M400,280 C455,280 480,280 535,280" class="arrow" marker-end="url(#a)"/>
  <text x="465" y="265" text-anchor="middle" class="t l">prov:wasDerivedFrom</text>

  <path d="M865,280 C920,280 945,280 1000,280" class="arrow" marker-end="url(#a)"/>
  <text x="930" y="265" text-anchor="middle" class="t l">language views</text>

  <path d="M235,500 C235,450 235,430 235,370" class="arrow" marker-end="url(#a)"/>
  <text x="250" y="435" class="t l">wasAttributedTo</text>

  <path d="M700,500 C700,450 700,430 700,370" class="arrow" marker-end="url(#a)"/>
  <text x="715" y="435" class="t l">wasGeneratedBy</text>

  <path d="M400,585 C455,585 480,585 535,585" class="arrow" marker-end="url(#a)"/>
  <text x="465" y="570" text-anchor="middle" class="t l">prov:used</text>

  <path d="M865,585 C920,585 945,585 1000,585" class="arrow" marker-end="url(#a)"/>
  <text x="930" y="570" text-anchor="middle" class="t l">rights status</text>

  <rect x="300" y="750" width="800" height="75" class="green"/>
  <text x="700" y="797" text-anchor="middle" class="t h">Field-level lineage is not claimed.</text>
  <text x="700" y="875" text-anchor="middle" class="t l">The graph records source-record granularity for 28,122 canonical entities and 966,813 PROV-O triples.</text>
'''
    return svg_wrap("GBA-MKG entity-level provenance structure", body)


def main() -> None:
    # Figure 1 is generated by generate_figure1_round4_1.py.
    (FIG / "Figure_2_Final.svg").write_text(figure2(), encoding="utf-8")
    fig3 = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 900" width="1400" height="900">'''
    src = Path(__file__).resolve().parents[2] / "round2_revision/figures/Figure_3_Final.svg"
    text = src.read_text(encoding="utf-8").replace("round 3", "v1.0.0").replace("round 4", "v1.0.0").replace('class="arrow"', 'class="arrow" marker-end="url(#a)"')
    (FIG / "Figure_3_Final.svg").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
