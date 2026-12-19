#!/usr/bin/env python3
"""Round 4.1: audit the real relationship between Model C v2 and project-selected labels."""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/Users/syx/Desktop/scientific data")
OUT = ROOT / "GBA-MKG_submission_prep/round4_1_revision"
PKG = ROOT / "GBA-MKG_submission_prep/submission_data_package_20261206"
V35 = ROOT / "GBA-MKG_v3_5_stage3_5"
REL = ROOT / "GBA-MKG_submission_prep/round4_revision/release"

POLICY = PKG / "model_c_coordinate_priority_policy.md"
V1 = ROOT / "GBA-MKG_submission_prep/human_review/model_c/model_c_adjudication_76.csv"
V2 = PKG / "annotations/input/model_c_adjudication_76_v2.csv"
BUILD = PKG / "code/stage4/build_final_pair_labels.py"
FINAL = REL / "data/final_pair_labels_240_round2.csv"
REVISED = V35 / "benchmark/revised_annotation_set_v35.csv"
SUMMARY = V35 / "annotation_audit/revised_annotation_sampling_summary.json"
SPLITS = {
    "train": V35 / "benchmark/train_pairs_v35.csv",
    "validation": V35 / "benchmark/validation_pairs_v35.csv",
    "test": V35 / "benchmark/test_pairs_v35.csv",
}
RAW_A = ROOT / "GBA-MKG_v4_stage4_llm_annotation/model_a_raw_responses.jsonl"
RAW_B = ROOT / "GBA-MKG_v4_stage4_llm_annotation/model_b_raw_responses.jsonl"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    v1 = {r["pair_id"]: r for r in read_csv(V1)}
    v2 = {r["pair_id"]: r for r in read_csv(V2)}
    final = read_csv(FINAL)
    revised = read_csv(REVISED)
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    policy_text = POLICY.read_text(encoding="utf-8")
    build_text = BUILD.read_text(encoding="utf-8")

    c_rows = [r for r in final if r["project_selected_label_source"] == "MODEL_C_CURATION_LABEL"]
    silver_rows = [r for r in final if r["project_selected_label_source"] == "LLM_ASSISTED_SILVER"]
    c_exact = sum(1 for r in c_rows if r["project_selected_label"] == r["model_c_decision"])
    silver_exact = sum(1 for r in silver_rows if r["project_selected_label"] == r["proposed_silver_label"])
    silver_valid = sum(
        1 for r in silver_rows
        if r["agreement"] == "YES" and r["proposed_silver_label"] not in ("", "UNCERTAIN")
    )
    c_ids_match = set(r["pair_id"] for r in c_rows) == set(v2)

    split_rows = {k: read_csv(p) for k, p in SPLITS.items()}
    split_counts = {k: len(v) for k, v in split_rows.items()}
    split_partition_values = {k: dict(Counter(r.get("partition", "") for r in v)) for k, v in split_rows.items()}
    revised_partition_values = dict(Counter(r.get("partition", "") for r in revised))
    gold_values = dict(Counter(r.get("gold_label", "") for r in revised))

    import re
    has_code_implementation = bool(re.search(
        r"\b(latitude|longitude|distance|haversine|geopy|math\.dist)\b",
        build_text,
        flags=re.I,
    ))
    audit = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "inputs": {
            "policy": {"sha256": sha256(POLICY), "lines": len(policy_text.splitlines())},
            "model_c_v1": {"sha256": sha256(V1), "rows": len(v1), "decisions": dict(Counter(r["model_c_decision"] for r in v1.values()))},
            "model_c_v2": {"sha256": sha256(V2), "rows": len(v2), "decisions": dict(Counter(r["model_c_decision"] for r in v2.values()))},
            "build_script": {"sha256": sha256(BUILD), "implements_coordinate_calculation": has_code_implementation},
            "final_table": {"sha256": sha256(FINAL), "rows": len(final)},
            "revised_annotation_table": {"sha256": sha256(REVISED), "rows": len(revised), "partition_values": revised_partition_values, "gold_label_values": gold_values},
            "raw_model_a_lines": sum(1 for _ in RAW_A.open(encoding="utf-8")),
            "raw_model_b_lines": sum(1 for _ in RAW_B.open(encoding="utf-8")),
        },
        "project_selected_label_source_counts": dict(Counter(r["project_selected_label_source"] for r in final)),
        "project_selected_label_status_counts": dict(Counter(r["project_selected_label_status"] for r in final)),
        "c_rows": len(c_rows),
        "c_rows_exactly_equal_model_c_v2": c_exact,
        "c_pair_ids_equal_model_c_v2_ids": c_ids_match,
        "silver_rows": len(silver_rows),
        "silver_rows_exactly_equal_proposed_label": silver_exact,
        "silver_rows_valid_agreed_non_uncertain": silver_valid,
        "human_decision_rows": sum(1 for r in final if r["human_review_decision"].strip()),
        "human_decision_distribution": dict(Counter(r["human_review_decision"] for r in final if r["human_review_decision"].strip())),
        "coordinate_policy_is_narrative_only": not has_code_implementation,
        "evaluation_partition_artifacts": {
            "summary_counts": summary["partition_pair_counts"],
            "file_counts": split_counts,
            "partition_values": split_partition_values,
            "entity_partition_leakage": summary["entity_partition_leakage"],
            "gold_labels_filled": summary["gold_labels_filled"],
            "kappa_calculated": summary["kappa_calculated"],
        },
    }
    (OUT / "data" / "annotation_logic_audit.json").write_text(
        json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    lines = [
        "# Round 4.1 Annotation Logic Audit",
        "",
        f"Generated: {audit['generated_utc']}",
        "",
        "## 1. Conclusion",
        "",
        "The 76 project-selected labels are verbatim Model C v2 curation outputs. The coordinate-priority policy is a narrative decision principle recorded in `model_c_coordinate_priority_policy.md`; the released deterministic build script copies Model C v2 decisions and does **not** compute coordinate distance or apply a coordinate-priority rule. It must therefore not be described as a reproducible implementation of that policy, and the 76 labels must not be described as human adjudication.",
        "",
        "## 2. Input evidence",
        "",
        "| Input | Rows / lines | SHA-256 |",
        "|---|---:|---|",
        f"| Model C v1 | {len(v1)} | `{sha256(V1)}` |",
        f"| Model C v2 | {len(v2)} | `{sha256(V2)}` |",
        f"| Final 240-pair table | {len(final)} | `{sha256(FINAL)}` |",
        f"| Model A raw responses | {audit['inputs']['raw_model_a_lines']} | `{sha256(RAW_A)}` |",
        f"| Model B raw responses | {audit['inputs']['raw_model_b_lines']} | `{sha256(RAW_B)}` |",
        f"| Coordinate-priority policy note | {len(policy_text.splitlines())} lines | `{sha256(POLICY)}` |",
        f"| Deterministic build script | - | `{sha256(BUILD)}` |",
        "",
        "Model C v1 contained 70 UNCERTAIN, 4 MATCH and 2 RELATED decisions. Model C v2, the input actually used by the release build script, contains 73 UNCERTAIN and 3 RELATED decisions and no MATCH or NON_MATCH.",
        "",
        "## 3. Final-label generation logic",
        "",
        "| Check | Result |",
        "|---|---:|",
        f"| Final rows sourced from Model C v2 | {len(c_rows)} |",
        f"| Final rows exactly equal to Model C v2 decision | {c_exact}/{len(c_rows)} |",
        f"| Model C v2 pair IDs equal final curation pair IDs | {'YES' if c_ids_match else 'NO'} |",
        f"| Final rows sourced from agreed silver labels | {len(silver_rows)} |",
        f"| Silver rows that are agreed non-UNCERTAIN | {silver_valid}/{len(silver_rows)} |",
        f"| Silver rows exactly equal to proposed silver label | {silver_exact}/{len(silver_rows)} |",
        f"| Separate recorded human decisions | {audit['human_decision_rows']} |",
        "",
        "Human decision distribution: " + ", ".join(f"{k} {v}" for k, v in sorted(audit["human_decision_distribution"].items())) + ". These decisions remain in a separate field and are not used as project-selected labels.",
        "",
        "The source/status fields are `LLM_ASSISTED_SILVER` / `SILVER_NOT_HUMAN_VERIFIED` for 164 rows and `MODEL_C_CURATION_LABEL` / `MODEL_C_COORDINATE_PRIORITY_NOT_HUMAN_ADJUDICATION` for 76 rows. The latter status records a project policy label, not an independent human adjudication and not a deterministic coordinate calculation.",
        "",
        "## 4. Is coordinate priority reproducible from released code?",
        "",
        f"Deterministic coordinate calculation found in `build_final_pair_labels.py`: **{'YES' if has_code_implementation else 'NO'}**.",
        "",
        "The script verifies 240 base rows and 76 Model C rows, checks pair-ID uniqueness and subset relations, copies `model_c_decision` into the selected-label field for the 76 pairs, and uses `proposed_silver_label` only for the 164 agreed non-UNCERTAIN pairs. It does not read latitude, longitude, address or distance fields to make or alter a decision.",
        "",
        "## 5. Connected components and partition artifacts",
        "",
        "| Artifact | Count |",
        "|---|---:|",
        f"| Connected components in revised 240-pair planning set | {summary['connected_components']} |",
        f"| Largest component (pairs) | {summary['largest_component_pairs']} |",
        f"| `train_pairs_v35.csv` | {split_counts['train']} |",
        f"| `validation_pairs_v35.csv` | {split_counts['validation']} |",
        f"| `test_pairs_v35.csv` | {split_counts['test']} |",
        f"| Entity partition leakage | {len(summary['entity_partition_leakage'])} |",
        f"| Gold labels filled | {summary['gold_labels_filled']} |",
        f"| Kappa calculated in Stage 3.5 | {'YES' if summary['kappa_calculated'] else 'NO'} |",
        "",
        "The 240-pair release table itself has no `partition` column: " + str(revised_partition_values) + ". The train/validation/test files are component-level planning artifacts with zero entity leakage. No model was trained, tuned or evaluated on them, and no performance result is derived from them. The manuscript must not imply that a formal evaluation partition protocol was executed.",
        "",
        "## 6. Required manuscript correction",
        "",
        "Replace the claim that the 240-pair sample was split so records were not split across evaluation partitions with an explicit statement that an entity-level connected-component split was generated as a planning artifact (145/57/38 pairs, zero entity leakage), that the released 240-pair curation table carries no partition field, and that no train/validation/test model evaluation was performed. Retain 73 UNCERTAIN and 3 RELATED unchanged and continue to describe the 76 rows as Model C v2 curation outputs, not human adjudication.",
        "",
    ]
    (OUT / "reports" / "Round4_1_Annotation_Logic_Audit.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({
        "c_exact": c_exact, "silver_valid": silver_valid,
        "human_decisions": audit["human_decision_rows"],
        "coordinate_code": has_code_implementation,
        "split_counts": split_counts,
        "revised_partition_values": revised_partition_values,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
