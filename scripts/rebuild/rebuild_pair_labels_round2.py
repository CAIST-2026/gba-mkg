#!/usr/bin/env python3
"""Deterministically rebuild the release pair-label table from archived inputs."""
import csv
from collections import Counter
from pathlib import Path

ROOT = Path("/Users/syx/Desktop/scientific data/GBA-MKG_submission_prep/round2_revision/rebuild/labels")
INPUT = Path("/Users/syx/Desktop/scientific data/GBA-MKG_submission_prep/submission_data_package_20261206/annotations/input")
BASE = INPUT / "llm_annotations_with_human_review.csv"
MODEL_C = INPUT / "model_c_adjudication_76_v2.csv"
OUTPUT = ROOT / "final_pair_labels_240.csv"
ROOT.mkdir(parents=True, exist_ok=True)

def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))

base_rows = read_rows(BASE)
c_rows = read_rows(MODEL_C)
base_by_id = {row["pair_id"]: row for row in base_rows}
c_by_id = {row["pair_id"]: row for row in c_rows}
if len(base_by_id) != len(base_rows) or len(c_by_id) != len(c_rows):
    raise SystemExit("pair_id values must be unique in both input tables")
if len(base_rows) != 240 or len(c_rows) != 76 or not set(c_by_id).issubset(base_by_id):
    raise SystemExit("expected 240 base rows and 76 Model C rows whose pair IDs exist in the base")

fields = [
    "pair_id", "source_entity_id", "target_entity_id", "source_entity_name", "target_entity_name",
    "language_pair", "entity_type", "domain", "risk_level", "conflict_type", "model_a_label",
    "model_b_label", "model_a_confidence", "model_b_confidence", "model_a_evidence_level",
    "model_b_evidence_level", "agreement", "proposed_silver_label", "status", "review_flags",
    "human_review_decision", "model_c_decision", "model_c_evidence_grade", "model_c_reason",
    "final_label", "final_label_source", "final_label_status",
]
out = []
for row in base_rows:
    c = c_by_id.get(row["pair_id"], {})
    final = {key: row.get(key, "") for key in fields}
    final.update({
        "model_c_decision": c.get("model_c_decision", ""),
        "model_c_evidence_grade": c.get("evidence_grade", ""),
        "model_c_reason": c.get("concise_reason", ""),
    })
    if c:
        final["final_label"] = c["model_c_decision"]
        final["final_label_source"] = "MODEL_C_FINAL_USER_AUTHORIZED"
        final["final_label_status"] = "FINAL_MODEL_C_COORDINATE_PRIORITY"
    else:
        if row["agreement"].strip().upper() not in {"YES", "TRUE", "1"} or not row["proposed_silver_label"] or row["proposed_silver_label"] == "UNCERTAIN":
            raise SystemExit(f"non-C row is not an agreed non-UNCERTAIN silver label: {row['pair_id']}")
        final["final_label"] = row["proposed_silver_label"]
        final["final_label_source"] = "LLM_ASSISTED_SILVER"
        final["final_label_status"] = "SILVER_NOT_HUMAN_VERIFIED"
    out.append(final)

with OUTPUT.open("w", encoding="utf-8-sig", newline="") as stream:
    writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    writer.writerows(out)

labels = Counter(row["final_label"] for row in out)
sources = Counter(row["final_label_source"] for row in out)
print(f"rows={len(out)} labels={dict(sorted(labels.items()))} sources={dict(sorted(sources.items()))}")
