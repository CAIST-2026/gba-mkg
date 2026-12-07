# Round 4.4 — Repository Audit

## Execution methods

- `git -C <RELEASE_FINAL> rev-parse --show-toplevel / branch --show-current / rev-parse HEAD / status --porcelain=v1`
- `git credential fill (token used only in Authorization header; never written to disk or report)`
- `GET /repos/CAIST-2026/gba-mkg with and without authentication`
- `GET /repos/CAIST-2026/gba-mkg/commits/main`
- `GET /repos/CAIST-2026/gba-mkg/commits/d38e3055430b2482cfad87f91b161bfa6fd4e2ba`
- `GET /repos/CAIST-2026/gba-mkg/git/trees/main?recursive=1`
- `GET /repos/CAIST-2026/gba-mkg/tags`
- `GET /repos/CAIST-2026/gba-mkg/releases`

## Local Git state

- Root: `/Users/syx/Desktop/scientific data/GBA-MKG_submission_prep/round4_1_revision/RELEASE_FINAL`
- Branch: `main`
- HEAD: `d38e3055430b2482cfad87f91b161bfa6fd4e2ba`
- Remote: `https://github.com/CAIST-2026/gba-mkg.git`
- Meaningful working-tree changes (excluding .DS_Store): none

## GitHub repository state

- URL: https://github.com/CAIST-2026/gba-mkg
- Owner/repository: CAIST-2026/gba-mkg
- Visibility: **private**
- Unauthenticated repository probe: HTTP 404
- Default branch: `main`
- Current commit: `d38e3055430b2482cfad87f91b161bfa6fd4e2ba`
- Commit message: Add single-reviewer human review audit to final release
- Audited historical commit `d38e3055430b2482cfad87f91b161bfa6fd4e2ba`: accessible=True, API HTTP 200
- Tags: none
- Releases: none

## File classification

| Category | Files |
|---|---:|
| Data | 36 |
| Code | 23 |
| Documentation | 29 |
| Validation and Reproducibility Evidence | 4 |
| Other | 0 |

## Expected manuscript-referenced files

| Path | Present in repository |
|---|---|
| `CITATION.cff` | yes |
| `README.md` | yes |
| `Release_Manifest.csv` | yes |
| `SHA256SUMS.txt` | yes |
| `data/final_pair_labels_240_round2.csv` | yes |
| `data/human_review_answers_76_single_reviewer.csv` | yes |
| `data/model_c_adjudication_76_v2.csv` | yes |
| `docs/DATA_DICTIONARY.md` | yes |
| `docs/LICENSE_NOTICE.md` | yes |
| `environment/requirements.lock.txt` | yes |
| `rdf/gba_entity_provenance.ttl` | yes |
| `validation/gba_round2_shapes.ttl` | yes |

## Local release vs remote

- Local files including manifests: 92
- Remote blobs: 92
- Local-only: none
- Remote-only: none

## Licence evidence

- Root licence file: absent
- Source-specific rights notice: present
- Data licence model: source-specific; no blanket dataset licence

## Unresolved issues

- Repository visibility, DOI, Release/tag, anonymous reviewer access and code licence are reported as observed; no unapproved external action was taken.
- Credentials were read from the local Git credential helper and never written to reports.

## Complete remote tree

```text
CITATION.cff
README.md
Release_Manifest.csv
SHA256SUMS.txt
data/annotation_logic_audit.json
data/candidate_pool_v35.csv
data/collection_manifest_v25.csv
data/collection_manifest_v35.csv
data/entity_universe_v35.csv
data/final_consistency.json
data/final_pair_labels_240_original.csv
data/final_pair_labels_240_round2.csv
data/human_review_answers_76_single_reviewer.csv
data/human_review_vs_project_selected_76.csv
data/model_a_raw_responses.jsonl
data/model_b_raw_responses.jsonl
data/model_c_adjudication_76_v2.csv
data/revised_annotation_set_v35.csv
data/single_reviewer_human_review_audit.json
data/source_inventory.csv
data/source_record_reconciliation.json
data/test_pairs_v35.csv
data/train_pairs_v35.csv
data/validation_pairs_v35.csv
docs/DATA_AVAILABILITY.md
docs/DATA_DICTIONARY.md
docs/LICENSE_NOTICE.md
docs/PROJECT_OVERVIEW_FOR_CODEX.md
docs/REVIEWER_ACCESS.md
docs/annotation_guidelines_v2.md
docs/model_c_coordinate_priority_policy.md
environment/requirements.lock.txt
figures/Figure_1_Final.pdf
figures/Figure_1_Final.png
figures/Figure_1_Final.svg
figures/Figure_2_Final.pdf
figures/Figure_2_Final.png
figures/Figure_2_Final.svg
figures/Figure_3_Final.pdf
figures/Figure_3_Final.png
figures/Figure_3_Final.svg
manuscript/Scientific_Data_Round4_1_Final_Manuscript.docx
manuscript/Scientific_Data_Round4_1_Final_Manuscript.formatted.html
manuscript/Scientific_Data_Round4_1_Final_Manuscript.pdf
manuscript/Scientific_Data_Round4_1_Final_Manuscript.preview.html
manuscript/Scientific_Data_Round4_1_Final_Manuscript.tex
ontology/gba_ontology_round2.ttl
provenance/entity_provenance_index.csv
provenance/entity_provenance_summary.json
queries/q1_full_entity_provenance.rq
queries/q2_language_views_with_canonical_provenance.rq
queries/q3_rights_status_counts.rq
queries/q4_provenance_granularity.rq
rdf/gba_entity_alignments_round2.ttl
rdf/gba_entity_alignments_v5_baseline.ttl
rdf/gba_entity_provenance.ttl
rdf/gba_kg_en.ttl
rdf/gba_kg_pt.ttl
rdf/gba_kg_yue.ttl
rdf/gba_kg_zh.ttl
reports/Human_Review_Single_Reviewer_Audit.md
reports/Round4_1_Annotation_Logic_Audit.md
reports/Round4_1_Final_Cross_Consistency_Report.md
reports/Round4_1_Rights_Consistency_Report.md
reports/Round4_1_Source_Record_Reconciliation.md
rights/rights_clearance_20261206.csv
rights/terms_evidence.json
rights/terms_recheck_20261207.json
scripts/add_svg_arrowheads.py
scripts/audit_annotation_logic.py
scripts/audit_single_reviewer_human_review.py
scripts/build_final_github_package.py
scripts/final_consistency.py
scripts/generate_docx_html.py
scripts/generate_figure1_round4_1.py
scripts/generate_figures_round4_1.py
scripts/rebuild/build_entity_provenance.py
scripts/rebuild/generate_figure3_final.py
scripts/rebuild/rebuild_pair_labels_round2.py
scripts/rebuild/rebuild_v5_rdf_round2.py
scripts/rebuild/reproduce_kappa_ci.py
scripts/rebuild/validate_alignment_semantics.py
scripts/rebuild/validate_rdf_round2.py
scripts/rebuild/verify_alignment.py
scripts/rebuild/verify_rights.py
scripts/reconcile_source_records.py
scripts/rights_consistency.py
scripts/round4_audit/audit_core.py
scripts/round4_audit/audit_rdf.py
scripts/round4_audit/generate_docx_html.py
scripts/round4_audit/generate_figures_round4.py
validation/gba_round2_shapes.ttl
```
