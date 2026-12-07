#!/usr/bin/env python3
"""Round-2 RDF parsing, identity checks and SHACL validation."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Namespace, RDF
from rdflib.namespace import OWL, SH, SKOS

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT.parent / "submission_data_package_20261206"
V5_SHAPES = PKG / "validation/shapes/gba_v5_shapes.ttl"
R2_SHAPES = ROOT / "validation/shapes/gba_round2_shapes.ttl"
GBA = Namespace("urn:gba-mkg:ontology#")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def shacl(data: Graph, shapes_file: Path) -> dict:
    shapes = Graph().parse(shapes_file, format="turtle")
    conforms, result_graph, _ = validate(
        data_graph=data, shacl_graph=shapes, advanced=True,
        inference="none", serialize_report_graph=False,
    )
    findings = []
    for node in result_graph.subjects(RDF.type, SH.ValidationResult):
        findings.append({
            "focus_node": str(result_graph.value(node, SH.focusNode) or ""),
            "path": str(result_graph.value(node, SH.resultPath) or ""),
            "message": str(result_graph.value(node, SH.resultMessage) or ""),
        })
    return {
        "conforms": bool(conforms),
        "violation_count": len(findings),
        "sample_violations": findings[:10],
    }


def main() -> None:
    out: dict = {"parsed_graphs": {}, "shacl": {}}

    for lang in ("zh", "en", "pt", "yue"):
        p = PKG / "rdf" / f"gba_kg_{lang}.ttl"
        g = Graph().parse(p, format="turtle")
        out["parsed_graphs"][f"gba_kg_{lang}.ttl"] = {
            "triples": len(g), "sha256": sha256(p),
        }
        out["shacl"][f"v5_{lang}"] = shacl(g, V5_SHAPES)

    align_path = ROOT / "rdf/gba_entity_alignments_round2.ttl"
    align = Graph().parse(align_path, format="turtle")
    out["parsed_graphs"]["gba_entity_alignments_round2.ttl"] = {
        "triples": len(align), "sha256": sha256(align_path),
        "owl_sameAs": len(list(align.subject_objects(OWL.sameAs))),
        "skos_closeMatch": len(list(align.subject_objects(SKOS.closeMatch))),
        "asserted_skos_exactMatch": len(list(align.subject_objects(SKOS.exactMatch))),
        "reified_original_exactMatch": sum(
            1 for _ in align.triples((None, GBA.originalPredicate, SKOS.exactMatch))
        ),
    }

    prov_path = ROOT / "rdf/gba_entity_provenance.ttl"
    prov = Graph().parse(prov_path, format="turtle")
    out["parsed_graphs"]["gba_entity_provenance.ttl"] = {
        "triples": len(prov), "sha256": sha256(prov_path),
    }
    out["shacl"]["round2_provenance"] = shacl(prov, R2_SHAPES)

    (ROOT / "reports/rdf_validation_round2.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
