# GBA-MKG — Final Scientific Data Release Candidate

This repository contains the final, reconciled GBA-MKG release candidate. It is a self-contained snapshot of the Round 4.4 final dataset, manuscript, figures, reports, provenance, rights evidence, annotation artifacts and reproducibility scripts.

Generated: 2026-12-07T20:15:00+08:00

## Key reconciled figures

- 28,122 canonical entities and 28,122 source records.
- 18 contributing sources: 5 DATA.GOV.HK (19,216 records), 5 CSDI (1,251), 7 Macao (2,021), 1 Wikidata (5,634).
- 57,439 language-view records and 1,031,033 language-specific RDF triples.
- 30,985 `owl:sameAs` links and 207 `skos:closeMatch` links.
- 966,813 PROV-O triples, 18 provider agents and 7 processing activities.
- 240 annotation pairs; 173/240 A/B agreement; 76 recorded human decisions; 73 Model C `UNCERTAIN` and 3 `RELATED`.

## Important status

This is a **release candidate for review**, not a claimed journal submission or public data deposit. Repository DOI, reviewer access link, author declarations, independent double human review of 76 pairs and raw-source end-to-end rebuild remain external blockers. No DOI, licence, repository URL or author statement has been fabricated. The exported 76 single-reviewer answers are retained as an audit artifact in `data/` and `reports/Human_Review_Single_Reviewer_Audit.md`; they disagree with the released project labels on all 76 pairs and are not treated as dual-human annotation or as Gold Standard labels.

## Layout

- `manuscript/`: final Round 4.4 TeX, PDF, DOCX, HTML and preview.
- `figures/`: final Figures 1--3 in SVG, PDF and PNG.
- `reports/`: Round 4.4 repository, release, integrity, revision and layout reports plus earlier reconciliation, annotation, rights and cross-consistency reports.
- `data/`: reconciled source, entity, annotation and audit tables.
- `rdf/`: four language graphs, alignment graphs and PROV-O graph.
- `provenance/`, `rights/`, `ontology/`, `queries/`, `validation/`, `environment/`: supporting evidence and rebuild inputs.
- `scripts/`: final and archived reproducibility scripts.
- `docs/`: data dictionary, availability, reviewer access, rights notice, annotation guidelines and project overview.
- `Release_Manifest.csv` and `SHA256SUMS.txt`: integrity manifests.

## Final internal status

READY FOR VERSIONED RELEASE. Version `v1.0.0` records the final audited snapshot. External blockers are documented in `reports/Round4_4_Release_and_Accessibility_Report.md` and `docs/DATA_AVAILABILITY.md`.
