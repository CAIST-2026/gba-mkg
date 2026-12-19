# GBA-MKG — source-traceable multilingual knowledge graph of the Greater Bay Area

This repository contains the GBA-MKG data release: a source-traceable multilingual knowledge graph of the
Guangdong–Hong Kong–Macao Greater Bay Area (11 cities) for cross-lingual entity alignment and cross-lingual
knowledge retrieval, with four RDF language views, an alignment graph, entity-level PROV-O provenance,
source-level rights evidence, annotation artifacts and reproducibility scripts. It hosts the dataset only; the
manuscript describing the dataset is not included in this repository.

- Repository: `https://github.com/CAIST-2026/gba-mkg`
- Release: one data release containing the dataset, provenance, rights and validation files (the manuscript is not redistributed in this repository)
- DOI: **not yet assigned** — Zenodo deposition pending (see `docs/Zenodo_Deposition_Checklist.md`)
- Release date: 2026-12-19

## Contents

- 19 contributing sources: 5 DATA.GOV.HK, 5 CSDI, 7 Macao Open Data Platform, 1 Shenzhen Government Data Open
  Platform (深圳市公园名录 / Shenzhen Park Directory, `SZ_PARKS`) and 1 Wikidata; 3 archived sources contributed
  0 records (22 rows in `data/source_inventory.csv`).
- 29,382 source records / canonical entities, each with a canonical identifier and one source record.
- 58,699 language-view records: zh 28,015; en 26,866; pt 2,119; yue 1,699.
- 1,052,453 language-specific RDF triples: zh 497,587; en 481,280; pt 36,710; yue 36,876.
- 1,003,361 PROV-O triples, 19 provider agents, 7 processing activities, 29,382 source records.
- 30,985 `owl:sameAs` links (same source record, language views only), 207 live `skos:closeMatch` links,
  0 asserted `skos:exactMatch`, 207 reified original `exactMatch` audit records.
- 3,238 candidate pairs; 240-pair curation table; 76 recorded single-reviewer decisions; Model A/B exact
  agreement 173/240, Cohen's kappa = 0.6047 (95% bootstrap CI 0.5414–0.6709).
- Rights: 23,748 official records cleared with attribution conditions and 5,634 Wikidata records under
  CC0-1.0; no blanket licence is asserted.

## Shenzhen Park Directory

`SZ_PARKS` (resId `29200/00103028`, Shenzhen Government Data Open Platform, department 深圳市城市管理和综合执法局,
unconditional open data) is packaged as 1,260 distinct records keyed by the official park code. The delivered
CSV carries eight attributes (管理模式, 序号, 所属区划, 名称, 地址, 管理单位, 编号, 区县) and 1,264 data rows, of
which four (rows 369, 374, 687 and 1,211) are byte-identical repetitions of rows 4, 3, 2 and 5 →
**1,260 distinct records**. The dataset page declares 1,320 records and six fields; the mismatch is recorded
in `reports/round5_release_metrics.json` as a source-quality finding, not corrected.

The records are `gba:Park` entities with a **Chinese label only**, **no coordinates**, attributed to Shenzhen
by source jurisdiction and assigned to the author-defined category *Green & blue space*. The alignment pool
(3,238 pairs), the 240-pair curation table and the 76 recorded decisions do not cover these records. The
Shenzhen terms of service prohibit transfer of acquired data resources; the **raw CSV is therefore not
redistributed**, only derived records.

## Semantic boundaries

- `owl:sameAs` links connect language views of **one source record**; they never merge distinct canonical entities.
- `skos:closeMatch` links are **model-assisted cross-source candidates**; they are not human-confirmed identity
  statements and support no transitive identity propagation.
- PROV-O provenance is **entity-level / source-record-level**, not field-level lineage.
- The 76 recorded decisions are **single-reviewer evidence**, not a multi-annotator gold standard.
- The 240-pair table is a **silver-standard candidate set**, not an adjudicated benchmark.
- The `yue` slot is **source-assigned** and not linguistically validated; `pt` and `yue` coverage is low.
- Rights are **source-specific**; no blanket licence is asserted for the mixed-source dataset, and no code
  licence has been designated yet.

## Layout

- `data/`: source inventory, entity universe, candidate pairs, 240-pair table, 76 single-reviewer decisions,
  Model C v2 outputs and audit JSON.
- `rdf/`: four language graphs, two alignment graphs and the PROV-O graph.
- `provenance/`, `rights/`, `ontology/`, `queries/`, `validation/`, `environment/`: supporting evidence and
  rebuild inputs. `rights/rights_clearance_20261219.csv` is the current clearance table (19 rows);
  `rights_clearance_20261206.csv` is the earlier review retained for audit.
- `scripts/`: collection, rebuild, validation, audit and packaging scripts.
- `docs/`: data availability, reviewer access, data dictionary, licence notice, Zenodo checklist and release
  notes.
- `reports/`: metrics, audit and validation records.
- `CITATION.cff`, `README.md`, `Release_Manifest.csv`, `SHA256SUMS.txt`: citation metadata and integrity manifests.

## Integrity verification

```bash
git clone https://github.com/CAIST-2026/gba-mkg.git
cd gba-mkg
shasum -a 256 -c SHA256SUMS.txt
```

Expected: every entry in `SHA256SUMS.txt` reports `OK`; `Release_Manifest.csv` lists the same files with
matching sizes and SHA-256 digests. The two manifest files themselves are not checksummed.

## Licensing

Data are distributed under source-specific conditions (DATA.GOV.HK and CSDI attribution conditions, Macao
platform attribution with acquisition date, Shenzhen platform attribution with no transfer of acquired
resources, Wikidata structured data under CC0-1.0). No resale right is claimed. See `docs/LICENSE_NOTICE.md`,
`rights/rights_clearance_20261219.csv` and `rights/terms_evidence.json`.

**Code licence: not designated.** No root `LICENSE` file exists and no open-source licence is asserted for the
scripts. The authors must choose a code licence before publication; see `docs/LICENSE_NOTICE.md`.
