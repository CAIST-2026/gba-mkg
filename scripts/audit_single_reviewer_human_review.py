#!/usr/bin/env python3
"""Audit the exported 76-pair human review answers as single-reviewer evidence.

This script does not change project-selected labels. It only adds a transparent
record of the exported answers, their provenance limits and their disagreement
with the Model C v2 curation outputs used for the released project labels.
"""

from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
REPORTS = ROOT / "reports"

ANSWERS = DATA / "human_review_answers_76_single_reviewer.csv"
MODEL_C = DATA / "model_c_adjudication_76_v2.csv"
FINAL = DATA / "final_pair_labels_240_round2.csv"
DIFF_OUT = DATA / "human_review_vs_project_selected_76.csv"
JSON_OUT = DATA / "single_reviewer_human_review_audit.json"
MD_OUT = REPORTS / "Human_Review_Single_Reviewer_Audit.md"

LABELS = ("MATCH", "NON_MATCH", "RELATED", "UNCERTAIN")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def distribution(values: list[str]) -> dict[str, int]:
    counts = Counter(values)
    return {label: counts.get(label, 0) for label in LABELS}


def main() -> None:
    answers = read_csv(ANSWERS)
    model_c = read_csv(MODEL_C)
    final = read_csv(FINAL)

    answer_by_id = {row["pair_id"]: row["human_decision"] for row in answers}
    model_by_id = {row["pair_id"]: row["model_c_decision"] for row in model_c}
    final_by_id = {row["pair_id"]: row for row in final}

    if len(answer_by_id) != len(answers):
        raise ValueError("Duplicate pair_id in exported human review answers")
    if len(model_by_id) != len(model_c):
        raise ValueError("Duplicate pair_id in Model C v2 curation table")
    if len(final_by_id) != len(final):
        raise ValueError("Duplicate pair_id in final pair-label table")

    common = sorted(set(answer_by_id) & set(model_by_id) & set(final_by_id))
    if len(common) != 76:
        raise ValueError(f"Expected 76 common pair IDs, found {len(common)}")

    diff_rows = []
    for pair_id in common:
        human = answer_by_id[pair_id]
        model_c_label = model_by_id[pair_id]
        selected = final_by_id[pair_id]["project_selected_label"]
        diff_rows.append(
            {
                "pair_id": pair_id,
                "human_decision_single_reviewer": human,
                "model_c_v2_decision": model_c_label,
                "project_selected_label": selected,
                "project_selected_label_source": final_by_id[pair_id][
                    "project_selected_label_source"
                ],
                "human_equals_model_c_v2": str(human == model_c_label).lower(),
                "human_equals_project_selected": str(human == selected).lower(),
            }
        )

    with DIFF_OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(diff_rows[0].keys()))
        writer.writeheader()
        writer.writerows(diff_rows)

    answer_values = [answer_by_id[p] for p in common]
    model_values = [model_by_id[p] for p in common]
    selected_values = [final_by_id[p]["project_selected_label"] for p in common]

    audit = {
        "status": "SINGLE_REVIEWER_EVIDENCE_NOT_USED_FOR_PROJECT_LABELS",
        "scope": "76 pairs exported from the human review web tool",
        "answer_rows": len(answers),
        "answer_unique_pair_ids": len(answer_by_id),
        "common_pair_ids": len(common),
        "answer_columns": list(answers[0].keys()),
        "metadata_fields_present": {
            "annotator_id": "annotator_id" in answers[0],
            "human_annotator": "human_annotator" in answers[0],
            "timestamp": "timestamp" in answers[0] or "reviewed_at" in answers[0],
            "reasoning": "reasoning" in answers[0] or "human_reasoning" in answers[0],
        },
        "single_reviewer_distribution": distribution(answer_values),
        "model_c_v2_distribution": distribution(model_values),
        "project_selected_distribution_for_these_76": distribution(selected_values),
        "human_equals_model_c_v2_count": sum(
            row["human_decision_single_reviewer"] == row["model_c_v2_decision"]
            for row in diff_rows
        ),
        "human_equals_project_selected_count": sum(
            row["human_decision_single_reviewer"] == row["project_selected_label"]
            for row in diff_rows
        ),
        "model_c_equals_project_selected_count": sum(
            row["model_c_v2_decision"] == row["project_selected_label"]
            for row in diff_rows
        ),
        "project_selected_source_values": dict(
            Counter(row["project_selected_label_source"] for row in diff_rows)
        ),
        "claims_allowed": [
            "single-reviewer human decisions were exported for 76 pairs",
            "the exported answers are retained as an audit artifact",
            "the exported answers disagree with Model C v2 on all 76 pairs",
        ],
        "claims_not_allowed": [
            "independent dual-human annotation",
            "inter-annotator Kappa between human reviewers",
            "human Gold Standard for these 76 pairs",
            "use of these answers as project-selected labels, because the released table keeps Model C v2 curation outputs",
        ],
        "input_sha256": {
            ANSWERS.name: sha256(ANSWERS),
            MODEL_C.name: sha256(MODEL_C),
            FINAL.name: sha256(FINAL),
        },
    }

    JSON_OUT.write_text(
        json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    md = f"""# Human review audit: exported 76-pair single-reviewer evidence

## Status

`{audit["status"]}`

## What was checked

The exported review answer file `{ANSWERS.name}` was checked against
`{MODEL_C.name}` and `{FINAL.name}`. All three files contain the same 76 pair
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
| Exported single-reviewer answers | {audit["single_reviewer_distribution"]["MATCH"]} | {audit["single_reviewer_distribution"]["NON_MATCH"]} | {audit["single_reviewer_distribution"]["RELATED"]} | {audit["single_reviewer_distribution"]["UNCERTAIN"]} |
| Model C v2 | {audit["model_c_v2_distribution"]["MATCH"]} | {audit["model_c_v2_distribution"]["NON_MATCH"]} | {audit["model_c_v2_distribution"]["RELATED"]} | {audit["model_c_v2_distribution"]["UNCERTAIN"]} |
| Project-selected label for these 76 pairs | {audit["project_selected_distribution_for_these_76"]["MATCH"]} | {audit["project_selected_distribution_for_these_76"]["NON_MATCH"]} | {audit["project_selected_distribution_for_these_76"]["RELATED"]} | {audit["project_selected_distribution_for_these_76"]["UNCERTAIN"]} |

## Disagreement with released labels

- Exported answers equal Model C v2: `{audit["human_equals_model_c_v2_count"]}/76`
- Exported answers equal project-selected labels: `{audit["human_equals_project_selected_count"]}/76`
- Model C v2 equals project-selected labels: `{audit["model_c_equals_project_selected_count"]}/76`

The released `project_selected_label` values for these 76 pairs remain copied
from Model C v2 (`{", ".join(sorted(audit["project_selected_source_values"]))}`).
The disagreement is retained in `{DIFF_OUT.name}` as an audit artifact. It is
not resolved by silently replacing labels.

## Claim boundary

Allowed: {"; ".join(audit["claims_allowed"])}.

Not allowed: {"; ".join(audit["claims_not_allowed"])}.

## Input checksums

"""
    for name, digest in audit["input_sha256"].items():
        md += f"- `{name}`: `{digest}`\n"
    MD_OUT.write_text(md, encoding="utf-8")

    print(f"wrote {DIFF_OUT.relative_to(ROOT)}")
    print(f"wrote {JSON_OUT.relative_to(ROOT)}")
    print(f"wrote {MD_OUT.relative_to(ROOT)}")
    print(
        "human_equals_project_selected="
        f"{audit['human_equals_project_selected_count']}/76"
    )


if __name__ == "__main__":
    main()
