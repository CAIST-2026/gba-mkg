# Human review audit: exported 76-pair single-reviewer evidence

## Status

`SINGLE_REVIEWER_EVIDENCE_NOT_USED_FOR_PROJECT_LABELS`

## What was checked

The exported review answer file `human_review_answers_76_single_reviewer.csv` was checked against
`model_c_adjudication_76_v2.csv` and `final_pair_labels_240_round2.csv`. All three files contain the same 76 pair
identifiers. No row was rewritten and no project-selected label was changed.

## Provenance limits

The exported answer table contains only `pair_id` and `human_decision`. It does
not contain an annotator identifier, timestamp, reasoning text, adjudicator or
review round. Therefore these answers are treated as **single-reviewer
evidence**, not as independent dual-human annotation. No inter-annotator Kappa
can be computed from this file, and no human Gold Standard is claimed.

## Observed distributions

| Source | MATCH | NON_MATCH | RELATED | UNCERTAIN |
|---|---:|---:|---:|---:|
| Exported single-reviewer answers | 67 | 6 | 3 | 0 |
| Model C v2 | 0 | 0 | 3 | 73 |
| Project-selected label for these 76 pairs | 0 | 0 | 3 | 73 |

## Disagreement with released labels

- Exported answers equal Model C v2: `0/76`
- Exported answers equal project-selected labels: `0/76`
- Model C v2 equals project-selected labels: `76/76`

The released `project_selected_label` values for these 76 pairs remain copied
from Model C v2 (`MODEL_C_CURATION_LABEL`).
The disagreement is retained in `human_review_vs_project_selected_76.csv` as an audit artifact. It is
not resolved by silently replacing labels.

## Claim boundary

Allowed: single-reviewer human decisions were exported for 76 pairs; the exported answers are retained as an audit artifact; the exported answers disagree with Model C v2 on all 76 pairs.

Not allowed: independent dual-human annotation; inter-annotator Kappa between human reviewers; human Gold Standard for these 76 pairs; use of these answers as project-selected labels, because the released table keeps Model C v2 curation outputs.

## Input checksums

- `human_review_answers_76_single_reviewer.csv`: `db7e1cbfc9574b96610eb6b2e3c26851a960a9012e3f17fddaa1d23343ac49e6`
- `model_c_adjudication_76_v2.csv`: `ae627ce57ef66d2de71b3e95534776e1558fb15475e806c26d1a6686de050b8a`
- `final_pair_labels_240_round2.csv`: `a3c28c3f437fd1eb72a8ac511af1055786e7c5c8655f50ad8f0e14df0364b7b4`
