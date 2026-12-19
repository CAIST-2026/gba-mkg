#!/usr/bin/env python3
"""Round 4 RDF parse, SHACL and identity-semantics audit."""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from pyshacl import validate
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, SH, SKOS

ROOT = Path(__file__).resolve().parents[1]
PREP = ROOT.parent
R2 = PREP / "round2_revision"
PKG = PREP / "submission_data_package_20261206"
GBA = Namespace("urn:gba-mkg:ontology#")
URI_RE = re.compile(r"(?:<)?urn:gba-mkg:lang:([^:]+):entity:([^>]+)(?:>)?")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def shacl(data: Graph, shapes_path: Path) -> dict[str, Any]:
    shapes = Graph().parse(shapes_path, format="turtle")
    conforms, results, _ = validate(
        data_graph=data,
        shacl_graph=shapes,
        advanced=True,
        inference="none",
        serialize_report_graph=False,
    )
    findings = []
    for node in results.subjects(RDF.type, SH.ValidationResult):
        findings.append({
            "focus_node": str(results.value(node, SH.focusNode) or ""),
            "path": str(results.value(node, SH.resultPath) or ""),
            "message": str(results.value(node, SH.resultMessage) or ""),
        })
    return {"conforms": bool(conforms), "violations": len(findings), "sample": findings[:10]}


def uri_parts(uri: URIRef) -> tuple[str, str] | None:
    m = URI_RE.fullmatch(str(uri))
    if not m:
        return None
    return m.group(1), m.group(2)


def connected_component_sizes(edges: list[tuple[str, str]]) -> dict[int, int]:
    parent: dict[str, str] = {}

    def find(x: str) -> str:
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: str, b: str) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for a, b in edges:
        union(a, b)
    sizes = Counter(find(node) for node in parent)
    return dict(sorted(Counter(sizes.values()).items()))


def main() -> None:
    out: dict[str, Any] = {"graphs": {}, "shacl": {}, "identity": {}, "rebuild": {}}

    v5_shapes = PKG / "validation/shapes/gba_v5_shapes.ttl"
    r2_shapes = R2 / "validation/shapes/gba_round2_shapes.ttl"
    language_uris: set[str] = set()

    for lang in ("zh", "en", "pt", "yue"):
        path = PKG / "rdf" / f"gba_kg_{lang}.ttl"
        text = path.read_text(encoding="utf-8")
        language_uris.update(
            f"urn:gba-mkg:lang:{m.group(1)}:entity:{m.group(2)}"
            for m in URI_RE.finditer(text)
        )
        graph = Graph().parse(path, format="turtle")
        out["graphs"][f"gba_kg_{lang}.ttl"] = {
            "triples": len(graph),
            "sha256": sha256(path),
        }
        out["shacl"][f"v5_{lang}"] = shacl(graph, v5_shapes)
        del graph

    align_path = R2 / "rdf/gba_entity_alignments_round2.ttl"
    align = Graph().parse(align_path, format="turtle")
    same = list(align.subject_objects(OWL.sameAs))
    close = list(align.subject_objects(SKOS.closeMatch))
    exact = list(align.subject_objects(SKOS.exactMatch))
    reified = list(align.triples((None, GBA.originalPredicate, SKOS.exactMatch)))
    out["graphs"]["gba_entity_alignments_round2.ttl"] = {
        "triples": len(align),
        "sha256": sha256(align_path),
        "owl_sameAs": len(same),
        "skos_closeMatch": len(close),
        "asserted_skos_exactMatch": len(exact),
        "reified_original_exactMatch": len(reified),
    }

    same_edges: list[tuple[str, str]] = []
    missing_same = 0
    cross_canonical_same = 0
    malformed_same = 0
    self_loop_same = 0
    for s, o in same:
        sp, op = uri_parts(s), uri_parts(o)
        if not sp or not op:
            malformed_same += 1
            continue
        slang, sid = sp
        olang, oid = op
        if str(s) == str(o):
            self_loop_same += 1
        if str(s) not in language_uris or str(o) not in language_uris:
            missing_same += 1
        if sid != oid:
            cross_canonical_same += 1
        if slang == olang:
            malformed_same += 1
        same_edges.append((str(s), str(o)))

    close_edges: list[tuple[str, str]] = []
    cross_canonical_close = 0
    same_canonical_close = 0
    missing_close = 0
    for s, o in close:
        sp, op = uri_parts(s), uri_parts(o)
        if not sp or not op:
            continue
        _, sid = sp
        _, oid = op
        if str(s) not in language_uris or str(o) not in language_uris:
            missing_close += 1
        if sid == oid:
            same_canonical_close += 1
        else:
            cross_canonical_close += 1
        close_edges.append((sid, oid))

    component_sizes = connected_component_sizes(same_edges)
    out["identity"] = {
        "sameAs_endpoints_missing_from_language_graphs": missing_same,
        "sameAs_cross_canonical_links": cross_canonical_same,
        "sameAs_malformed_or_same_language_links": malformed_same,
        "sameAs_self_loops": self_loop_same,
        "sameAs_component_size_distribution": {str(k): v for k, v in component_sizes.items()},
        "closeMatch_endpoints_missing_from_language_graphs": missing_close,
        "closeMatch_cross_canonical_links": cross_canonical_close,
        "closeMatch_same_canonical_links": same_canonical_close,
        "closeMatch_component_size_distribution": {
            str(k): v for k, v in connected_component_sizes(close_edges).items()
        },
        "original_exactMatch_retained_only_as_reified_audit": len(exact) == 0 and len(reified) == 207,
    }

    prov_path = R2 / "rdf/gba_entity_provenance.ttl"
    prov = Graph().parse(prov_path, format="turtle")
    out["graphs"]["gba_entity_provenance.ttl"] = {
        "triples": len(prov),
        "sha256": sha256(prov_path),
    }
    out["shacl"]["round2_provenance"] = shacl(prov, r2_shapes)

    for lang in ("zh", "en", "pt", "yue"):
        released = PKG / "rdf" / f"gba_kg_{lang}.ttl"
        rebuilt = R2 / "rebuild/v5/rdf" / f"gba_kg_{lang}.ttl"
        if rebuilt.exists():
            out["rebuild"][lang] = {
                "released_sha256": sha256(released),
                "rebuilt_sha256": sha256(rebuilt),
                "byte_identical": sha256(released) == sha256(rebuilt),
            }

    dest = ROOT / "audit/rdf_integrity.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
