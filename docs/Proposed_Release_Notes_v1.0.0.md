# Proposed GitHub Release Notes — GBA-MKG v1.0.0

**Status: CREATED — v1.0.0**

This document records the versioned release for the single repository `CAIST-2026/gba-mkg`. The tag and GitHub Release have been created; DOI and public/reviewer access remain pending Zenodo deposition.

## Version

- Proposed tag: `v1.0.0`
- Proposed release name: `GBA-MKG v1.0.0 — source-traceable multilingual knowledge graph`
- Target commit: the final approved commit after the Round 4.4 manuscript and reports are pushed to `main`.
- Current audited commit: `d38e3055430b2482cfad87f91b161bfa6fd4e2ba`

## Contents

The release contains one repository with both data and code:

- `rdf/` — four language-specific Turtle graphs, baseline and audited alignment graphs, entity-level PROV-O graph.
- `data/` — entity universe, source inventories, collection manifests, candidate pairs, 240-pair annotation table, 76 recorded human decisions and Model C v2 outputs.
- `provenance/` — entity provenance index and summary.
- `rights/` — source-level clearance table and evidence files.
- `ontology/`, `queries/`, `validation/`, `environment/` — ontology, SPARQL examples, SHACL shapes and pinned dependencies.
- `scripts/` — collection, RDF construction, rights, provenance, figure, rebuild, validation and audit scripts.
- `reports/`, `docs/`, `figures/`, `manuscript/` — documentation, reports, figures and manuscript sources.

A proposed file-level manifest is provided as `proposed_release_manifest_v1.0.0.csv` (103 files: 101 checksum-controlled release files plus `Release_Manifest.csv` and `SHA256SUMS.txt`).

## Integrity verification

After the final commit is pushed:

```bash
git clone https://github.com/CAIST-2026/gba-mkg.git
cd gba-mkg
git checkout v1.0.0
shasum -a 256 -c SHA256SUMS.txt
```

Expected result: all checksums listed in `SHA256SUMS.txt` pass. The exact count must be recomputed if the release scope changes.

## Rights notice

Data are released under source-specific conditions, not a blanket dataset licence. Wikidata structured-data-derived records are CC0-1.0. Hong Kong DATA.GOV.HK and CSDI sources require source identification and attribution; the DATA.GOV.HK FAQ excludes resale. Macao sources require platform name and acquisition-date attribution. See `rights/rights_clearance_20261206.csv` and `docs/LICENSE_NOTICE.md`.

No code licence is asserted. The code licence must be chosen by the authors before publication.

## Known limitations

- The yue slot is source-assigned and not independently validated as Cantonese.
- The 76 human decisions are single-reviewer evidence, not a dual-human Gold Standard.
- `skos:closeMatch` links are model-assisted candidates, not human-confirmed identity statements.
- Reproducibility is demonstrated from processed snapshots; the raw-source-to-RDF pipeline was not re-executed end to end.
- Persistent DOI, anonymous reviewer access and final author declarations remain external blockers.

## Zenodo archival

After the GitHub Release is approved and created, archive the exact tag in Zenodo to obtain a DOI. The DOI must not be inserted into the manuscript until it resolves to the archived version.
