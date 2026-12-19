#!/usr/bin/env python3
"""Audit RDF identity semantics and emit a revised alignment graph.

The v5 graph asserted owl:sameAs for language views of one source record and
skos:exactMatch for LLM-assisted Silver pairs. This script verifies those
claims, measures transitive-closure risk, and writes a round-2 graph that
retains the original exactMatch assertion as a reified audit record while
asserting the current relation as skos:closeMatch.
"""
from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SKOS, XSD

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT.parent / "submission_data_package_20261206"
OUT_RDF = ROOT / "rdf"
OUT_REPORTS = ROOT / "reports"
OUT_RDF.mkdir(parents=True, exist_ok=True)
OUT_REPORTS.mkdir(parents=True, exist_ok=True)

GBA = Namespace("urn:gba-mkg:ontology#")
LANGS = ("zh", "en", "pt", "yue")


class DSU:
    def __init__(self) -> None:
        self.parent: dict[str, str] = {}

    def find(self, x: str) -> str:
        self.parent.setdefault(x, x)
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: str, b: str) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[rb] = ra

    def component_sizes(self) -> list[int]:
        c = Counter(self.find(x) for x in self.parent)
        return sorted(c.values(), reverse=True)


def main() -> None:
    lang_graphs: dict[str, Graph] = {}
    canon_by_node: dict[str, str] = {}
    for lang in LANGS:
        g = Graph().parse(PKG / "rdf" / f"gba_kg_{lang}.ttl", format="turtle")
        lang_graphs[lang] = g
        for s, _, o in g.triples((None, GBA.canonicalEntityId, None)):
            canon_by_node[str(s)] = str(o)

    align = Graph().parse(PKG / "rdf" / "gba_entity_alignments.ttl", format="turtle")
    same_as = list(align.subject_objects(OWL.sameAs))
    exact = list(align.subject_objects(SKOS.exactMatch))

    same_missing_canon = [
        (str(s), str(o)) for s, o in same_as
        if str(s) not in canon_by_node or str(o) not in canon_by_node
    ]
    same_cross_entity = [
        (str(s), str(o), canon_by_node.get(str(s), ""), canon_by_node.get(str(o), ""))
        for s, o in same_as
        if canon_by_node.get(str(s)) != canon_by_node.get(str(o))
    ]
    exact_missing_canon = [
        (str(s), str(o)) for s, o in exact
        if str(s) not in canon_by_node or str(o) not in canon_by_node
    ]
    exact_same_entity = [
        (str(s), str(o), canon_by_node.get(str(s), ""))
        for s, o in exact
        if canon_by_node.get(str(s)) == canon_by_node.get(str(o))
    ]

    dsu_same = DSU()
    for s, o in same_as:
        dsu_same.union(str(s), str(o))
    dsu_exact = DSU()
    for s, o in exact:
        dsu_exact.union(str(s), str(o))
    dsu_all = DSU()
    for s, o in same_as + exact:
        dsu_all.union(str(s), str(o))

    def summary(dsu: DSU) -> dict[str, object]:
        sizes = dsu.component_sizes()
        return {
            "nodes": len(dsu.parent),
            "components": len(sizes),
            "multi_node_components": sum(1 for x in sizes if x > 1),
            "largest_component": sizes[0] if sizes else 0,
            "size_histogram_top10": dict(Counter(sizes).most_common(10)),
        }

    audit = {
        "baseline_owl_sameAs_links": len(same_as),
        "baseline_skos_exactMatch_links": len(exact),
        "sameAs_missing_canonical_id": len(same_missing_canon),
        "sameAs_cross_canonical_entity": len(same_cross_entity),
        "exactMatch_missing_canonical_id": len(exact_missing_canon),
        "exactMatch_within_same_canonical_entity": len(exact_same_entity),
        "sameAs_components": summary(dsu_same),
        "exactMatch_components": summary(dsu_exact),
        "combined_components": summary(dsu_all),
        "interpretation": (
            "owl:sameAs is identity by construction between language views of the same source record; "
            "it is not evidence that distinct source records are the same real-world entity. "
            "skos:exactMatch was model-assisted and not human adjudicated; it is downgraded to "
            "skos:closeMatch in the round-2 graph because closeMatch is not transitive."
        ),
    }

    # Reify each original exactMatch link, retain it for audit, and assert closeMatch as the current relation.
    rev = Graph()
    rev.bind("gba", GBA)
    rev.bind("owl", OWL)
    rev.bind("skos", SKOS)
    rev.bind("prov", Namespace("http://www.w3.org/ns/prov#"))
    rev.bind("dcterms", DCTERMS)
    rev.bind("rdf", RDF)
    rev.bind("rdfs", RDFS)
    rev.bind("xsd", XSD)

    meta = URIRef("urn:gba-mkg:alignment:round2")
    rev.add((meta, RDF.type, GBA.AlignmentDataset))
    rev.add((meta, RDFS.label, Literal("GBA-MKG round-2 alignment graph", lang="en")))
    rev.add((meta, DCTERMS.description, Literal(
        "owl:sameAs links connect language views of one source record. "
        "LLM-assisted cross-source links are asserted as skos:closeMatch; the original skos:exactMatch assertions are retained only as reified audit records.",
        lang="en")))
    rev.add((meta, GBA.sameSourceLinkCount, Literal(len(same_as), datatype=XSD.integer)))
    rev.add((meta, GBA.silverMatchLinkCount, Literal(len(exact), datatype=XSD.integer)))
    rev.add((meta, GBA.notHumanGold, Literal(True, datatype=XSD.boolean)))

    for s, o in same_as:
        rev.add((s, OWL.sameAs, o))
        stmt = BNode()
        rev.add((stmt, RDF.type, RDF.Statement))
        rev.add((stmt, RDF.subject, s))
        rev.add((stmt, RDF.predicate, OWL.sameAs))
        rev.add((stmt, RDF.object, o))
        rev.add((stmt, GBA.identityBasis, Literal("language-view-of-same-source-record", datatype=XSD.string)))

    for s, o in exact:
        new_stmt = BNode()
        rev.add((new_stmt, RDF.type, RDF.Statement))
        rev.add((new_stmt, RDF.subject, s))
        rev.add((new_stmt, RDF.predicate, SKOS.closeMatch))
        rev.add((new_stmt, RDF.object, o))
        rev.add((new_stmt, GBA.alignmentMethod, Literal("llm_assisted_silver_stage4", datatype=XSD.string)))
        rev.add((new_stmt, GBA.notHumanGold, Literal(True, datatype=XSD.boolean)))
        rev.add((new_stmt, GBA.identityBasis, Literal("llm_assisted_silver_match_not_human_adjudicated", datatype=XSD.string)))
        rev.add((new_stmt, DCTERMS.source, Literal("GBA-MKG_v4_stage4_llm_annotation/llm_assisted_silver_standard_v1.csv", datatype=XSD.string)))

        old_stmt = BNode()
        rev.add((old_stmt, RDF.type, RDF.Statement))
        rev.add((old_stmt, RDF.subject, s))
        rev.add((old_stmt, RDF.predicate, SKOS.exactMatch))
        rev.add((old_stmt, RDF.object, o))
        rev.add((old_stmt, GBA.originalPredicate, SKOS.exactMatch))
        rev.add((old_stmt, GBA.currentPredicate, SKOS.closeMatch))
        rev.add((old_stmt, GBA.supersededBy, new_stmt))
        rev.add((old_stmt, GBA.notHumanGold, Literal(True, datatype=XSD.boolean)))
        rev.add((s, SKOS.closeMatch, o))

    out = OUT_RDF / "gba_entity_alignments_round2.ttl"
    rev.serialize(destination=str(out), format="turtle", encoding="utf-8")
    audit["round2_graph_triples"] = len(rev)
    audit["round2_graph_sha256"] = hashlib.sha256(out.read_bytes()).hexdigest()
    audit["round2_sameAs_links"] = len(list(rev.subject_objects(OWL.sameAs)))
    audit["round2_closeMatch_links"] = len(list(rev.subject_objects(SKOS.closeMatch)))
    audit["round2_asserted_exactMatch_links"] = len(list(rev.subject_objects(SKOS.exactMatch)))

    (OUT_REPORTS / "rdf_semantic_audit.json").write_text(
        json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(audit, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
