# Round 4.1 Final Cross-Consistency Report

Generated from the recomputed audit files in `round4_1_revision/data/`.

## 1. Reconciliation conclusion

**READY FOR NEXT REVIEW**

The 300-record discrepancy is fully explained and corrected. It was a transcription/arithmetic error in a derived report table: the authoritative CHSC count is 502, while the circulated DATA.GOV.HK family total was computed as if CHSC were 202. The resulting 300-record undercount propagated into the Round 4 Table 5, Table 8, Figure 1 and `LICENSE_NOTICE.md`. No source record, entity, URI, rights status or RDF triple was modified to force the totals to agree.

The corrected Hong Kong DATA.GOV.HK family total is **19,216**, and the four family totals sum to **28,122**.

## 2. Source-record reconciliation

| Check | Result |
|---|---:|
| Canonical entities | 28,122 |
| Source records in provenance index | 28,122 |
| Unique entity IDs | 28,122 |
| Unique source-record URIs | 28,122 |
| Unassigned source records | 0 |
| Multi-source entities | 0 |
| Duplicate entity IDs | 0 |
| Duplicate source-record URIs | 0 |
| Cross-file source-count mismatches | 0 |
| Contributing sources | 18 |
| Archived zero-record sources | 3 |
| Attribution-conditioned records | 22,488 |
| Wikidata CC0 records | 5,634 |

| Provider family | Sources | Records |
|---|---:|---:|
| Hong Kong DATA.GOV.HK | 5 | 19,216 |
| Hong Kong CSDI | 5 | 1,251 |
| Macao Open Data Platform | 7 | 2,021 |
| Wikidata | 1 | 5,634 |
| **Total** | **18** | **28,122** |

## 3. Annotation logic

- 164 project-selected labels are agreed non-`UNCERTAIN` silver labels; all 164 equal the proposed silver label.
- 76 project-selected labels are verbatim Model C v2 curation outputs; all 76 equal the Model C v2 decision.
- Model C v2 distribution remains 73 `UNCERTAIN` and 3 `RELATED`, unchanged.
- Recorded human decisions remain separate: 67 `MATCH`, 6 `NON_MATCH`, 3 `RELATED`; none was used as a project-selected label.
- A later audit of the exported answer file confirms 76/76 disagreement with Model C v2 and 76/76 disagreement with the released project-selected labels. The export contains only `pair_id` and `human_decision`, so it is documented as single-reviewer evidence in `reports/Human_Review_Single_Reviewer_Audit.md` and `data/single_reviewer_human_review_audit.json`; no dual-human Kappa or Gold Standard claim is made.
- The coordinate-priority policy is a narrative note. The deterministic build script copies Model C v2 decisions and contains no coordinate-distance calculation. The manuscript no longer presents the policy as executable or the 76 rows as human adjudication.
- Connected-component planning artifacts remain train 145 / validation 57 / test 38 with zero entity leakage. The released 240-pair curation table carries no partition field, and no model training, tuning or evaluation was performed on those planning files.

## 4. Rights consistency

- 18 rights rows cover all 18 contributing sources and 28,122 records.
- 22,488 records are `CLEARED_WITH_CONDITIONS`; 5,634 are `CLEARED` under Wikidata CC0.
- All five official terms pages re-fetched on 2026-12-07 returned HTTP 200 and matched the saved hashes.
- Macao API `openType=0` remains an openness classification, not a legal licence conclusion.
- No blanket dataset licence, unrestricted redistribution claim, DOI, repository URL or author declaration was added.

## 5. Revalidated technical statistics

| Statistic | Observed | Status |
|---|---:|---|
| Source records | 28,122 | MATCH |
| Language views | 57,439 | MATCH |
| Contributing sources | 18 | MATCH |
| Processing activities | 7 | MATCH |
| PROV-O triples | 966,813 | MATCH |
| Language-specific RDF triples | 1,031,033 | MATCH |
| `owl:sameAs` links | 30,985 | MATCH |
| `skos:closeMatch` links | 207 | MATCH |
| Annotation pairs | 240 | MATCH |
| A/B agreement | 173/240 | MATCH |
| Human decisions | 76 | MATCH |
| Model C `UNCERTAIN` | 73 | MATCH |
| Model C `RELATED` | 3 | MATCH |
| Round 2/3 package checksums | 58/58 | MATCH |
| Round 4 release checksums | 82/82 | MATCH |

All 14 numeric checks passed. The RDF graphs were reparsed for this report; the 58-file historical package and the 82-file Round 4 release package were both rechecked against their SHA-256 manifests.

## 6. Manuscript and figure consistency

- Table 4 now contains an explicit total of 28,122 records.
- Table 5 now reports DATA.GOV.HK 19,216 and a total of 28,122.
- Table 8 now reports DATA.GOV.HK 19,216 and a total of 28,122.
- Figure 1 was regenerated from the corrected Python source and shows `DATA.GOV.HK 5 · 19,216 records`.
- Figures 1--3 were re-rendered with geometry-based triangular arrowheads. The previous PDF/PNG conversion backend ignored SVG `marker-end`, so explicit polygons are now used; all three PNG/PDF outputs were visually checked.
- `18,916` appears 0 times in the Round 4.1 TeX, PDF, DOCX and HTML deliverables.
- `19,216` appears in the PDF/DOCX table text and in the regenerated Figure 1.
- PDF: 14 pages, 0 undefined references, 0 overfull hboxes, 13 underfull hbox warnings, no fatal errors.
- DOCX: preflight passed; 12 tables and all references present.

## 7. Scope of this decision

This is a **data-reconciliation readiness** decision. External blockers already recorded in Round 4 remain unchanged: repository name/URL/DOI, reviewer access, code repository/commit/licence, author declarations, independent double human review of the 76 pairs and raw-source end-to-end rebuild. They are not concealed or marked complete by this report.

## 8. Round 4.1 deliverable manifest

- `SHA256SUMS.txt` covers 32 Round 4.1 deliverable and reproducibility files.
- Verification: 32/32 OK, 0 FAILED.
- The manifest excludes itself to avoid self-reference.

**Final status: READY FOR NEXT REVIEW.**
