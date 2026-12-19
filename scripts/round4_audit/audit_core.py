#!/usr/bin/env python3
"""Round 4 Phase A/B evidence audit for GBA-MKG.

All statistics are recomputed from packaged project files. The script writes an
internal evidence manifest and machine-readable core metrics. It does not
modify source data.
"""
from __future__ import annotations

import csv
import hashlib
import json
import random
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PREP = ROOT.parent
WORKSPACE = PREP.parent
R2 = PREP / "round2_revision"
PKG = PREP / "submission_data_package_20261206"
V35 = WORKSPACE / "GBA-MKG_v3_5_stage3_5"
LABELS = ["MATCH", "NON_MATCH", "RELATED", "UNCERTAIN"]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def find_one(patterns: list[str]) -> Path | None:
    for pattern in patterns:
        hits = sorted(WORKSPACE.glob(pattern))
        if hits:
            return hits[0]
    return None


def kappa(pairs: list[tuple[str, str]]) -> float:
    n = len(pairs)
    if not n:
        return 0.0
    ca = Counter(a for a, _ in pairs)
    cb = Counter(b for _, b in pairs)
    po = sum(1 for a, b in pairs if a == b) / n
    pe = sum((ca[label] / n) * (cb[label] / n) for label in LABELS)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def bootstrap_ci(pairs: list[tuple[str, str]], seed: int = 20261206, nboot: int = 5000) -> dict[str, Any]:
    rng = random.Random(seed)
    values: list[float] = []
    for _ in range(nboot):
        sample = [pairs[rng.randrange(len(pairs))] for _ in range(len(pairs))]
        values.append(kappa(sample))
    values.sort()
    return {
        "seed": seed,
        "resamples": nboot,
        "method": "non-parametric paired percentile bootstrap",
        "lower_index_zero_based": 125,
        "upper_index_zero_based": 4874,
        "lower": values[125],
        "upper": values[4874],
    }


def source_family(source_id: str) -> str:
    if source_id == "WD":
        return "Wikidata"
    if source_id.startswith("HK_CSDI"):
        return "Hong Kong CSDI"
    if source_id.startswith("HK_"):
        return "Hong Kong DATA.GOV.HK"
    if source_id.startswith("MO_"):
        return "Macao Open Data Platform"
    return "Other"


def main() -> None:
    evidence_patterns = {
        "source_inventory.csv": ["**/submission_data_package_20261206/source_inventory.csv", "**/GBA-MKG/source_inventory.csv"],
        "collection_manifest_v25.csv": ["**/submission_data_package_20261206/collection_manifest_v25.csv", "**/*/collection_manifest_v25.csv"],
        "collection_manifest_v35.csv": ["**/submission_data_package_20261206/collection_manifest_v35.csv", "**/*/collection_manifest_v35.csv"],
        "license_matrix.csv": ["**/submission_data_package_20261206/license_matrix.csv", "**/*/license_matrix.csv"],
        "rights_clearance_20261206.csv": ["**/rights/rights_clearance_20261206.csv"],
        "terms_evidence.json": ["**/rights/terms_evidence.json"],
        "entity_provenance_index.csv": ["**/provenance/entity_provenance_index.csv"],
        "final_pair_labels_240_round2.csv": ["**/data/final_pair_labels_240_round2.csv"],
        "model_c_adjudication_76_v2.csv": ["**/model_c_adjudication_76_v2.csv"],
        "model_a_annotations.csv": ["**/GBA-MKG_v4_stage4_llm_annotation/model_a_annotations.csv"],
        "model_b_annotations.csv": ["**/GBA-MKG_v4_stage4_llm_annotation/model_b_annotations.csv"],
        "gba_kg_zh.ttl": ["**/submission_data_package_20261206/rdf/gba_kg_zh.ttl"],
        "gba_kg_en.ttl": ["**/submission_data_package_20261206/rdf/gba_kg_en.ttl"],
        "gba_kg_pt.ttl": ["**/submission_data_package_20261206/rdf/gba_kg_pt.ttl"],
        "gba_kg_yue.ttl": ["**/submission_data_package_20261206/rdf/gba_kg_yue.ttl"],
        "alignment_graph": ["**/rdf/gba_entity_alignments_round2.ttl"],
        "provenance_graph": ["**/rdf/gba_entity_provenance.ttl"],
        "shacl_shapes": ["**/validation/shapes/*.ttl"],
        "sparql_queries": ["**/queries/*.rq"],
        "validation_reports": ["**/reports/*validation*.json", "**/reports/rdf_semantic_audit.json"],
        "requirements_lock": ["**/environment/requirements.lock.txt"],
        "rebuild_scripts": ["**/scripts/rebuild_v5_rdf_round2.py", "**/scripts/rebuild_pair_labels_round2.py"],
        "figure_sources": ["**/figures/*.tex", "**/figures/*.svg"],
        "kappa_script": ["**/scripts/reproduce_kappa_ci.py"],
    }

    evidence: list[dict[str, Any]] = []
    paths: dict[str, Path] = {}
    for name, patterns in evidence_patterns.items():
        p = find_one(patterns)
        readable = bool(p and p.is_file())
        digest = sha256(p) if readable and p.stat().st_size < 50_000_000 else None
        if readable:
            paths[name] = p
        evidence.append({
            "artifact": name,
            "path": str(p.relative_to(WORKSPACE)) if p else None,
            "exists": readable,
            "readable": readable,
            "sha256": digest,
            "recomputed": name in {
                "source_inventory.csv", "collection_manifest_v25.csv", "collection_manifest_v35.csv",
                "rights_clearance_20261206.csv", "entity_provenance_index.csv",
                "final_pair_labels_240_round2.csv", "model_c_adjudication_76_v2.csv",
            },
            "notes": "Found by workspace search; canonical packaged copy preferred." if p else "Not found under any accepted filename.",
        })

    inv = read_csv(paths["source_inventory.csv"])
    integrated = [r for r in inv if r["record_status"] == "integrated"]
    archived = [r for r in inv if r["record_status"] == "archived_not_integrated"]
    source_counts: Counter[str] = Counter()
    for r in integrated:
        source_counts[r["source_id"]] += int(r["entity_rows"] or 0)
    family_counts = Counter(source_family(r["source_id"]) for r in integrated)
    family_records: Counter[str] = Counter()
    for r in integrated:
        family_records[source_family(r["source_id"])] += int(r["entity_rows"] or 0)

    rights = read_csv(paths["rights_clearance_20261206.csv"])
    prov = read_csv(paths["entity_provenance_index.csv"])
    labels = read_csv(paths["final_pair_labels_240_round2.csv"])
    model_c = read_csv(paths["model_c_adjudication_76_v2.csv"])

    pairs = [(r["model_a_label"], r["model_b_label"]) for r in labels]
    ci = bootstrap_ci(pairs)
    reviewed = [r for r in labels if r["human_review_decision"]]
    not_reviewed = [r for r in labels if not r["human_review_decision"]]

    metrics: dict[str, Any] = {
        "sources": {
            "inventory_rows": len(inv),
            "integrated_sources": len(integrated),
            "archived_zero_record_sources": len(archived),
            "archived_source_ids": [r["source_id"] for r in archived],
            "source_records_total": sum(int(r["entity_rows"] or 0) for r in inv),
            "integrated_records_total": sum(int(r["entity_rows"] or 0) for r in integrated),
            "counts_by_family": dict(family_counts),
            "records_by_family": dict(family_records),
            "counts_by_source": dict(sorted(source_counts.items())),
            "top_sources": source_counts.most_common(10),
            "lshk_counted_as_source": False,
        },
        "rights": {
            "rows": len(rights),
            "status_counts": dict(Counter(r["clearance_status"] for r in rights)),
            "records_total": sum(int(r["entity_rows"]) for r in rights),
            "family_counts": dict(Counter(source_family(r["source_id"]) for r in rights)),
        },
        "provenance": {
            "rows": len(prov),
            "unique_entities": len({r["entity_id"] for r in prov}),
            "source_count": len({r["source_id"] for r in prov}),
            "activity_counts": dict(Counter(r["processing_activity"] for r in prov)),
            "rights_status_counts": dict(Counter(r["rights_clearance_status"] for r in prov)),
            "granularity_counts": dict(Counter(r["provenance_granularity"] for r in prov)),
        },
        "annotation": {
            "rows": len(labels),
            "unique_pairs": len({r["pair_id"] for r in labels}),
            "model_a_distribution": dict(Counter(r["model_a_label"] for r in labels)),
            "model_b_distribution": dict(Counter(r["model_b_label"] for r in labels)),
            "agreement_counts": dict(Counter(r["agreement"] for r in labels)),
            "exact_agreement": sum(a == b for a, b in pairs),
            "kappa_point": kappa(pairs),
            "kappa_ci": ci,
            "human_rows": len(reviewed),
            "human_distribution": dict(Counter(r["human_review_decision"] for r in reviewed)),
            "model_c_rows": len(model_c),
            "model_c_distribution": dict(Counter(r["model_c_decision"] for r in model_c)),
            "model_c_evidence_sufficiency": dict(Counter(r["evidence_sufficiency"] for r in model_c)),
            "model_c_evidence_grades": dict(Counter(r["evidence_grade"] for r in model_c)),
            "human_vs_model_c_exact": sum(
                r["human_review_decision"] == r["model_c_decision"] for r in reviewed
            ),
            "project_selected_source_counts": dict(Counter(r["project_selected_label_source"] for r in labels)),
            "project_selected_status_counts": dict(Counter(r["project_selected_label_status"] for r in labels)),
            "reviewed_project_equals_model_c": sum(
                r["project_selected_label"] == r["model_c_decision"] for r in reviewed
            ),
            "reviewed_project_equals_human": sum(
                r["project_selected_label"] == r["human_review_decision"] for r in reviewed
            ),
            "nonreviewed_project_equals_silver": sum(
                r["project_selected_label"] == r["proposed_silver_label"] for r in not_reviewed
            ),
            "human_metadata_present": False,
            "human_metadata_note": "human decision file contains only pair_id and human_decision; no reviewer identity, timestamp or rationale",
        },
    }

    manifest_path = ROOT / "audit/evidence_manifest.json"
    metrics_path = ROOT / "audit/core_metrics.json"
    manifest_path.write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
    metrics_path.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(metrics, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
