# Release notes — GBA-MKG data release

Date: 2026-12-19 · Checksum-controlled files: see `Release_Manifest.csv` and `SHA256SUMS.txt`

This is the single released snapshot of GBA-MKG. It contains 29,382 source records from 19 contributing
sources (plus three archived sources with zero records), four RDF language views, an alignment graph,
entity-level PROV-O provenance, rights evidence and annotation artifacts.

## Data sources

- 5 DATA.GOV.HK datasets (19,216 records), 5 CSDI datasets (1,251), 7 Macao Open Data Platform datasets
  (2,021), 1 Shenzhen Government Data Open Platform dataset (1,260) and Wikidata (5,634).
- `SZ_PARKS` — 深圳市公园名录 (Shenzhen Park Directory), resId `29200/00103028`, department
  深圳市城市管理和综合执法局, unconditional open data: 1,260 distinct records, each a `gba:Park` with one
  Chinese `skos:prefLabel`, a Chinese `gba:address`, an official park code and no coordinates.
- The delivered Shenzhen CSV has eight attributes and 1,264 data rows; four rows (369, 374, 687 and 1,211)
  are byte-identical repetitions of rows 4, 3, 2 and 5. Distinct records = 1,260, matching the 1,260 serial
  numbers 1–1,260 and 1,260 unique park codes. The dataset page states 1,320 records and six fields; the file
  is the object of record here and the discrepancy is treated as a source-quality finding.
- No coordinates: city attribution relies on the providing-jurisdiction rule; the district (`区县`,
  10 administrative districts plus 前海) is retained as an attribute.

## Metrics

| Metric | Value |
|---|---:|
| Source records / canonical entities | 29,382 |
| Language views | 58,699 (zh 28,015; en 26,866; pt 2,119; yue 1,699) |
| Language-graph triples | 1,052,453 (zh 497,587; en 481,280; pt 36,710; yue 36,876) |
| PROV-O triples | 1,003,361 |
| Provider agents / processing activities | 19 / 7 |
| `owl:sameAs` / live `skos:closeMatch` | 30,985 / 207 |
| Asserted `skos:exactMatch` / reified audit records | 0 / 207 |
| Rights | 23,748 cleared with conditions; 5,634 CC0-1.0 |
| Alignment artifacts | 3,238 candidate pairs; 240-pair table; 76 single-reviewer decisions |

## Provenance and alignment

- `owl:sameAs` connects language views of one source record; `skos:closeMatch` is a model-assisted
  cross-source candidate, not a confirmed identity; original `skos:exactMatch` assertions are retained only as
  reified audit records.
- PROV-O is recorded at source-record granularity, not field level.
- The alignment pool, 240-pair curation table and 76 recorded decisions do not include the 1,260 Shenzhen
  records.

## Rights

- 23,748 official records are cleared with attribution conditions; 5,634 Wikidata records are under CC0-1.0.
- Source-specific terms apply; no blanket licence is asserted. The Shenzhen terms prohibit transfer of
  acquired data resources, so the raw CSV is not redistributed; only derived records are released.
- No code licence has been designated yet.
