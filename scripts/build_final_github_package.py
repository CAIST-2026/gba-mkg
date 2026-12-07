#!/usr/bin/env python3
"""Build a self-contained final GitHub release package from the verified backup."""
from __future__ import annotations

import csv
import hashlib
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/Users/syx/Desktop/scientific data")
FINAL = ROOT / "GBA-MKG_submission_prep/round4_1_revision"
RESTORE = Path("/tmp/gba_restore_final/Users/syx/Desktop/scientific data")
OUT = FINAL / "RELEASE_FINAL"

V35 = RESTORE / "GBA-MKG_v3_5_stage3_5"
V4 = RESTORE / "GBA-MKG_v4_stage4_llm_annotation"
SP = RESTORE / "GBA-MKG_submission_prep"
SP_CURRENT = ROOT / "GBA-MKG_submission_prep"
REL = SP / "round4_revision/release"


def copy(src: Path, dst_rel: str) -> None:
    if not src.is_file():
        raise SystemExit(f"missing source: {src}")
    dst = OUT / dst_rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def copy_tree(src: Path, dst_rel: str) -> None:
    if not src.is_dir():
        raise SystemExit(f"missing source dir: {src}")
    dst = OUT / dst_rel
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    # Manuscript and figures: only final Round 4.1 versions.
    for name in [
        "Scientific_Data_Round4_1_Final_Manuscript.tex",
        "Scientific_Data_Round4_1_Final_Manuscript.pdf",
        "Scientific_Data_Round4_1_Final_Manuscript.docx",
        "Scientific_Data_Round4_1_Final_Manuscript.formatted.html",
        "Scientific_Data_Round4_1_Final_Manuscript.preview.html",
    ]:
        copy(FINAL / name, f"manuscript/{name}")
    for name in [
        "Figure_1_Final.svg", "Figure_1_Final.pdf", "Figure_1_Final.png",
        "Figure_2_Final.svg", "Figure_2_Final.pdf", "Figure_2_Final.png",
        "Figure_3_Final.svg", "Figure_3_Final.pdf", "Figure_3_Final.png",
    ]:
        copy(FINAL / "figures" / name, f"figures/{name}")

    # Final audit reports.
    for name in [
        "Round4_1_Source_Record_Reconciliation.md",
        "Round4_1_Annotation_Logic_Audit.md",
        "Round4_1_Rights_Consistency_Report.md",
        "Round4_1_Final_Cross_Consistency_Report.md",
    ]:
        copy(FINAL / "reports" / name, f"reports/{name}")

    # RDF, provenance, rights, ontology, queries, validation and environment.
    for name in [
        "gba_kg_zh.ttl", "gba_kg_en.ttl", "gba_kg_pt.ttl", "gba_kg_yue.ttl",
        "gba_entity_alignments_round2.ttl", "gba_entity_alignments_v5_baseline.ttl",
        "gba_entity_provenance.ttl",
    ]:
        copy(REL / "rdf" / name, f"rdf/{name}")
    for name in ["entity_provenance_index.csv", "entity_provenance_summary.json"]:
        copy(REL / "provenance" / name, f"provenance/{name}")
    for name in ["rights_clearance_20261206.csv", "terms_evidence.json"]:
        copy(REL / "rights" / name, f"rights/{name}")
    copy(SP / "round4_revision/rights/terms_recheck_20261207.json", "rights/terms_recheck_20261207.json")
    copy(REL / "ontology/gba_ontology_round2.ttl", "ontology/gba_ontology_round2.ttl")
    copy(REL / "validation/gba_round2_shapes.ttl", "validation/gba_round2_shapes.ttl")
    copy_tree(REL / "queries", "queries")
    copy(REL / "environment/requirements.lock.txt", "environment/requirements.lock.txt")

    # Core data tables and annotation artifacts.
    copy(SP_CURRENT / "submission_data_package_20261206/source_inventory.csv", "data/source_inventory.csv")
    copy(V35 / "processed_data/entity_universe_v35.csv", "data/entity_universe_v35.csv")
    copy(V35 / "collection_manifest_v25.csv", "data/collection_manifest_v25.csv")
    copy(V35 / "collection_manifest_v35.csv", "data/collection_manifest_v35.csv")
    copy(REL / "data/final_pair_labels_240_round2.csv", "data/final_pair_labels_240_round2.csv")
    copy(SP_CURRENT / "submission_data_package_20261206/final_pair_labels_240.csv", "data/final_pair_labels_240_original.csv")
    copy(V35 / "benchmark/revised_annotation_set_v35.csv", "data/revised_annotation_set_v35.csv")
    copy(V35 / "benchmark/candidate_pool_v35.csv", "data/candidate_pool_v35.csv")
    for part in ["train", "validation", "test"]:
        copy(V35 / f"benchmark/{part}_pairs_v35.csv", f"data/{part}_pairs_v35.csv")
    copy(SP_CURRENT / "human_review/model_c/model_c_adjudication_76_v2.csv", "data/model_c_adjudication_76_v2.csv")
    copy(V4 / "model_a_raw_responses.jsonl", "data/model_a_raw_responses.jsonl")
    copy(V4 / "model_b_raw_responses.jsonl", "data/model_b_raw_responses.jsonl")
    for name in ["source_record_reconciliation.json", "annotation_logic_audit.json", "final_consistency.json"]:
        copy(FINAL / "data" / name, f"data/{name}")

    # Documentation. LICENSE_NOTICE is corrected to the reconciled 19,216 total.
    copy(ROOT / "PROJECT_OVERVIEW_FOR_CODEX.md", "docs/PROJECT_OVERVIEW_FOR_CODEX.md")
    copy(V35 / "benchmark/annotation_guidelines_v2.md", "docs/annotation_guidelines_v2.md")
    copy(SP_CURRENT / "submission_data_package_20261206/model_c_coordinate_priority_policy.md", "docs/model_c_coordinate_priority_policy.md")
    for name in ["DATA_AVAILABILITY.md", "REVIEWER_ACCESS.md", "DATA_DICTIONARY.md"]:
        copy(REL / name, f"docs/{name}")
    lic = (REL / "LICENSE_NOTICE.md").read_text(encoding="utf-8").replace("18,916", "19,216")
    (OUT / "docs/LICENSE_NOTICE.md").write_text(lic, encoding="utf-8")
    copy(REL / "CITATION.cff", "CITATION.cff")

    # Scripts: final 4.1 scripts first, then archived rebuild scripts separately.
    copy_tree(FINAL / "scripts", "scripts")
    copy_tree(REL / "scripts", "scripts/rebuild")
    copy_tree(REL / "scripts_round4", "scripts/round4_audit")

    readme = f"""# GBA-MKG — Final Scientific Data Release Candidate

This repository contains the final, reconciled GBA-MKG release candidate. It is a self-contained snapshot of the Round 4.1 final dataset, manuscript, figures, reports, provenance, rights evidence, annotation artifacts and reproducibility scripts.

Generated: {datetime.now(timezone.utc).isoformat()}

## Key reconciled figures

- 28,122 canonical entities and 28,122 source records.
- 18 contributing sources: 5 DATA.GOV.HK (19,216 records), 5 CSDI (1,251), 7 Macao (2,021), 1 Wikidata (5,634).
- 57,439 language-view records and 1,031,033 language-specific RDF triples.
- 30,985 `owl:sameAs` links and 207 `skos:closeMatch` links.
- 966,813 PROV-O triples, 18 provider agents and 7 processing activities.
- 240 annotation pairs; 173/240 A/B agreement; 76 recorded human decisions; 73 Model C `UNCERTAIN` and 3 `RELATED`.

## Important status

This is a **release candidate for review**, not a claimed journal submission or public data deposit. Repository DOI, reviewer access link, author declarations, independent double human review of 76 pairs and raw-source end-to-end rebuild remain external blockers. No DOI, licence, repository URL or author statement has been fabricated.

## Layout

- `manuscript/`: final Round 4.1 TeX, PDF, DOCX, HTML and preview.
- `figures/`: final Figures 1--3 in SVG, PDF and PNG.
- `reports/`: Round 4.1 reconciliation, annotation, rights and cross-consistency reports.
- `data/`: reconciled source, entity, annotation and audit tables.
- `rdf/`: four language graphs, alignment graphs and PROV-O graph.
- `provenance/`, `rights/`, `ontology/`, `queries/`, `validation/`, `environment/`: supporting evidence and rebuild inputs.
- `scripts/`: final and archived reproducibility scripts.
- `docs/`: data dictionary, availability, reviewer access, rights notice, annotation guidelines and project overview.
- `Release_Manifest.csv` and `SHA256SUMS.txt`: integrity manifests.

## Final internal status

READY FOR NEXT REVIEW. External blockers are documented in `reports/Round4_1_Final_Cross_Consistency_Report.md` and `docs/DATA_AVAILABILITY.md`.
"""
    (OUT / "README.md").write_text(readme, encoding="utf-8")

    files = sorted(p for p in OUT.rglob("*") if p.is_file() and p.name not in {"Release_Manifest.csv", "SHA256SUMS.txt"})
    rows = []
    for p in files:
        rel = p.relative_to(OUT).as_posix()
        rows.append((rel, p.stat().st_size, sha256(p)))
    with (OUT / "Release_Manifest.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["path", "bytes", "sha256"])
        w.writerows(rows)
    (OUT / "SHA256SUMS.txt").write_text("\n".join(f"{h}  {rel}" for rel, _, h in rows) + "\n", encoding="utf-8")
    ok = bad = 0
    for line in (OUT / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        h, rel = line.split("  ", 1)
        p = OUT / rel
        if p.is_file() and sha256(p) == h:
            ok += 1
        else:
            bad += 1
            print("FAILED", rel)
    print(f"files={len(rows)} bytes={sum(r[1] for r in rows):,} verified={ok} failed={bad}")


if __name__ == "__main__":
    main()
