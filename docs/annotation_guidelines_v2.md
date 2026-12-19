# GBA-MKG Stage 3.5 Annotation Guidelines v2

Version: 2026-12-04  
Applies to: `pilot_annotation_set_v35.csv`, `revised_annotation_set_v35.csv`, `annotation_round1_v2.csv`, `annotation_round2_v2.csv`, `adjudication_template_v2.csv`.

These guidelines are for **human annotators only**. No automated process, language model, or script may fill a decision, infer a gold label, or compute agreement in place of a human.

---

## 1. Task definition

Decide whether two entity records refer to the **same real-world entity**.

Use four labels:

| Label | Meaning |
|---|---|
| `MATCH` | The two records denote the same real-world entity. |
| `NON_MATCH` | The two records denote different real-world entities. |
| `RELATED` | The records are related but not identical (e.g. a school and its building, a hospital and a clinic operated by it, a street and a district). |
| `UNCERTAIN` | Available evidence is insufficient or internally contradictory. Do not guess. |

Important distinctions:

- **Entity identity** is not name similarity.
- **Institutional equivalence** is not entity identity: two branches of the same organisation are usually `NON_MATCH` unless the record is explicitly for the organisation as a single legal/administrative entity.
- **Semantic relatedness** is not identity. A museum located in a historic building is `RELATED`, not automatically `MATCH`.
- `UNCERTAIN` is a valid final answer for an individual annotator. It is not a failure to annotate.

---

## 2. What you receive for each pair

Each row contains:

- `source_entity_id`, `target_entity_id`
- `source_entity_name`, `target_entity_name`
- `source_language`, `target_language`
- `entity_type`
- `external_ids`
- `geographic_evidence` (latitude/longitude and distance when both sides have coordinates)
- `address_evidence`
- `supporting_attributes` (candidate-generation evidence, not ground truth)
- `provenance`
- `candidate_method`, `language_pair`, `evidence_grades`, `risk_level`, `conflict_type`, `domain`, `negative_reason`

`supporting_attributes` describes why the pair was **proposed**. It is not proof that the pair is a match.

---

## 3. Evidence rules

Use the following precedence. Stronger evidence may override weaker name similarity, but must be documented in `decision_reason`.

### 3.1 Official identifier — strongest

- If both records carry an official identifier from the **same identifier system** (e.g. the same `mapID`, `LICNO`, school `Record ID`, Macao `s_code`, CSDI `FILE_REF`, Wikidata QID) and the values are equal, this is strong evidence for `MATCH`.
- If identifiers differ, this is strong evidence for `NON_MATCH` **only when the identifier systems are demonstrably the same**. Different identifier systems are not comparable.
- A Wikidata QID is an identifier for a Wikidata item, not an official government identifier. It may support identity but is not equivalent to a government ID.

### 3.2 Address — strong but not decisive

- Compare street number, street name, district, and city.
- English and Chinese addresses may be translations of the same address; check numeric components and distinctive street names.
- If addresses are identical or clearly the same location, this supports `MATCH`.
- If street number or street name conflicts, prefer `NON_MATCH` or `UNCERTAIN`, even if names are similar.
- Missing address is not evidence of non-match.

### 3.3 Coordinates — strong when available and precise

- Distance ≤ 50 m with consistent names/types: supports `MATCH`.
- Distance 50–200 m: weak support; inspect address and name.
- Distance > 200 m: usually `NON_MATCH` for point facilities, unless the source records represent a large polygon or campus.
- For historic buildings, Stage 3.5 coordinates are approximate polygon centroids. Treat them as **weak supporting evidence**, not precise locations.
- Missing coordinates are not evidence against identity.

### 3.4 Name — necessary but insufficient

- Compare the full name, not only a shared token.
- Short or generic tokens such as “Central”, “Park”, “Victoria”, “Amigo”, “School”, “Clinic”, “Hong Kong”, “Macau” must **not** by themselves justify `MATCH`.
- Abbreviations and legal suffixes (`Ltd`, `Limited`, `有限公司`, `Limitada`) may be ignored only when the remaining core name is distinctive.
- A shared institutional prefix (e.g. “Caritas…”, “St. …”, “Hong Kong …”) is weak evidence. Many distinct institutions share such prefixes.
- Name variants caused by translation, script, or punctuation differences require corroboration from address, ID, or coordinates.

### 3.5 Entity type — consistency check

- Same type supports `MATCH`; different types usually support `NON_MATCH` or `RELATED`.
- Examples:
  - `gba:Museum` vs `wikidata:Museum` → consistent.
  - `gba:School` vs `gba:HistoricBuilding` → likely `RELATED`, not `MATCH`.
  - `gba:Clinic` vs `gba:Hospital` → usually `NON_MATCH` or `RELATED`.

### 3.6 Multilingual evidence

- `label_zh` may be Simplified or Traditional Chinese depending on the source. **Traditional Chinese is not Cantonese.**
- `label_zh_hans` is Simplified Chinese. It is not a separate language from Chinese.
- `label_yue` is empty in Stage 3.5. No certified Cantonese label was collected.
- Jyutping, where present in older data, is a **pronunciation transcription**, not a Cantonese translation. Never treat a Jyutping string as `label_yue`.
- Portuguese labels are official in many Macao sources. A Chinese–Portuguese name pair from the same official record is strong evidence, but still check address/ID when available.
- Machine translation or LLM-generated text is not accepted as evidence. Stage 3.5 contains no such generated labels.

---

## 4. Special cases in Stage 3.5

### 4.1 Short-token pairs

Rows with `risk_level = HIGH` and `evidence_grades` containing a short/partial match were deliberately retained as ambiguity probes. Annotators should:

1. Read the full names.
2. Require address, ID, or precise coordinate corroboration.
3. Use `NON_MATCH` or `UNCERTAIN` when only a generic token overlaps.

### 4.2 Conflict pairs

`conflict_type` values:

- `one_to_many`: one source record was proposed against multiple targets.
- `many_to_one`: multiple source records were proposed against one target.
- `many_to_many`: both.

A conflict flag is a warning, **not** a decision. A one-to-many conflict may occur because one entity has multiple legitimate aliases; it may also indicate a bad candidate. Annotate each pair independently.

### 4.3 Hard negatives

Rows with a non-empty `negative_reason` were generated by deterministic rules. They are not assumed to be non-matches. Annotate them on the same evidence rules as every other pair.

### 4.4 Approximate historic-building coordinates

CSDI historic-building records are polygons. Stage 3.5 stores the exterior-ring centroid as an approximate point. Do not reject a plausible match solely because the centroid is 100–300 m away from a Wikidata point.

---

## 5. Annotation procedure

1. Work independently. Do not consult the other annotator.
2. Fill `annotator_id`, `annotator_decision`, `decision_reason`, and `annotation_timestamp`.
3. `decision_reason` must cite at least one concrete field, e.g. “same LICNO and same address”, “same street number but different institution type”, “generic token only; no address/ID”.
4. If evidence conflicts, choose `UNCERTAIN` and describe the conflict. Do not resolve by guessing.
5. Do not alter candidate fields, entity IDs, provenance, or any other column.

---

## 6. Adjudication

Adjudication happens only after both independent annotators submit.

- If both annotators choose the same non-`UNCERTAIN` label, that label may become the adjudicated decision.
- If they disagree, or either chooses `UNCERTAIN`, the third adjudicator reviews all evidence and records `adjudicator_decision`.
- The adjudicator may choose any of the four labels, including `UNCERTAIN`.
- `gold_label` is filled only in the adjudication sheet, after adjudication. It is currently empty.
- Cohen's Kappa is computed only after two real annotators have completed the same set of pairs. It is currently **not computed**.

---

## 7. Prohibited actions

- No LLM translation or LLM judgement as annotation.
- No automatic acceptance of name matches.
- No treating Traditional Chinese as Cantonese.
- No treating Jyutping as a Cantonese name.
- No filling gold labels before adjudication.
- No computing Kappa or model performance before real human labels exist.
- No editing `GBA-MKG_v3_stage3/`, `raw_data/`, earlier versions, or SHA-256 baselines.
