#!/usr/bin/env python3
"""Build four language-specific RDF/Turtle graphs and an entity alignment graph."""

from __future__ import annotations

import csv
import hashlib
import json
import shutil
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any
from urllib.parse import quote

from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SKOS, XSD

ROOT = Path("/Users/syx/Desktop/scientific data/GBA-MKG_submission_prep/round2_revision/rebuild/v5")
V35 = Path("/Users/syx/Desktop/scientific data/GBA-MKG_v3_5_stage3_5")
V4 = Path("/Users/syx/Desktop/scientific data/GBA-MKG_v4_stage4_llm_annotation")
V1 = Path("/Users/syx/Desktop/scientific data/GBA-MKG")
RDF_DIR = ROOT / "rdf"
REPORT_DIR = ROOT / "reports"
ONTOLOGY_DIR = ROOT / "ontology"

GBA = Namespace("urn:gba-mkg:ontology#")
WD = Namespace("http://www.wikidata.org/entity/")
WGS = Namespace("http://www.w3.org/2003/01/geo/wgs84_pos#")
PROV = Namespace("http://www.w3.org/ns/prov#")
CC0 = URIRef("http://creativecommons.org/publicdomain/zero/1.0/")

LANGS = ["zh", "en", "pt", "yue"]
LANG_ORDER = {"zh": 0, "en": 1, "pt": 2, "yue": 3}
LANG_LABELS = {
    "zh": "Chinese RDF graph",
    "en": "English RDF graph",
    "pt": "Portuguese RDF graph",
    "yue": "Cantonese-slot RDF graph",
}
TZ = timezone(timedelta(hours=8))


def now_iso() -> str:
    return datetime.now(TZ).isoformat(timespec="seconds")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def safe_uri_id(entity_id: str) -> str:
    return quote(entity_id, safe="")


def lang_uri(entity_id: str, lang: str) -> URIRef:
    return URIRef(f"urn:gba-mkg:lang:{lang}:entity:{safe_uri_id(entity_id)}")


def graph_uri(lang: str) -> URIRef:
    return URIRef(f"urn:gba-mkg:graph:{lang}")


def typed_value(value: str) -> Literal:
    try:
        return Literal(Decimal(value), datatype=XSD.decimal)
    except (InvalidOperation, ValueError):
        return Literal(value, datatype=XSD.string)


def license_value(value: str) -> Any:
    if value.strip().upper() in {"CC0-1.0", "CC0", "CC0 1.0"}:
        return CC0
    return Literal(value, datatype=XSD.string)


def source_value(value: str) -> Any:
    if value.startswith("http://") or value.startswith("https://"):
        return URIRef(value)
    return Literal(value, datatype=XSD.string)


def type_uris(raw: str) -> list[URIRef]:
    out: list[URIRef] = []
    for part in (raw or "").split("|"):
        part = part.strip()
        if not part:
            continue
        if part.startswith("gba:"):
            out.append(GBA[part.split(":", 1)[1]])
        elif part.startswith("wikidata:Q"):
            out.append(WD[part.split(":", 1)[1]])
    return out


def bind_prefixes(g: Graph) -> None:
    for prefix, ns in (
        ("gba", GBA), ("wd", WD), ("wgs", WGS), ("prov", PROV),
        ("dcterms", DCTERMS), ("skos", SKOS), ("owl", OWL), ("rdfs", RDFS),
    ):
        g.bind(prefix, ns)


def build_provenance() -> dict[str, dict[str, str]]:
    out: dict[str, dict[str, str]] = {}
    for row in read_csv(V35 / "processed_data" / "provenance_v25.csv"):
        out[row["entity_id"]] = dict(row)
    for row in read_csv(V35 / "processed_data" / "nondining_v35" / "nondining_provenance_v35.csv"):
        out[row["entity_id"]] = dict(row)
    return out


def build_alt_labels() -> dict[tuple[str, str], set[str]]:
    alt: dict[tuple[str, str], set[str]] = defaultdict(set)
    for row in read_csv(V35 / "processed_data" / "multilingual_labels_v25.csv"):
        lang = row.get("language", "")
        label = row.get("label", "")
        if lang not in LANGS or not label:
            continue
        if row.get("label_role") != "preferred":
            alt[(row["entity_id"], lang)].add(label)
    return alt


def language_labels(entity: dict[str, str]) -> dict[str, tuple[str, list[str]]]:
    primary: dict[str, str] = {}
    alt: dict[str, list[str]] = {}
    if entity.get("label_zh") or entity.get("label_zh_hans"):
        primary["zh"] = entity.get("label_zh") or entity.get("label_zh_hans", "")
        extra = entity.get("label_zh_hans", "")
        if extra and extra != primary["zh"]:
            alt["zh"] = [extra]
    for lang in ("en", "pt", "yue"):
        value = entity.get(f"label_{lang}", "")
        if value:
            primary[lang] = value
    return {lang: (label, alt.get(lang, [])) for lang, label in primary.items() if label}


def add_graph_metadata(g: Graph, lang: str, entity_count: int, generated_at: str) -> None:
    meta = graph_uri(lang)
    g.add((meta, RDF.type, GBA.LanguageGraph))
    g.add((meta, RDFS.label, Literal(LANG_LABELS[lang], lang="en")))
    g.add((meta, DCTERMS.description, Literal(
        f"Language-specific RDF view of GBA-MKG v3.5. Lang={lang}. Labels are source-derived; no machine translation was generated.",
        lang="en",
    )))
    g.add((meta, GBA.languageCode, Literal(lang, datatype=XSD.string)))
    g.add((meta, GBA.entityCount, Literal(entity_count, datatype=XSD.integer)))
    g.add((meta, GBA.generatedAt, Literal(generated_at, datatype=XSD.string)))
    if lang == "yue":
        g.add((meta, RDFS.comment, Literal(
            "The yue slot is not human-verified Cantonese. Traditional Chinese labels are not Cantonese translations.",
            lang="en",
        )))


def add_entity(g: Graph, entity: dict[str, str], lang: str, label: str, alts: list[str], all_alt: set[str], prov: dict[str, str]) -> None:
    eid = entity["entity_id"]
    subj = lang_uri(eid, lang)
    g.add((subj, RDF.type, GBA.Entity))
    g.add((subj, GBA.canonicalEntityId, Literal(eid, datatype=XSD.string)))
    g.add((subj, GBA.languageCode, Literal(lang, datatype=XSD.string)))
    g.add((subj, SKOS.prefLabel, Literal(label, lang=lang)))
    for alt in sorted(set(alts) | all_alt):
        if alt and alt != label:
            g.add((subj, SKOS.altLabel, Literal(alt, lang=lang)))

    raw_types = entity.get("entity_type", "")
    g.add((subj, GBA.entityTypeLiteral, Literal(raw_types, datatype=XSD.string)))
    for t in type_uris(raw_types):
        g.add((subj, RDF.type, t))

    if entity.get("latitude") and entity.get("longitude"):
        g.add((subj, RDF.type, GBA.GeographicEntity))
        g.add((subj, WGS.lat, typed_value(entity["latitude"])))
        g.add((subj, WGS.long, typed_value(entity["longitude"])))

    desc = entity.get(f"description_{lang}", "")
    if desc:
        g.add((subj, DCTERMS.description, Literal(desc, lang=lang)))

    address_field = {"zh": "address_zh", "en": "address_en", "pt": "address_pt"}.get(lang)
    address = entity.get(address_field or "", "")
    if address:
        g.add((subj, GBA.address, Literal(address, lang=lang)))

    p = prov.get(eid, {})
    if p.get("source_url"):
        g.add((subj, DCTERMS.source, source_value(p["source_url"])))
    if p.get("license"):
        g.add((subj, DCTERMS.license, license_value(p["license"])))
    source_id = p.get("source_id") or entity.get("source_id", "")
    if source_id:
        g.add((subj, GBA.sourceId, Literal(source_id, datatype=XSD.string)))
    if entity.get("official_id"):
        g.add((subj, GBA.officialId, Literal(entity["official_id"], datatype=XSD.string)))
    if entity.get("language_evidence"):
        g.add((subj, GBA.languageEvidence, Literal(entity["language_evidence"], datatype=XSD.string)))
    if entity.get("language_origin"):
        g.add((subj, GBA.languageOrigin, Literal(entity["language_origin"], datatype=XSD.string)))
    if entity.get("script"):
        g.add((subj, GBA.script, Literal(entity["script"], datatype=XSD.string)))
    if p.get("retrieved_date"):
        g.add((subj, GBA.retrievedDate, Literal(p["retrieved_date"], datatype=XSD.string)))
    snapshot = p.get("snapshot") or p.get("version_snapshot")
    if snapshot:
        g.add((subj, GBA.snapshot, Literal(snapshot, datatype=XSD.string)))
    evidence = p.get("evidence") or p.get("language_evidence") or p.get("notes")
    if evidence:
        g.add((subj, GBA.provenanceEvidence, Literal(evidence, datatype=XSD.string)))
    if entity.get("last_updated"):
        g.add((subj, DCTERMS.modified, Literal(entity["last_updated"], datatype=XSD.string)))

    if lang == "yue":
        g.add((subj, GBA.cantoneseVerificationStatus, Literal(
            entity.get("cantonese_verification_status", "unverified"), datatype=XSD.string
        )))
        if entity.get("jyutping"):
            g.add((subj, GBA.jyutping, Literal(entity["jyutping"], datatype=XSD.string)))
            g.add((subj, RDFS.comment, Literal(
                "Jyutping is pronunciation transcription, not a Cantonese translation.", lang="en"
            )))


def build_language_graphs(entities: list[dict[str, str]], prov: dict[str, dict[str, str]], alt_labels: dict[tuple[str, str], set[str]], generated_at: str) -> tuple[dict[str, Graph], dict[str, int], dict[str, dict[str, str]]]:
    graphs: dict[str, Graph] = {}
    counts: dict[str, int] = {}
    primary_labels: dict[str, dict[str, str]] = {lang: {} for lang in LANGS}

    for lang in LANGS:
        g = Graph()
        bind_prefixes(g)
        graphs[lang] = g

    for entity in entities:
        labels = language_labels(entity)
        for lang, (label, alts) in labels.items():
            primary_labels[lang][entity["entity_id"]] = label
            add_entity(
                graphs[lang], entity, lang, label, alts,
                alt_labels.get((entity["entity_id"], lang), set()), prov,
            )

    for lang in LANGS:
        counts[lang] = len(primary_labels[lang])
        add_graph_metadata(graphs[lang], lang, counts[lang], generated_at)

    return graphs, counts, primary_labels


def reify_silver_link(g: Graph, subject: URIRef, obj: URIRef, record: dict[str, str], confidence: dict[str, dict[str, str]]) -> None:
    stmt = BNode()
    g.add((stmt, RDF.type, RDF.Statement))
    g.add((stmt, RDF.subject, subject))
    g.add((stmt, RDF.predicate, SKOS.exactMatch))
    g.add((stmt, RDF.object, obj))
    g.add((stmt, GBA.alignmentMethod, Literal("llm_assisted_silver_stage4", datatype=XSD.string)))
    g.add((stmt, GBA.standardType, Literal("LLM_ASSISTED_SILVER", datatype=XSD.string)))
    g.add((stmt, GBA.notHumanGold, Literal(True, datatype=XSD.boolean)))
    g.add((stmt, GBA.pairId, Literal(record.get("pair_id", ""), datatype=XSD.string)))
    g.add((stmt, GBA.sourceEntityId, Literal(record.get("source_entity_id", ""), datatype=XSD.string)))
    g.add((stmt, GBA.targetEntityId, Literal(record.get("target_entity_id", ""), datatype=XSD.string)))
    g.add((stmt, GBA.modelAEvidenceLevel, Literal(record.get("model_a_evidence_level", ""), datatype=XSD.string)))
    g.add((stmt, GBA.modelBEvidenceLevel, Literal(record.get("model_b_evidence_level", ""), datatype=XSD.string)))
    c = confidence.get(record.get("pair_id", ""), {})
    if c.get("model_a_confidence"):
        g.add((stmt, GBA.modelAConfidence, typed_value(c["model_a_confidence"])))
    if c.get("model_b_confidence"):
        g.add((stmt, GBA.modelBConfidence, typed_value(c["model_b_confidence"])))
    g.add((stmt, DCTERMS.source, Literal("GBA-MKG_v4_stage4_llm_annotation/llm_assisted_silver_standard_v1.csv", datatype=XSD.string)))


def build_alignment_graph(primary_labels: dict[str, dict[str, str]], generated_at: str) -> tuple[Graph, dict[str, int]]:
    g = Graph()
    bind_prefixes(g)
    meta = URIRef("urn:gba-mkg:alignment:multilingual")
    g.add((meta, RDF.type, GBA.AlignmentDataset))
    g.add((meta, RDFS.label, Literal("GBA-MKG multilingual entity alignment graph", lang="en")))
    g.add((meta, DCTERMS.description, Literal(
        "owl:sameAs links connect language-specific URIs of the same source entity. skos:exactMatch links are LLM-assisted Silver candidates and are not human Gold Standard.",
        lang="en",
    )))
    g.add((meta, GBA.generatedAt, Literal(generated_at, datatype=XSD.string)))
    g.add((meta, GBA.notHumanGold, Literal(True, datatype=XSD.boolean)))

    all_entity_ids = sorted(set().union(*[set(primary_labels[l]) for l in LANGS]))
    same_source_count = 0
    for eid in all_entity_ids:
        present = sorted([l for l in LANGS if eid in primary_labels[l]], key=lambda x: LANG_ORDER[x])
        for i, left in enumerate(present):
            for right in present[i + 1 :]:
                g.add((lang_uri(eid, left), OWL.sameAs, lang_uri(eid, right)))
                same_source_count += 1

    silver_rows = [r for r in read_csv(V4 / "llm_assisted_silver_standard_v1.csv") if r.get("silver_label") == "MATCH"]
    confidence = {r["pair_id"]: r for r in read_csv(V4 / "llm_assisted_annotation_v1.csv")}
    silver_link_count = 0
    for row in silver_rows:
        sid, tid = row["source_entity_id"], row["target_entity_id"]
        common = [l for l in LANGS if sid in primary_labels[l] and tid in primary_labels[l]]
        for lang in common:
            s, t = lang_uri(sid, lang), lang_uri(tid, lang)
            if s == t:
                continue
            g.add((s, SKOS.exactMatch, t))
            reify_silver_link(g, s, t, row, confidence)
            silver_link_count += 1

    g.add((meta, GBA.sameSourceLinkCount, Literal(same_source_count, datatype=XSD.integer)))
    g.add((meta, GBA.silverMatchLinkCount, Literal(silver_link_count, datatype=XSD.integer)))
    g.add((meta, GBA.silverPairCount, Literal(len(silver_rows), datatype=XSD.integer)))
    return g, {
        "same_source_link_count": same_source_count,
        "silver_match_pair_count": len(silver_rows),
        "silver_match_language_links": silver_link_count,
    }


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    generated_at = "2026-12-05T12:18:11+08:00"
    RDF_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    ONTOLOGY_DIR.mkdir(parents=True, exist_ok=True)

    entities = read_csv(V35 / "processed_data" / "entity_universe_v35.csv")
    prov = build_provenance()
    alt_labels = build_alt_labels()
    graphs, counts, primary_labels = build_language_graphs(entities, prov, alt_labels, generated_at)

    paths: dict[str, Path] = {}
    for lang in LANGS:
        path = RDF_DIR / f"gba_kg_{lang}.ttl"
        graphs[lang].serialize(destination=str(path), format="turtle")
        paths[lang] = path

    alignment, align_counts = build_alignment_graph(primary_labels, generated_at)
    align_path = RDF_DIR / "gba_entity_alignments.ttl"
    alignment.serialize(destination=str(align_path), format="turtle")

    shutil.copyfile(V1 / "ontology" / "gba_ontology.owl", ONTOLOGY_DIR / "gba_ontology.ttl")

    stats: dict[str, Any] = {
        "generated_at": generated_at,
        "source_dataset": "GBA-MKG_v3_5_stage3_5",
        "source_entity_count": len(entities),
        "language_graphs": {},
        "alignment": align_counts,
        "files": {},
    }
    for lang in LANGS:
        type_counts = Counter()
        for s, p, o in graphs[lang].triples((None, RDF.type, None)):
            type_counts[str(o)] += 1
        stats["language_graphs"][lang] = {
            "entity_count": counts[lang],
            "triple_count": len(graphs[lang]),
            "top_types": dict(type_counts.most_common(8)),
            "file": paths[lang].name,
            "sha256": sha256_file(paths[lang]),
        }
        stats["files"][paths[lang].name] = sha256_file(paths[lang])
    stats["files"][align_path.name] = sha256_file(align_path)
    stats["files"]["ontology/gba_ontology.ttl"] = sha256_file(ONTOLOGY_DIR / "gba_ontology.ttl")

    (ROOT / "dataset_manifest.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    report_lines = [
        "# GBA-MKG 多语言 RDF 数据集构建报告",
        "",
        f"生成时间：{generated_at}",
        "",
        "## 输出文件",
        "",
        "| 文件 | 内容 |",
        "|---|---|",
    ]
    for lang in LANGS:
        report_lines.append(f"| `rdf/gba_kg_{lang}.ttl` | {LANG_LABELS[lang]}，{counts[lang]:,} 个实体 |")
    report_lines.extend([
        "| `rdf/gba_entity_alignments.ttl` | 四语言实体对照：同源 `owl:sameAs` + Stage 4 Silver `skos:exactMatch` |",
        "| `ontology/gba_ontology.ttl` | 原 GBA-MKG 本体副本 |",
        "",
        "## 统计",
        "",
        "| 语言 | 实体数 | 三元组数 |",
        "|---|---:|---:|",
    ])
    for lang in LANGS:
        report_lines.append(f"| {lang} | {counts[lang]:,} | {len(graphs[lang]):,} |")
    report_lines.extend([
        "",
        f"- 同源跨语言 `owl:sameAs` 链接：{align_counts['same_source_link_count']:,}",
        f"- Stage 4 Silver MATCH 对数：{align_counts['silver_match_pair_count']:,}",
        f"- Stage 4 Silver 语言级 `skos:exactMatch` 链接：{align_counts['silver_match_language_links']:,}",
        "",
        "## 语义边界",
        "",
        "1. `yue` 是数据语言槽位，不代表人工验证粤语；繁体中文不等于粤语。",
        "2. Stage 4 Silver 对照使用 `skos:exactMatch`，并显式标注 `gba:notHumanGold true`。",
        "3. 未使用 Stage 2.5 的 unverified `possible_match` 候选作为跨实体对齐。",
        "4. 所有标签和来源均来自 v3.5 / v4 既有数据，未生成翻译或新实体。",
        "",
    ])
    (REPORT_DIR / "rdf_build_report.md").write_text("\n".join(report_lines), encoding="utf-8")

    entries = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path.name == "SHA256SUMS.txt":
            continue
        entries.append(f"{sha256_file(path)}  {path.relative_to(ROOT).as_posix()}")
    (ROOT / "SHA256SUMS.txt").write_text("\n".join(entries) + "\n", encoding="utf-8")

    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
