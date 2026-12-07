#!/usr/bin/env python3
"""Independently verify Stage 4 / human / Model C pair-label statistics.

Outputs a round-2 CSV with semantically accurate project-selection fields,
confusion matrices and a machine-readable metrics file.
"""
from __future__ import annotations

import csv
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V4 = ROOT.parents[1] / "GBA-MKG_v4_stage4_llm_annotation"
PKG = ROOT.parent / "submission_data_package_20261206"
HUMAN = ROOT.parent / "human_review"
OUT = ROOT / "reports"
DATA = ROOT / "data"
OUT.mkdir(parents=True, exist_ok=True)
DATA.mkdir(parents=True, exist_ok=True)

LABELS = ["MATCH", "NON_MATCH", "RELATED", "UNCERTAIN"]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def counts(rows: list[dict[str, str]], col: str) -> dict[str, int]:
    c = Counter(r.get(col, "") for r in rows)
    return {k: c.get(k, 0) for k in LABELS + sorted(set(c) - set(LABELS)) if c.get(k, 0)}


def kappa(pairs: list[tuple[str, str]]) -> dict[str, float]:
    n = len(pairs)
    if not n:
        return {"po": 0.0, "pe": 0.0, "kappa": 0.0}
    ca = Counter(a for a, _ in pairs)
    cb = Counter(b for _, b in pairs)
    po = sum(a == b for a, b in pairs) / n
    pe = sum((ca[x] / n) * (cb[x] / n) for x in set(ca) | set(cb))
    return {"po": po, "pe": pe, "kappa": (po - pe) / (1 - pe) if pe < 1 else 1.0}


def bootstrap_ci(pairs: list[tuple[str, str]], seed: int = 20261206, nboot: int = 5000) -> tuple[float, float]:
    rng = random.Random(seed)
    n = len(pairs)
    vals = []
    for _ in range(nboot):
        sample = [pairs[rng.randrange(n)] for _ in range(n)]
        vals.append(kappa(sample)["kappa"])
    vals.sort()
    return vals[int(0.025 * nboot)], vals[int(0.975 * nboot) - 1]


def confusion(a: list[str], b: list[str]) -> list[dict[str, object]]:
    keys = sorted(set(a) | set(b) | set(LABELS))
    c = Counter(zip(a, b))
    return [
        {"row": x, "col": y, "count": c[(x, y)]}
        for x in keys for y in keys if c[(x, y)]
    ]


def main() -> None:
    base = read_csv(V4 / "llm_assisted_annotation_v1.csv")
    ma = read_csv(V4 / "model_a_annotations.csv")
    mb = read_csv(V4 / "model_b_annotations.csv")
    human = read_csv(HUMAN / "human_review_answers.csv")
    mc = read_csv(HUMAN / "model_c" / "model_c_adjudication_76_v2.csv")
    final = read_csv(PKG / "final_pair_labels_240.csv")

    base_by = {r["pair_id"]: r for r in base}
    ma_by = {r["pair_id"]: r for r in ma}
    mb_by = {r["pair_id"]: r for r in mb}
    human_by = {r["pair_id"]: r for r in human}
    mc_by = {r["pair_id"]: r for r in mc}
    final_by = {r["pair_id"]: r for r in final}

    checks: dict[str, object] = {}
    checks["row_counts"] = {
        "base": len(base), "model_a": len(ma), "model_b": len(mb),
        "human": len(human), "model_c": len(mc), "final": len(final),
    }
    checks["unique_pair_ids"] = {
        "base": len(base_by), "model_a": len(ma_by), "model_b": len(mb_by),
        "human": len(human_by), "model_c": len(mc_by), "final": len(final_by),
    }
    checks["same_240_pair_set"] = (
        set(base_by) == set(ma_by) == set(mb_by) == set(final_by)
    )
    checks["human_subset_of_240"] = set(human_by).issubset(set(base_by))
    checks["model_c_subset_of_240"] = set(mc_by).issubset(set(base_by))
    checks["human_pair_set_equals_model_c_pair_set"] = set(human_by) == set(mc_by)

    ma_mismatch = [p for p in base_by if base_by[p]["model_a_label"] != ma_by.get(p, {}).get("predicted_label")]
    mb_mismatch = [p for p in base_by if base_by[p]["model_b_label"] != mb_by.get(p, {}).get("predicted_label")]
    fa_mismatch = [p for p in base_by if final_by[p]["model_a_label"] != base_by[p]["model_a_label"]]
    fb_mismatch = [p for p in base_by if final_by[p]["model_b_label"] != base_by[p]["model_b_label"]]
    agreement_mismatch = [
        p for p in base_by
        if base_by[p]["agreement"] != ("YES" if base_by[p]["model_a_label"] == base_by[p]["model_b_label"] else "NO")
    ]
    human_mismatch = [
        p for p in human_by if final_by[p].get("human_review_decision", "") != human_by[p]["human_decision"]
    ]
    mc_mismatch = [
        p for p in mc_by if final_by[p].get("model_c_decision", "") != mc_by[p]["model_c_decision"]
    ]
    checks["label_mapping_errors"] = {
        "base_vs_model_a_raw": ma_mismatch,
        "base_vs_model_b_raw": mb_mismatch,
        "base_vs_final_model_a": fa_mismatch,
        "base_vs_final_model_b": fb_mismatch,
        "agreement_flag": agreement_mismatch,
        "human_vs_final_human": human_mismatch,
        "model_c_vs_final_model_c": mc_mismatch,
    }

    order_issues = [p for p in mc_by if mc_by[p]["source_entity_id"] != base_by[p]["source_entity_id"] or mc_by[p]["target_entity_id"] != base_by[p]["target_entity_id"]]
    checks["model_c_entity_id_order_issues"] = order_issues

    a = [final_by[p]["model_a_label"] for p in final_by]
    b = [final_by[p]["model_b_label"] for p in final_by]
    ab_pairs = list(zip(a, b))
    abk = kappa(ab_pairs)
    ab_ci = bootstrap_ci(ab_pairs)

    hpairs = sorted(human_by)
    h = [human_by[p]["human_decision"] for p in hpairs]
    ha = [final_by[p]["model_a_label"] for p in hpairs]
    hb = [final_by[p]["model_b_label"] for p in hpairs]
    hc = [final_by[p]["model_c_decision"] for p in hpairs]
    hk_a = kappa(list(zip(h, ha)))
    hk_b = kappa(list(zip(h, hb)))
    hk_c = kappa(list(zip(h, hc)))

    metrics = {
        "model_a_distribution_240": counts(final, "model_a_label"),
        "model_b_distribution_240": counts(final, "model_b_label"),
        "human_distribution_76": Counter(h),
        "model_c_distribution_76": Counter(hc),
        "ab_exact_agreement": sum(x == y for x, y in ab_pairs),
        "ab_n": len(ab_pairs),
        "ab_kappa": abk,
        "ab_bootstrap_95ci": list(ab_ci),
        "human_vs_a": {"exact": sum(x == y for x, y in zip(h, ha)), "n": len(h), "kappa": hk_a},
        "human_vs_b": {"exact": sum(x == y for x, y in zip(h, hb)), "n": len(h), "kappa": hk_b},
        "human_vs_c": {"exact": sum(x == y for x, y in zip(h, hc)), "n": len(h), "kappa": hk_c},
    }
    metrics = json.loads(json.dumps(metrics, ensure_ascii=False))

    cm_rows = []
    for name, left, right in [("A_vs_B", a, b), ("Human_vs_A", h, ha), ("Human_vs_B", h, hb), ("Human_vs_ModelC", h, hc)]:
        for row in confusion(left, right):
            cm_rows.append({"comparison": name, **row})
    with (OUT / "confusion_matrices.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["comparison", "row", "col", "count"])
        w.writeheader(); w.writerows(cm_rows)

    suff = Counter(r.get("evidence_sufficiency", "") for r in mc)
    grades = Counter(r.get("evidence_grade", "") for r in mc)
    human_evidence_field = Counter("present" if r.get("human_evidence_level", "").strip() else "empty" for r in mc)
    checks["model_c_evidence_sufficiency"] = dict(suff)
    checks["model_c_evidence_grades"] = dict(grades)
    checks["model_c_human_evidence_level_field"] = dict(human_evidence_field)
    checks["human_csv_columns"] = list(human[0].keys()) if human else []
    checks["human_rationale_available"] = False
    checks["coordinate_priority_claim"] = (
        "Model C returned no MATCH or NON_MATCH for the 76 reviewed pairs; "
        "coordinate agreement was not treated as sufficient evidence of identity."
    )

    # Round-2 CSV with semantically precise project-selected fields.
    src_fields = list(final[0].keys())
    rename = {
        "final_label": "project_selected_label",
        "final_label_source": "project_selected_label_source",
        "final_label_status": "project_selected_label_status",
    }
    new_fields = []
    for f in src_fields:
        new_fields.append(rename.get(f, f))
    new_fields.extend(["model_a_raw_label", "model_b_raw_label", "human_decision_evidence_status"])
    out_rows = []
    for r in final:
        n = {rename.get(k, k): v for k, v in r.items()}
        n["model_a_raw_label"] = ma_by[r["pair_id"]]["predicted_label"]
        n["model_b_raw_label"] = mb_by[r["pair_id"]]["predicted_label"]
        if r["final_label_source"] == "MODEL_C_FINAL_USER_AUTHORIZED":
            n["project_selected_label_source"] = "MODEL_C_CURATION_LABEL"
            n["project_selected_label_status"] = "MODEL_C_COORDINATE_PRIORITY_NOT_HUMAN_ADJUDICATION"
            n["human_decision_evidence_status"] = "NOT_RECORDED_IN_CSV"
        else:
            n["human_decision_evidence_status"] = "NOT_APPLICABLE"
        out_rows.append(n)
    out_csv = DATA / "final_pair_labels_240_round2.csv"
    with out_csv.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=new_fields)
        w.writeheader(); w.writerows(out_rows)

    payload = {
        "checks": checks,
        "metrics": metrics,
        "outputs": {
            "confusion_matrices": "reports/confusion_matrices.csv",
            "round2_labels": "data/final_pair_labels_240_round2.csv",
        },
    }
    (OUT / "alignment_reliability_metrics.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps({"checks": {k: v for k, v in checks.items() if k != "label_mapping_errors"}, "metrics": metrics}, ensure_ascii=False, indent=2))
    print("label_mapping_errors", json.dumps(checks["label_mapping_errors"], ensure_ascii=False))


if __name__ == "__main__":
    main()
