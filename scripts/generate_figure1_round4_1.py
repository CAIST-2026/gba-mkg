#!/usr/bin/env python3
"""Round 4.1 Figure 1 with reconciled source-family counts."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures" / "Figure_1_Final.svg"

SVG = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1000" width="1600" height="1000">
  <style>
    .t{font-family:Arial,Helvetica,sans-serif;fill:#111827}
    .title{font-size:36px;font-weight:700}
    .h{font-size:27px;font-weight:700}
    .s{font-size:21px}
    .xs{font-size:18px;fill:#374151}
    .lbl{font-size:18px;fill:#374151}
    .blue{fill:#dbeafe;stroke:#1d4ed8;stroke-width:3;rx:18}
    .grey{fill:#f8fafc;stroke:#64748b;stroke-width:3;rx:18}
    .green{fill:#dcfce7;stroke:#15803d;stroke-width:3;rx:18}
    .purple{fill:#ede9fe;stroke:#6d28d9;stroke-width:3;rx:18}
    .orange{fill:#ffedd5;stroke:#c2410c;stroke-width:3;rx:18}
    .arrow{fill:none;stroke:#475569;stroke-width:3;marker-end:url(#a)}
  </style>
  <defs><marker id="a" markerWidth="10" markerHeight="10" refX="9" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="#475569"/></marker></defs>

  <text x="800" y="54" text-anchor="middle" class="t title">GBA-MKG dataset construction workflow</text>

  <!-- Source taxonomy -->
  <rect x="60" y="100" width="470" height="280" class="blue"/>
  <text x="295" y="145" text-anchor="middle" class="t h">18 contributing sources</text>
  <text x="295" y="178" text-anchor="middle" class="t s">17 official datasets + Wikidata</text>
  <rect x="90" y="210" width="410" height="46" rx="8" fill="#ffffff" stroke="#1d4ed8" stroke-width="2"/>
  <text x="295" y="240" text-anchor="middle" class="t xs">DATA.GOV.HK 5 · 19,216 records</text>
  <rect x="90" y="266" width="410" height="46" rx="8" fill="#ffffff" stroke="#1d4ed8" stroke-width="2"/>
  <text x="295" y="296" text-anchor="middle" class="t xs">CSDI 5 · 1,251 records</text>
  <rect x="90" y="322" width="410" height="46" rx="8" fill="#ffffff" stroke="#1d4ed8" stroke-width="2"/>
  <text x="295" y="352" text-anchor="middle" class="t xs">Macao 7 · 2,021 · Wikidata 1 · 5,634</text>

  <rect x="565" y="100" width="470" height="280" class="grey"/>
  <text x="800" y="150" text-anchor="middle" class="t h">Excluded from source count</text>
  <text x="800" y="200" text-anchor="middle" class="t xs">3 archived zero-record sources</text>
  <text x="800" y="240" text-anchor="middle" class="t xs">LSHK Jyutping auxiliary reference</text>
  <text x="800" y="280" text-anchor="middle" class="t xs">no entity rows · no provider agent</text>

  <rect x="1070" y="100" width="470" height="280" class="green"/>
  <text x="1305" y="160" text-anchor="middle" class="t h">28,122 source records</text>
  <text x="1305" y="205" text-anchor="middle" class="t s">retrieved 2026-12-04</text>
  <text x="1305" y="250" text-anchor="middle" class="t xs">source URLs · snapshots · SHA-256</text>
  <text x="1305" y="290" text-anchor="middle" class="t xs">18 provider agents · 7 activities</text>

  <!-- Integration -->
  <rect x="320" y="430" width="960" height="130" class="grey"/>
  <text x="800" y="480" text-anchor="middle" class="t h">Entity integration and language evidence</text>
  <text x="800" y="522" text-anchor="middle" class="t s">28,122 canonical entities · 57,439 language views · no machine translation</text>

  <!-- Flow into integration -->
  <path d="M295,380 C295,405 540,405 600,430" class="arrow" marker-end="url(#a)"/>
  <path d="M1305,380 C1305,405 1060,405 1000,430" class="arrow" marker-end="url(#a)"/>

  <!-- Candidate and annotation -->
  <rect x="60" y="650" width="470" height="150" class="purple"/>
  <text x="295" y="700" text-anchor="middle" class="t h">Candidate generation</text>
  <text x="295" y="745" text-anchor="middle" class="t s">3,238 deterministic pairs</text>

  <rect x="565" y="650" width="470" height="150" class="orange"/>
  <text x="800" y="695" text-anchor="middle" class="t h">Annotation</text>
  <text x="800" y="732" text-anchor="middle" class="t s">240 pairs · 173/240 A/B agreement</text>
  <text x="800" y="766" text-anchor="middle" class="t xs">76 recorded human decisions · Model C curation</text>

  <rect x="1070" y="650" width="470" height="150" class="grey"/>
  <text x="1305" y="698" text-anchor="middle" class="t h">Cross-language slots</text>
  <text x="1305" y="738" text-anchor="middle" class="t s">zh · en · pt · yue</text>
  <text x="1305" y="772" text-anchor="middle" class="t xs">yue is source-assigned and unverified</text>

  <path d="M560,560 C470,590 380,615 295,650" class="arrow" marker-end="url(#a)"/>
  <path d="M1040,560 C930,590 860,615 800,650" class="arrow" marker-end="url(#a)"/>
  <path d="M530,725 C545,725 550,725 565,725" class="arrow" marker-end="url(#a)"/>
  <path d="M1035,725 C1050,725 1055,725 1070,725" class="arrow" marker-end="url(#a)"/>

  <!-- Outputs -->
  <rect x="60" y="870" width="470" height="105" class="blue"/>
  <text x="295" y="912" text-anchor="middle" class="t h">Four language graphs</text>
  <text x="295" y="948" text-anchor="middle" class="t s">1,031,033 RDF triples</text>

  <rect x="565" y="870" width="470" height="105" class="orange"/>
  <text x="800" y="912" text-anchor="middle" class="t h">Alignment graph</text>
  <text x="800" y="948" text-anchor="middle" class="t s">30,985 sameAs · 207 closeMatch</text>

  <rect x="1070" y="870" width="470" height="105" class="green"/>
  <text x="1305" y="912" text-anchor="middle" class="t h">PROV-O graph</text>
  <text x="1305" y="948" text-anchor="middle" class="t s">966,813 provenance triples</text>

  <path d="M295,800 C295,830 295,845 295,870" class="arrow" marker-end="url(#a)"/>
  <path d="M800,800 C800,830 800,845 800,870" class="arrow" marker-end="url(#a)"/>
  <path d="M1305,800 C1305,830 1305,845 1305,870" class="arrow" marker-end="url(#a)"/>
</svg>
'''

OUT.write_text(SVG, encoding='utf-8')
print(OUT)
