# Round 4.1 Annotation Logic Audit

Generated: 2026-12-07T06:49:12.644350+00:00

## 1. Conclusion

The 76 project-selected labels are verbatim Model C v2 curation outputs. The coordinate-priority policy is a narrative decision principle recorded in `model_c_coordinate_priority_policy.md`; the released deterministic build script copies Model C v2 decisions and does **not** compute coordinate distance or apply a coordinate-priority rule. It must therefore not be described as a reproducible implementation of that policy, and the 76 labels must not be described as human adjudication.

## 2. Input evidence

| Input | Rows / lines | SHA-256 |
|---|---:|---|
| Model C v1 | 76 | `700aaebd75857914315dea1263bae5b75c7811c0fe97b64ed68a3be08005e39a` |
| Model C v2 | 76 | `ae627ce57ef66d2de71b3e95534776e1558fb15475e806c26d1a6686de050b8a` |
| Final 240-pair table | 240 | `a3c28c3f437fd1eb72a8ac511af1055786e7c5c8655f50ad8f0e14df0364b7b4` |
| Model A raw responses | 240 | `50da28f77a1c3bfaf0fb054750d725c8adfa3f8fab8a465b8d59f1f0c5953116` |
| Model B raw responses | 240 | `cba5828e9385fd0958488db298fc40693bebcf3d2b2786307f43e33ea1aedf65` |
| Coordinate-priority policy note | 13 lines | `3e4f7ebc724bd5d60396d65869b4013b8b862d61723e7f961e7cc6a75fd3f026` |
| Deterministic build script | - | `c00a0bf1f2354cae6fc41aab50a809565fa166c4f47562b69f21e2491d8471c6` |

Model C v1 contained 70 UNCERTAIN, 4 MATCH and 2 RELATED decisions. Model C v2, the input actually used by the release build script, contains 73 UNCERTAIN and 3 RELATED decisions and no MATCH or NON_MATCH.

## 3. Final-label generation logic

| Check | Result |
|---|---:|
| Final rows sourced from Model C v2 | 76 |
| Final rows exactly equal to Model C v2 decision | 76/76 |
| Model C v2 pair IDs equal final curation pair IDs | YES |
| Final rows sourced from agreed silver labels | 164 |
| Silver rows that are agreed non-UNCERTAIN | 164/164 |
| Silver rows exactly equal to proposed silver label | 164/164 |
| Separate recorded human decisions | 76 |

Human decision distribution: MATCH 67, NON_MATCH 6, RELATED 3. These decisions remain in a separate field and are not used as project-selected labels.

The source/status fields are `LLM_ASSISTED_SILVER` / `SILVER_NOT_HUMAN_VERIFIED` for 164 rows and `MODEL_C_CURATION_LABEL` / `MODEL_C_COORDINATE_PRIORITY_NOT_HUMAN_ADJUDICATION` for 76 rows. The latter status records a project policy label, not an independent human adjudication and not a deterministic coordinate calculation.

## 4. Is coordinate priority reproducible from released code?

Deterministic coordinate calculation found in `build_final_pair_labels.py`: **NO**.

The script verifies 240 base rows and 76 Model C rows, checks pair-ID uniqueness and subset relations, copies `model_c_decision` into the selected-label field for the 76 pairs, and uses `proposed_silver_label` only for the 164 agreed non-UNCERTAIN pairs. It does not read latitude, longitude, address or distance fields to make or alter a decision.

## 5. Connected components and partition artifacts

| Artifact | Count |
|---|---:|
| Connected components in revised 240-pair planning set | 212 |
| Largest component (pairs) | 6 |
| `train_pairs_v35.csv` | 145 |
| `validation_pairs_v35.csv` | 57 |
| `test_pairs_v35.csv` | 38 |
| Entity partition leakage | 0 |
| Gold labels filled | 0 |
| Kappa calculated in Stage 3.5 | NO |

The 240-pair release table itself has no `partition` column: {'': 240}. The train/validation/test files are component-level planning artifacts with zero entity leakage. No model was trained, tuned or evaluated on them, and no performance result is derived from them. The manuscript must not imply that a formal evaluation partition protocol was executed.

## 6. Required manuscript correction

Replace the claim that the 240-pair sample was split so records were not split across evaluation partitions with an explicit statement that an entity-level connected-component split was generated as a planning artifact (145/57/38 pairs, zero entity leakage), that the released 240-pair curation table carries no partition field, and that no train/validation/test model evaluation was performed. Retain 73 UNCERTAIN and 3 RELATED unchanged and continue to describe the 76 rows as Model C v2 curation outputs, not human adjudication.
