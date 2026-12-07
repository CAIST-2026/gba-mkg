#!/usr/bin/env python3
"""Build an entity-level PROV-O provenance graph for GBA-MKG v5.

All values come from the packaged entity universe, the two provenance CSVs,
the rights-clearance table and the source inventory. No provenance is inferred
beyond the granularity recorded in those files.
"""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from urllib.parse import quote

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, OWL, PROV, RDF, RDFS, SKOS, XSD

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT.parent / "submission_data_package_20261206"
V35 = ROOT.parents[1] / "GBA-MKG_v3_5_stage3_5" / "processed_data"
OUT_RDF = ROOT / "rdf"
OUT_PROV = ROOT / "provenance"
OUT_ONTO = ROOT / "ontology"
for p in (OUT_RDF, OUT_PROV, OUT_ONTO):
    p.mkdir(parents=True, exist_ok=True)

GBA = Namespace("urn:gba-mkg:ontology#")
WGS = Namespace("http://www.w3.org/2003/01/geo/wgs84_pos#")
LANGS = ("zh", "en", "pt", "yue")


def safe(s: str) -> str:
    return quote(str(s), safe="")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def canon_uri(entity_id: str) -> URIRef:
    return URIRef(f"urn:gba-mkg:entity:{safe(entity_id)}")


def lang_uri(entity_id: str, lang: str) -> URIRef:
    return URIRef(f"urn:gba-mkg:lang:{lang}:entity:{safe(entity_id)}")


def source_record_uri(entity_id: str, source_id: str) -> URIRef:
    return URIRef(f"urn:gba-mkg:source-record:{safe(source_id)}:{safe(entity_id)}")


def source_agent_uri(source_id: str) -> URIRef:
    return URIRef(f"urn:gba-mkg:agent:source:{safe(source_id)}")


def activity_uri(name: str) -> URIRef:
    return URIRef(f"urn:gba-mkg:activity:{safe(name)}")


def license_term(value: str):
    v = (value or "").strip()
    if v.upper() in {"CC0-1.0", "CC0", "CC0 1.0"}:
        return URIRef("http://creativecommons.org/publicdomain/zero/1.0/")
    if v.startswith("http://") or v.startswith("https://"):
        return URIRef(v)
    return Literal(v, datatype=XSD.string)


def main() -> None:
    entities = read_csv(V35 / "entity_universe_v35.csv")
    prov_rows: dict[str, dict[str, str]] = {}
    prov_origin: dict[str, str] = {}
    for row in read_csv(V35 / "provenance_v25.csv"):
        prov_rows[row["entity_id"]] = row
        prov_origin[row["entity_id"]] = "stage25-integration"
    for row in read_csv(V35 / "nondining_v35" / "nondining_provenance_v35.csv"):
        prov_rows[row["entity_id"]] = row
        prov_origin[row["entity_id"]] = "stage35-nondining"

    inventory = {r["source_id"]: r for r in read_csv(PKG / "source_inventory.csv")}
    rights = {r["source_id"]: r for r in read_csv(ROOT / "rights" / "rights_clearance_20261206.csv")}

    activities = {
        "stage2-wikidata": "Wikidata two-stage SPARQL collection",
        "stage25-integration": "Stage 2.5 multi-source entity integration",
        "stage35-nondining": "Stage 3.5 non-dining official-source integration",
        "stage4-label-integration": "Stage 4 LLM-assisted pair-label integration",
        "v5-rdf-build": "v5 language-specific RDF serialization",
        "round2-rights-review": "Round 2 official source-terms review",
        "round2-provenance-linking": "Round 2 entity-level PROV-O linking",
    }
    pipeline_agent = URIRef("urn:gba-mkg:agent:software:gba-mkg-pipeline")

    g = Graph()
    g.bind("gba", GBA)
    g.bind("prov", PROV)
    g.bind("dcterms", DCTERMS)
    g.bind("owl", OWL)
    g.bind("rdf", RDF)
    g.bind("rdfs", RDFS)
    g.bind("skos", SKOS)
    g.bind("xsd", XSD)
    g.bind("wgs", WGS)

    g.add((pipeline_agent, RDF.type, PROV.SoftwareAgent))
    g.add((pipeline_agent, RDFS.label, Literal("GBA-MKG curation pipeline", lang="en")))
    for name, label in activities.items():
        a = activity_uri(name)
        g.add((a, RDF.type, PROV.Activity))
        g.add((a, RDFS.label, Literal(label, lang="en")))
        g.add((a, PROV.wasAttributedTo, pipeline_agent))

    seen_sources: set[str] = set()
    for source_id, row in inventory.items():
        if source_id not in rights:
            continue
        agent = source_agent_uri(source_id)
        g.add((agent, RDF.type, PROV.Agent))
        g.add((agent, RDF.type, GBA.SourceProvider))
        g.add((agent, RDFS.label, Literal(row.get("provider") or source_id, lang="en")))
        g.add((agent, GBA.sourceId, Literal(source_id, datatype=XSD.string)))
        g.add((agent, GBA.datasetUrl, Literal(row.get("dataset_url", ""), datatype=XSD.string)))
        g.add((agent, GBA.termsUrl, Literal(row.get("terms_url", ""), datatype=XSD.string)))
        g.add((agent, GBA.rightsClearanceStatus, Literal(rights[source_id]["clearance_status"], datatype=XSD.string)))
        g.add((agent, GBA.rightsReviewDate, Literal("2026-12-06", datatype=XSD.string)))
        seen_sources.add(source_id)

    index_rows: list[dict[str, str]] = []
    for ent in entities:
        eid = ent["entity_id"]
        sid = ent.get("source_id") or ""
        p = prov_rows.get(eid, {})
        if not p:
            continue
        r = rights.get(sid, {})
        canon = canon_uri(eid)
        srec = source_record_uri(eid, sid)
        origin = prov_origin.get(eid, "stage25-integration")
        if sid == "WD":
            origin = "stage25-integration"

        g.add((canon, RDF.type, PROV.Entity))
        g.add((canon, RDF.type, GBA.Entity))
        g.add((canon, GBA.canonicalEntityId, Literal(eid, datatype=XSD.string)))
        g.add((canon, GBA.provenanceGranularity, Literal("source_record", datatype=XSD.string)))
        g.add((canon, PROV.wasDerivedFrom, srec))
        g.add((canon, PROV.wasGeneratedBy, activity_uri(origin)))
        g.add((canon, PROV.wasAttributedTo, pipeline_agent))

        g.add((srec, RDF.type, PROV.Entity))
        g.add((srec, RDF.type, GBA.SourceRecord))
        g.add((srec, GBA.sourceId, Literal(sid, datatype=XSD.string)))
        g.add((srec, GBA.officialId, Literal(ent.get("official_id", ""), datatype=XSD.string)))
        if p.get("source_url"):
            g.add((srec, DCTERMS.source, URIRef(p["source_url"]) if p["source_url"].startswith("http") else Literal(p["source_url"], datatype=XSD.string)))
        if p.get("license") or ent.get("license"):
            g.add((srec, DCTERMS.license, license_term(p.get("license") or ent.get("license", ""))))
        if p.get("retrieved_date"):
            g.add((srec, GBA.retrievedDate, Literal(p["retrieved_date"], datatype=XSD.string)))
        snapshot = p.get("snapshot") or p.get("version_snapshot", "")
        if snapshot:
            g.add((srec, GBA.snapshot, Literal(snapshot, datatype=XSD.string)))
        if p.get("download_url"):
            g.add((srec, GBA.downloadUrl, Literal(p["download_url"], datatype=XSD.string)))
        if p.get("original_filename"):
            g.add((srec, GBA.originalFilename, Literal(p["original_filename"], datatype=XSD.string)))
        if p.get("sha256"):
            g.add((srec, GBA.sha256, Literal(p["sha256"], datatype=XSD.string)))
        if p.get("evidence"):
            g.add((srec, GBA.provenanceEvidence, Literal(p["evidence"], datatype=XSD.string)))
        if r.get("dataset_url"):
            g.add((srec, GBA.datasetUrl, Literal(r["dataset_url"], datatype=XSD.string)))
        if r.get("clearance_status"):
            g.add((srec, GBA.rightsClearanceStatus, Literal(r["clearance_status"], datatype=XSD.string)))
        g.add((srec, GBA.rightsReviewDate, Literal("2026-12-06", datatype=XSD.string)))
        if sid in seen_sources:
            g.add((srec, PROV.wasAttributedTo, source_agent_uri(sid)))
            g.add((srec, GBA.sourceProviderAgent, source_agent_uri(sid)))
        g.add((srec, PROV.wasGeneratedBy, activity_uri(origin)))
        g.add((activity_uri(origin), PROV.used, srec))

        for lang in LANGS:
            if ent.get(f"label_{lang}"):
                lv = lang_uri(eid, lang)
                g.add((lv, RDF.type, PROV.Entity))
                g.add((lv, PROV.wasDerivedFrom, canon))
                g.add((lv, PROV.wasGeneratedBy, activity_uri("v5-rdf-build")))
                g.add((lv, PROV.wasAttributedTo, pipeline_agent))
        g.add((activity_uri("v5-rdf-build"), PROV.used, canon))
        g.add((activity_uri("round2-provenance-linking"), PROV.used, srec))
        g.add((activity_uri("round2-provenance-linking"), PROV.used, canon))

        index_rows.append({
            "entity_id": eid,
            "canonical_entity_uri": str(canon),
            "source_record_uri": str(srec),
            "source_id": sid,
            "source_url": p.get("source_url", ""),
            "retrieved_date": p.get("retrieved_date", ""),
            "snapshot": snapshot,
            "license": p.get("license") or ent.get("license", ""),
            "processing_activity": origin,
            "rights_clearance_status": r.get("clearance_status", ""),
            "provenance_granularity": "source_record",
        })

    out_ttl = OUT_RDF / "gba_entity_provenance.ttl"
    g.serialize(destination=str(out_ttl), format="turtle", encoding="utf-8")

    # Append the round-2 PROV/RDF semantics to a copy of the ontology.
    src_onto = (PKG / "gba_ontology.ttl").read_text(encoding="utf-8")
    addition = '''
#######################################################################
# Round 2 provenance and rights terms
#######################################################################

:SourceRecord a owl:Class ;
    rdfs:subClassOf prov:Entity ;
    rdfs:label "Source record"@en ;
    rdfs:comment "A concrete record in an original source dataset."@en .

:SourceProvider a owl:Class ;
    rdfs:subClassOf prov:Agent ;
    rdfs:label "Source provider"@en .

:ProcessingActivity a owl:Class ;
    rdfs:subClassOf prov:Activity ;
    rdfs:label "Processing activity"@en .

:datasetUrl a owl:DatatypeProperty ; rdfs:label "Dataset URL"@en ; rdfs:range xsd:string .
:termsUrl a owl:DatatypeProperty ; rdfs:label "Terms URL"@en ; rdfs:range xsd:string .
:downloadUrl a owl:DatatypeProperty ; rdfs:label "Original download URL"@en ; rdfs:range xsd:string .
:originalFilename a owl:DatatypeProperty ; rdfs:label "Original filename"@en ; rdfs:range xsd:string .
:sha256 a owl:DatatypeProperty ; rdfs:label "SHA-256 of source artifact"@en ; rdfs:range xsd:string .
:sourceProviderAgent a owl:ObjectProperty ; rdfs:label "Source provider agent"@en ; rdfs:range :SourceProvider .
:rightsClearanceStatus a owl:DatatypeProperty ; rdfs:label "Rights clearance status"@en ; rdfs:range xsd:string .
:rightsReviewDate a owl:DatatypeProperty ; rdfs:label "Rights review date"@en ; rdfs:range xsd:string .
:provenanceGranularity a owl:DatatypeProperty ; rdfs:label "Provenance granularity"@en ; rdfs:range xsd:string .
:hasLanguageView a owl:ObjectProperty ; rdfs:label "Has language view"@en .
:identityBasis a owl:DatatypeProperty ; rdfs:label "Identity basis"@en ; rdfs:range xsd:string .
:originalPredicate a owl:ObjectProperty ; rdfs:label "Original predicate retained for audit"@en .
:currentPredicate a owl:ObjectProperty ; rdfs:label "Current semantic predicate"@en .
:supersededBy a owl:ObjectProperty ; rdfs:label "Superseded by"@en .
'''
    (OUT_ONTO / "gba_ontology_round2.ttl").write_text(src_onto + addition, encoding="utf-8")

    fields = list(index_rows[0].keys())
    with (OUT_PROV / "entity_provenance_index.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(index_rows)

    queries = {
        "q1_full_entity_provenance": """
PREFIX gba: <urn:gba-mkg:ontology#>
PREFIX prov: <http://www.w3.org/ns/prov#>
PREFIX dcterms: <http://purl.org/dc/terms/>
SELECT (COUNT(DISTINCT ?e) AS ?n) WHERE {
  ?e a prov:Entity ; gba:canonicalEntityId ?id .
  FILTER NOT EXISTS { ?e a gba:SourceRecord }
  ?e prov:wasDerivedFrom ?src ; prov:wasGeneratedBy ?act ; prov:wasAttributedTo ?agent .
  ?src gba:sourceId ?sid ; dcterms:source ?url ; dcterms:license ?lic ;
       gba:retrievedDate ?date ; gba:snapshot ?snap ; gba:rightsClearanceStatus ?clear .
}
""",
        "q2_language_views_with_canonical_provenance": """
PREFIX gba: <urn:gba-mkg:ontology#>
PREFIX prov: <http://www.w3.org/ns/prov#>
SELECT (COUNT(DISTINCT ?lv) AS ?n) WHERE {
  ?lv prov:wasDerivedFrom ?e .
  ?e gba:canonicalEntityId ?id ; prov:wasDerivedFrom ?src .
  ?src gba:sourceId ?sid ; dcterms:source ?url ; dcterms:license ?lic ; gba:retrievedDate ?date .
}
""",
        "q3_rights_status_counts": """
PREFIX gba: <urn:gba-mkg:ontology#>
SELECT ?status (COUNT(DISTINCT ?src) AS ?n) WHERE {
  ?src a gba:SourceRecord ; gba:rightsClearanceStatus ?status .
} GROUP BY ?status ORDER BY DESC(?n)
""",
        "q4_provenance_granularity": """
PREFIX gba: <urn:gba-mkg:ontology#>
PREFIX prov: <http://www.w3.org/ns/prov#>
SELECT ?granularity (COUNT(DISTINCT ?e) AS ?n) WHERE {
  ?e a prov:Entity ; gba:canonicalEntityId ?id ; gba:provenanceGranularity ?granularity .
} GROUP BY ?granularity
""",
    }
    qdir = ROOT / "queries"
    qdir.mkdir(parents=True, exist_ok=True)
    for name, text in queries.items():
        (qdir / f"{name}.rq").write_text(text.strip() + "\n", encoding="utf-8")

    results: dict[str, object] = {}
    for name, text in queries.items():
        try:
            res = [dict((str(k), str(v)) for k, v in row.asdict().items()) for row in g.query(text)]
            results[name] = {"status": "ok", "rows": res}
        except Exception as exc:
            results[name] = {"status": "error", "error": f"{type(exc).__name__}: {exc}"}
    (OUT_PROV / "provenance_query_results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    summary = {
        "entity_universe_rows": len(entities),
        "entities_with_source_record": len(index_rows),
        "source_records": len({r["source_record_uri"] for r in index_rows}),
        "source_provider_agents": len(seen_sources),
        "processing_activities": len(activities),
        "language_views_linked": sum(1 for e in entities for l in LANGS if e.get(f"label_{l}")),
        "provenance_triples": len(g),
        "provenance_ttl_sha256": hashlib.sha256(out_ttl.read_bytes()).hexdigest(),
        "query_results": results,
    }
    (OUT_PROV / "entity_provenance_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps({k: v for k, v in summary.items() if k != "query_results"}, ensure_ascii=False, indent=2))
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
