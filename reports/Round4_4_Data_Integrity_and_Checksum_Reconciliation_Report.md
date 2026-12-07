# Round 4.4 — Data Integrity and Checksum Reconciliation Report

**Status: PASS**

Audited commit: `d38e3055430b2482cfad87f91b161bfa6fd4e2ba`.

## Recomputed core statistics

| Metric | Expected | Observed | Status |
|---|---:|---:|---|
| contributing_sources | 18 | 18 | MATCH |
| official_open_data_datasets | 17 | 17 | MATCH |
| wikidata_sources | 1 | 1 | MATCH |
| source_records | 28122 | 28122 | MATCH |
| language_views | 57439 | 57439 | MATCH |
| language_rdf_triples | 1031033 | 1031033 | MATCH |
| prov_o_triples | 966813 | 966813 | MATCH |
| provider_agents | 18 | 18 | MATCH |
| processing_activities | 7 | 7 | MATCH |
| owl_sameAs | 30985 | 30985 | MATCH |
| skos_closeMatch | 207 | 207 | MATCH |
| skos_exactMatch_asserted | 0 | 0 | MATCH |
| original_exactMatch_audit_records | 207 | 207 | MATCH |
| candidate_pairs | 3238 | 3238 | MATCH |
| annotation_pairs | 240 | 240 | MATCH |
| recorded_human_decisions | 76 | 76 | MATCH |
| ab_exact_agreement | 173 | 173 | MATCH |

## Language-level statistics

| Language | Entities | Triples |
|---|---:|---:|
| zh | 26755 | 476167 |
| en | 26866 | 481280 |
| pt | 2119 | 36710 |
| yue | 1699 | 36876 |

## Arithmetic verification

- 26,755 + 26,866 + 2,119 + 1,699 = 57439 (expected 57,439)
- 476,167 + 481,280 + 36,710 + 36,876 = 1031033 (expected 1,031,033)
- attribution-conditioned records + Wikidata records = 22488 + 5634 = 28122 (expected 28,122)
- Model A/B exact agreement = 173/240; Cohen's kappa = 0.6047391967

## Inventory and checksum reconciliation

| Category | Count |
|---|---:|
| Manifest paths | 90 |
| Checksum paths | 90 |
| Physical files excluding manifests | 90 |
| Physical files including manifests | 92 |
| Both manifest and checksum | 90 |
| Manifest-only | 0 |
| Checksum-only | 0 |
| Manifest missing on disk | 0 |
| Physical-only not checksummed | 2 |
| Manifest/checksum hash failures | 0 |
| Proposed v1.0.0 release files | 92 at audit time; 103 in final v1.0.0 after Round 4.4 files were added |
| Manuscript-referenced files missing | 0 |

### Verification runs

- Current release: 90/90 OK, 0 failed, 0 missing.
- Historical 58-file package: 58/58 OK, 0 failed, 0 missing.
- Earlier 82-file submission package: 82/82 OK, 0 failed, 0 missing.

### Why 90 / 58 / 82 differ

90 is the current RELEASE_FINAL scope: 90 checksum-controlled files plus the two manifest/checksum files themselves (92 Git blobs). 58 is the older round-2 repository_release_package checksum scope preserved in the backup extract. 82 is the earlier submission_data_package_20261206 scope with a different directory layout (code/, history/, validation/reports/). These are three different package generations, not a single inventory with conflicting counts.

## Scope notes

- Counts were recomputed from actual CSV and RDF files; no value was copied from the manuscript.
- Language views count label_zh, label_en, label_pt and label_yue only; label_zh_hans is not a fifth released language view.
- Checksum success verifies file integrity only, not scientific correctness.
