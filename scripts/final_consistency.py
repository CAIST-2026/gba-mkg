#!/usr/bin/env python3
"""Round 4.1: revalidate every retained statistic before writing the final report."""
from __future__ import annotations

import csv
import hashlib
import json
import re
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from rdflib import Graph, URIRef

ROOT = Path("/Users/syx/Desktop/scientific data")
OUT = ROOT / "GBA-MKG_submission_prep/round4_1_revision"
PREV = ROOT / "GBA-MKG_submission_prep/round4_revision/release"
UNIV = ROOT / "GBA-MKG_v3_5_stage3_5/processed_data/entity_universe_v35.csv"
FINAL_LABELS = PREV / "data/final_pair_labels_240_round2.csv"
MANUSCRIPT = OUT / "Scientific_Data_Round4_1_Final_Manuscript.tex"
PDF = OUT / "Scientific_Data_Round4_1_Final_Manuscript.pdf"
DOCX = OUT / "Scientific_Data_Round4_1_Final_Manuscript.docx"
HTML = OUT / "Scientific_Data_Round4_1_Final_Manuscript.formatted.html"
RECON = OUT / "data/source_record_reconciliation.json"
ANN = OUT / "data/annotation_logic_audit.json"
LANGS = ["zh", "en", "pt", "yue"]
RDF_DIR = PREV / "rdf"

OWL_SAME = URIRef("http://www.w3.org/2002/07/owl#sameAs")
SKOS_CLOSE = URIRef("http://www.w3.org/2004/02/skos/core#closeMatch")
RDF_TYPE = URIRef("http://www.w3.org/1999/02/22-rdf-syntax-ns#type")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_manifest(path: Path) -> dict:
    ok = 0
    failures = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        expected, rel = line.split("  ", 1)
        target = path.parent / rel
        actual = sha256(target) if target.is_file() else "MISSING"
        if actual == expected:
            ok += 1
        else:
            failures.append(rel)
    return {"path": str(path), "entries": ok + len(failures), "ok": ok, "failed": len(failures), "failures": failures}


def main() -> None:
    recon = json.loads(RECON.read_text(encoding="utf-8"))
    ann = json.loads(ANN.read_text(encoding="utf-8"))

    with UNIV.open(encoding="utf-8-sig", newline="") as fh:
        universe = list(csv.DictReader(fh))
    with FINAL_LABELS.open(encoding="utf-8-sig", newline="") as fh:
        labels = list(csv.DictReader(fh))

    language_views = sum(
        1 for row in universe for lang in LANGS if row.get(f"label_{lang}", "").strip()
    )
    source_records = len(universe)
    distinct_sources = len({r["source_id"] for r in universe})

    language_triples = {}
    for lang in LANGS:
        graph = Graph()
        graph.parse(RDF_DIR / f"gba_kg_{lang}.ttl", format="turtle")
        language_triples[lang] = len(graph)
    alignment = Graph()
    alignment.parse(RDF_DIR / "gba_entity_alignments_round2.ttl", format="turtle")
    same_as = sum(1 for _ in alignment.subject_objects(OWL_SAME))
    close_match = sum(1 for _ in alignment.subject_objects(SKOS_CLOSE))

    agreement = sum(1 for r in labels if r["agreement"] == "YES")
    human = [r for r in labels if r["human_review_decision"].strip()]
    model_c = [r for r in labels if r["project_selected_label_source"] == "MODEL_C_CURATION_LABEL"]
    model_c_dist = Counter(r["model_c_decision"] for r in model_c)

    tex = MANUSCRIPT.read_text(encoding="utf-8")
    pdf_text = "\n".join((p.extract_text() or "") for p in __import__("pypdf").PdfReader(str(PDF)).pages)
    with zipfile.ZipFile(DOCX) as zf:
        docx_xml = zf.read("word/document.xml").decode("utf-8")
    docx_text = re.sub(r"<[^>]+>", "", docx_xml)
    html_text = HTML.read_text(encoding="utf-8")

    text_checks = {}
    for name, text in {"tex": tex, "pdf": pdf_text, "docx": docx_text, "html": html_text}.items():
        text_checks[name] = {
            "19,216": text.count("19,216"),
            "18,916": text.count("18,916"),
            "28,122": text.count("28,122"),
            "73 UNCERTAIN": text.count("73 UNCERTAIN"),
            "3 RELATED": text.count("3 RELATED"),
        }

    manifest58 = verify_manifest(
        ROOT / "GBA-MKG_submission_prep/round2_revision/repository_release_package/SHA256SUMS.txt"
    )
    manifest82 = verify_manifest(PREV / "SHA256SUMS.txt")

    expected = {
        "source_records": 28122,
        "language_views": 57439,
        "contributing_sources": 18,
        "processing_activities": 7,
        "prov_o_triples": 966813,
        "language_rdf_triples": 1031033,
        "owl_sameAs": 30985,
        "skos_closeMatch": 207,
        "annotation_pairs": 240,
        "ab_agreement": 173,
        "human_decisions": 76,
        "model_c_uncertain": 73,
        "model_c_related": 3,
        "package_checksums_58": 58,
    }
    observed = {
        "source_records": source_records,
        "language_views": language_views,
        "contributing_sources": distinct_sources,
        "processing_activities": recon["prov_o_graph_recount"]["processing_activities"],
        "prov_o_triples": recon["prov_o_graph_recount"]["triples"],
        "language_rdf_triples": sum(language_triples.values()),
        "owl_sameAs": same_as,
        "skos_closeMatch": close_match,
        "annotation_pairs": len(labels),
        "ab_agreement": agreement,
        "human_decisions": len(human),
        "model_c_uncertain": model_c_dist.get("UNCERTAIN", 0),
        "model_c_related": model_c_dist.get("RELATED", 0),
        "package_checksums_58": manifest58["ok"],
    }
    checks = {k: {"expected": v, "observed": observed[k], "status": "MATCH" if v == observed[k] else "MISMATCH"} for k, v in expected.items()}

    result = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "checks": checks,
        "all_numeric_checks_pass": all(v["status"] == "MATCH" for v in checks.values()),
        "language_triples": language_triples,
        "family_counts": recon["family_counts"],
        "rights_status_counts": recon["rights_status_counts"],
        "source_record_reconciliation": {
            "delta_explained": recon["delta_explained_by_chsc_transcription"],
            "authoritative_dg": recon["authoritative_dg_family_total"],
            "published_dg": recon["published_dg_family_total"],
        },
        "annotation_logic": {
            "c_rows_exactly_equal_model_c_v2": ann["c_rows_exactly_equal_model_c_v2"],
            "silver_valid": ann["silver_rows_valid_agreed_non_uncertain"],
            "coordinate_policy_is_narrative_only": ann["coordinate_policy_is_narrative_only"],
            "evaluation_partition_artifacts": ann["evaluation_partition_artifacts"]["file_counts"],
        },
        "text_checks": text_checks,
        "checksum_manifests": {"round3_58_files": manifest58, "round4_82_files": manifest82},
        "deliverable_sha256": {
            p.relative_to(OUT).as_posix(): sha256(p)
            for p in [
                MANUSCRIPT, PDF, DOCX, HTML,
                OUT / "figures/Figure_1_Final.svg", OUT / "figures/Figure_1_Final.pdf", OUT / "figures/Figure_1_Final.png",
            ]
        },
    }
    (OUT / "data" / "final_consistency.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "all_numeric_checks_pass": result["all_numeric_checks_pass"],
        "mismatches": {k: v for k, v in checks.items() if v["status"] != "MATCH"},
        "manifest58": manifest58,
        "manifest82": {"ok": manifest82["ok"], "failed": manifest82["failed"]},
        "text_checks": text_checks,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
