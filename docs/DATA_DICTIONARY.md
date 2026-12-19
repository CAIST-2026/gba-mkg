# Data Dictionary — GBA-MKG data release

This dictionary describes the files and fields in the release.

## RDF language graphs

Files: `rdf/gba_kg_zh.ttl`, `gba_kg_en.ttl`, `gba_kg_pt.ttl`, `gba_kg_yue.ttl`.

| Predicate | Type | Meaning |
|---|---|---|
| `rdf:type` | IRI | `gba:Entity` plus standardized or Wikidata type where available |
| `gba:canonicalEntityId` | string | Stable GBA-MKG entity identifier |
| `gba:languageCode` | string | Language slot: `zh`, `en`, `pt`, `yue` |
| `skos:prefLabel` | language-tagged literal | Source-preserved preferred label; never machine-translated |
| `skos:altLabel` | language-tagged literal | Source-preserved alternative labels |
| `gba:entityTypeLiteral` | string | Original entity-type string from processed data |
| `wgs:lat`, `wgs:long` | decimal | WGS84 coordinates where available |
| `dcterms:description` | language-tagged literal | Source-preserved description |
| `gba:address` | language-tagged literal | Source-preserved address |
| `dcterms:source` | IRI or string | Original source URL |
| `dcterms:license` | IRI or string | Per-source license or terms text |
| `gba:sourceId` | string | Contributing source ID |
| `gba:officialId` | string | Source-specific official identifier |
| `gba:retrievedDate` | string | Source retrieval date |
| `gba:snapshot` | string | Source snapshot/version |
| `gba:languageEvidence`, `gba:languageOrigin`, `gba:script` | string | Label provenance and script fields |
| `gba:cantoneseVerificationStatus` | string | Present on yue-slot entities; `unverified` |
| `gba:jyutping` | string | Pronunciation transcription, not a Cantonese translation |

## Alignment graphs

| File | Meaning |
|---|---|
| `rdf/gba_entity_alignments_round2.ttl` | Current graph with 30,985 `owl:sameAs` and 207 `skos:closeMatch` links |
| `rdf/gba_entity_alignments_v5_baseline.ttl` | Baseline alignment graph retained for audit |

| Predicate / field | Meaning |
|---|---|
| `owl:sameAs` | Same-source language views of one canonical source record; 30,985 links |
| `skos:closeMatch` | Model-assisted cross-source candidate relation; 207 links; not human confirmed |
| `gba:originalPredicate` | Original `skos:exactMatch` predicate in reified audit records |
| `gba:currentPredicate` | Replacement predicate `skos:closeMatch` |
| `gba:supersededBy` | Links a reified original record to the current closeMatch statement |
| `gba:notHumanGold` | Boolean flag; true for model-assisted links |
| `gba:pairId`, `gba:sourceEntityId`, `gba:targetEntityId` | Candidate pair provenance |
| `gba:identityBasis` | Reason for the asserted relation |

## PROV-O provenance graph

Files: `rdf/gba_entity_provenance.ttl`, `provenance/entity_provenance_index.csv`.

| Class / predicate | Meaning |
|---|---|
| `prov:Entity` / `gba:Entity` | Canonical GBA-MKG entity |
| `gba:SourceRecord` | One concrete record in an original source dataset |
| `prov:Agent` / `gba:SourceProvider` | Original provider or platform |
| `prov:SoftwareAgent` | GBA-MKG curation pipeline |
| `prov:Activity` | Collection, integration, RDF build or rights-review activity |
| `prov:wasDerivedFrom` | Canonical entity → source record; language view → canonical entity |
| `prov:wasGeneratedBy` | Entity or record → activity |
| `prov:used` | Activity → input record or entity |
| `prov:wasAttributedTo` | Record or entity → agent |
| `gba:rightsClearanceStatus`, `gba:rightsReviewDate` | Source-level rights audit status |

Granularity is **source record**. Field-level lineage is not claimed.

## `data/final_pair_labels_240_round2.csv`

| Column | Meaning |
|---|---|
| `pair_id`, `source_entity_id`, `target_entity_id` | Candidate pair identifiers |
| `source_entity_name`, `target_entity_name`, `language_pair`, `entity_type`, `domain`, `risk_level`, `conflict_type` | Descriptive pair context |
| `model_a_label`, `model_b_label` | Labels used in the reported 240-pair statistics |
| `model_a_raw_label`, `model_b_raw_label` | Raw model-table labels retained for audit |
| `agreement`, `proposed_silver_label`, `status`, `review_flags` | Stage 4 processing fields |
| `human_review_decision` | Recorded single-reviewer decision for 76 pairs; no rationale metadata |
| `model_c_decision`, `model_c_evidence_grade`, `model_c_reason` | Model C v2 curation output |
| `project_selected_label` | Project-selected label; not a gold label |
| `project_selected_label_source` | `LLM_ASSISTED_SILVER` or `MODEL_C_CURATION_LABEL` |
| `project_selected_label_status` | Verification status of the selected label |
| `human_decision_evidence_status` | Records that the human CSV contains no rationale metadata |

## Other tables and metadata

| File | Meaning |
|---|---|
| `source_inventory.csv` | 22 acquired source rows: 19 integrated and 3 archived zero-record |
| `collection_manifest_v25.csv`, `collection_manifest_v35.csv` | Source artifact URLs, timestamps, snapshots and SHA-256 hashes |
| `rights/rights_clearance_20261219.csv` | Per-source clearance decisions for 19 contributing sources |
| `rights/rights_clearance_20261206.csv` | Earlier per-source review retained for audit |
| `rights/terms_evidence.json` | Original terms-page response evidence |
| `rights/terms_recheck_20261207.json` | Earlier terms re-fetch evidence |
| `audit/core_metrics.json` | Recomputed source, rights, provenance and annotation metrics |
| `audit/rdf_integrity.json` | RDF parse, SHACL and identity-semantics results |
| `Release_Manifest.csv` | File-level release inventory |
| `SHA256SUMS.txt` | Checksums for all release files except the two manifest files |
