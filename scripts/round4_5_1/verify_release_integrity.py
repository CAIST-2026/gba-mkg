#!/usr/bin/env python3
"""Recompute GBA-MKG release statistics from the packaged files.

Round 4.5.1 release-integrity verification. Every reported value is recomputed from
files in this repository; nothing is copied from the manuscript. Output is written to
JSON and printed as a PASS/FAIL table.

Usage:
    python3 scripts/round4_5_1/verify_release_integrity.py [--json OUT]
"""
from __future__ import annotations

import argparse
import csv
import json
import platform
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

EXPECTED = {
    "contributing_sources": 18,
    "official_open_data_datasets": 17,
    "wikidata_sources": 1,
    "source_records": 28122,
    "language_views": 57439,
    "language_rdf_triples": 1031033,
    "prov_o_triples": 966813,
    "provider_agents": 18,
    "processing_activities": 7,
    "owl_sameAs": 30985,
    "skos_closeMatch": 207,
    "skos_exactMatch_asserted": 0,
    "reified_exactMatch_audit_records": 207,
    "candidate_pairs": 3238,
    "annotation_pairs": 240,
    "recorded_human_decisions": 76,
    "ab_exact_agreement": 173,
}


def read_csv(rel: str) -> list[dict[str, str]]:
    with (ROOT / rel).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def family(source_id: str) -> str:
    if source_id.startswith("HK_CSDI_"):
        return "CSDI"
    if source_id.startswith("HK_"):
        return "DATA.GOV.HK"
    if source_id.startswith("MO_"):
        return "Macao"
    if source_id == "WD":
        return "Wikidata"
    return "other"


def kappa(a: list[str], b: list[str]) -> float:
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    labels = sorted(set(a) | set(b))
    ca = Counter(a)
    cb = Counter(b)
    pe = sum((ca[l] / n) * (cb[l] / n) for l in labels)
    return (po - pe) / (1 - pe)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=str(ROOT / "reports" / "round4_5_1_integrity_metrics.json"))
    args = ap.parse_args()

    obs: dict[str, int | float | str] = {}

    # --- Source inventory -------------------------------------------------
    inv = [r for r in read_csv("data/source_inventory.csv") if r["record_status"] == "integrated"]
    obs["contributing_sources"] = len(inv)
    obs["official_open_data_datasets"] = sum(1 for r in inv if r["source_id"] != "WD")
    obs["wikidata_sources"] = sum(1 for r in inv if r["source_id"] == "WD")
    obs["source_records"] = sum(int(r["entity_rows"]) for r in inv)
    fam = Counter()
    fam_records = Counter()
    for r in inv:
        fam[family(r["source_id"])] += 1
        fam_records[family(r["source_id"])] += int(r["entity_rows"])
    obs["family_sources"] = dict(fam)
    obs["family_records"] = dict(fam_records)

    # --- Entity universe / language slots ---------------------------------
    eu = read_csv("data/entity_universe_v35.csv")
    obs["entity_universe_rows"] = len(eu)
    for lang in ("zh", "en", "pt", "yue"):
        obs[f"label_{lang}"] = sum(1 for r in eu if (r.get(f"label_{lang}") or "").strip())

    # --- Rights table ------------------------------------------------------
    rights = read_csv("rights/rights_clearance_20261206.csv")
    obs["rights_rows"] = len(rights)
    status_entities: Counter = Counter()
    for r in rights:
        status_entities[r["clearance_status"]] += int(r["entity_rows"])
    obs["rights_status_entities"] = dict(status_entities)

    # --- Annotation artifacts ---------------------------------------------
    pool = read_csv("data/candidate_pool_v35.csv")
    obs["candidate_pairs"] = len(pool)
    final = read_csv("data/final_pair_labels_240_round2.csv")
    obs["annotation_pairs"] = len(final)
    obs["pair_ids_unique"] = len({r["pair_id"] for r in final})
    A = [r["model_a_label"] for r in final]
    B = [r["model_b_label"] for r in final]
    obs["ab_exact_agreement"] = sum(x == y for x, y in zip(A, B))
    obs["ab_exact_agreement_pct"] = round(100 * obs["ab_exact_agreement"] / len(final), 2)
    obs["ab_cohen_kappa"] = round(kappa(A, B), 10)
    rng = random.Random(20261206)
    idx = list(range(len(final)))
    boot = []
    for _ in range(5000):
        s = [rng.choice(idx) for _ in idx]
        boot.append(kappa([A[i] for i in s], [B[i] for i in s]))
    boot.sort()
    obs["kappa_ci95_low"] = round(boot[125], 4)
    obs["kappa_ci95_high"] = round(boot[4874], 4)
    obs["model_a_distribution"] = dict(Counter(A))
    obs["model_b_distribution"] = dict(Counter(B))
    obs["project_selected_distribution"] = dict(Counter(r["project_selected_label"] for r in final))
    obs["human_decision_distribution"] = dict(Counter(r["human_review_decision"] for r in final if r["human_review_decision"]))
    obs["model_c_distribution"] = dict(Counter(r["model_c_decision"] for r in final if r["model_c_decision"]))
    humans = read_csv("data/human_review_answers_76_single_reviewer.csv")
    obs["recorded_human_decisions"] = len(humans)
    obs["human_answer_distribution"] = dict(Counter(r["human_decision"] for r in humans))

    # --- RDF graphs --------------------------------------------------------
    import rdflib
    from rdflib.namespace import OWL, RDF, SKOS, PROV

    gba = rdflib.Namespace("urn:gba-mkg:ontology#")
    lang_triples: dict[str, int] = {}
    total = 0
    for lang in ("zh", "en", "pt", "yue"):
        g = rdflib.Graph()
        g.parse(ROOT / "rdf" / f"gba_kg_{lang}.ttl", format="turtle")
        lang_triples[lang] = len(g)
        total += len(g)
    obs["language_rdf_triples"] = total
    obs["language_triples_by_view"] = lang_triples

    al = rdflib.Graph()
    al.parse(ROOT / "rdf" / "gba_entity_alignments_round2.ttl", format="turtle")
    obs["alignment_round2_triples"] = len(al)
    obs["owl_sameAs"] = len(list(al.triples((None, OWL.sameAs, None))))
    obs["skos_closeMatch"] = len(list(al.triples((None, SKOS.closeMatch, None))))
    obs["skos_exactMatch_asserted"] = len(list(al.triples((None, SKOS.exactMatch, None))))
    # Reified audit records: rdf:Statement nodes whose rdf:predicate is skos:exactMatch
    obs["reified_exactMatch_audit_records"] = sum(
        1 for s in al.subjects(RDF.predicate, SKOS.exactMatch) if (s, RDF.type, RDF.Statement) in al
    )

    prov = rdflib.Graph()
    prov.parse(ROOT / "rdf" / "gba_entity_provenance.ttl", format="turtle")
    obs["prov_o_triples"] = len(prov)
    obs["provider_agents"] = len(set(prov.subjects(RDF.type, PROV.Agent)))
    obs["processing_activities"] = len(set(prov.subjects(RDF.type, PROV.Activity)))
    obs["prov_source_records"] = len(set(prov.subjects(RDF.type, gba.SourceRecord)))
    lv = {s for s in prov.subjects(PROV.wasDerivedFrom, None) if str(s).startswith("urn:gba-mkg:lang:")}
    obs["language_views"] = len(lv)
    lv_by_lang: Counter = Counter()
    for s in lv:
        parts = str(s).split(":")
        if len(parts) > 3:
            lv_by_lang[parts[3]] += 1
    obs["language_views_by_view"] = dict(lv_by_lang)
    obs["prov_canonical_ids"] = len(set(prov.subjects(gba.canonicalEntityId, None)))
    obs["prov_wasDerivedFrom"] = len(list(prov.triples((None, PROV.wasDerivedFrom, None))))

    # --- Compare against the manuscript's stated values -------------------
    checks = []
    for key, want in EXPECTED.items():
        got = obs.get(key)
        checks.append({"metric": key, "expected": want, "observed": got, "status": "MATCH" if got == want else "MISMATCH"})

    result = {
        "verification": "Round 4.5.1 data and RDF integrity",
        "root": str(ROOT),
        "python": sys.version.split()[0],
        "python_implementation": platform.python_implementation(),
        "platform": platform.platform(),
        "rdflib": rdflib.__version__,
        "observed": obs,
        "checks": checks,
        "all_match": all(c["status"] == "MATCH" for c in checks),
    }
    Path(args.json).write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    width = max(len(c["metric"]) for c in checks)
    print(f"{'metric'.ljust(width)}  {'expected':>12}  {'observed':>12}  status")
    print("-" * (width + 40))
    for c in checks:
        print(f"{c['metric'].ljust(width)}  {str(c['expected']):>12}  {str(c['observed']):>12}  {c['status']}")
    print("-" * (width + 40))
    print("ALL_MATCH" if result["all_match"] else "HAS_MISMATCH")
    print(f"metrics written to {args.json}")
    return 0 if result["all_match"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
