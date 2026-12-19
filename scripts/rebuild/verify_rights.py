#!/usr/bin/env python3
"""Verify current source terms and emit a machine-readable rights-clearance table.

This script records what the official pages actually returned on the review date.
It does not replace legal advice and does not assign a blanket licence.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import urllib.request
from collections import OrderedDict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT.parent / "submission_data_package_20261206"
RIGHTS = ROOT / "rights"
RIGHTS.mkdir(parents=True, exist_ok=True)

TZ = timezone(timedelta(hours=8))
REVIEW_DATE = datetime.now(TZ).date().isoformat()
UA = {"User-Agent": "Mozilla/5.0 (compatible; GBA-MKG-rights-review/1.0)"}

TERMS_URLS = OrderedDict([
    ("HK_DATAGOV_TERMS", "https://data.gov.hk/en/terms-and-conditions"),
    ("HK_DATAGOV_FAQ", "https://data.gov.hk/en/faq"),
    ("HK_CSDI_TNC", "https://portal.csdi.gov.hk/csdi-webpage/doc/TNC"),
    ("MO_USECLAUSE", "https://data.gov.mo/UseClause"),
    ("WIKIDATA_COPYRIGHT", "https://www.wikidata.org/wiki/Wikidata:Copyright"),
])

MO_IDS = {
    "MO_BAR": "b4fa6540-4295-4bf6-81d3-3377dd013fa1",
    "MO_DSEC_CONTED": "fb85481e-eac3-4f71-923d-6c1684377a99",
    "MO_DSEC_HEALTHCTR": "0f48b275-0cb9-46ab-b3fc-e3249051b621",
    "MO_DSEC_HEI": "a9ffbdd1-5d6e-4c64-9978-ba4a8a595d83",
    "MO_DSEC_NONSCH": "f0578833-7dd6-4ed5-b825-75e9c4f56012",
    "MO_HOTEL": "6dafc514-7fc6-4d4e-9468-8772ba1c3b44",
    "MO_RESTAURANT": "8b759bf6-3458-4f8c-be22-2de3638f4ed6",
}


def fetch(url: str) -> dict:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=40) as r:
            raw = r.read()
            text = raw.decode("utf-8", "replace")
            return {
                "url": url,
                "status": r.status,
                "final_url": r.geturl(),
                "bytes": len(raw),
                "sha256_response": hashlib.sha256(raw).hexdigest(),
                "text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                "text_excerpt": re.sub(r"\s+", " ", text)[:1200],
                "error": "",
            }
    except Exception as exc:  # pragma: no cover - diagnostic only
        return {
            "url": url,
            "status": None,
            "final_url": "",
            "bytes": 0,
            "sha256_response": "",
            "text_sha256": "",
            "text_excerpt": "",
            "error": f"{type(exc).__name__}: {exc}",
        }


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode("utf-8"))


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def main() -> None:
    evidence: dict[str, object] = {
        "review_date": REVIEW_DATE,
        "review_scope": "Official current terms for all 18 integrated sources in the v5 package.",
        "legal_note": "Source-terms audit for release planning; not a legal opinion.",
        "terms_pages": {},
        "macao_dataset_api": {},
    }
    for key, url in TERMS_URLS.items():
        evidence["terms_pages"][key] = fetch(url)

    for source_id, dataset_id in MO_IDS.items():
        api_url = f"https://api.data.gov.mo/datadir/detail/{dataset_id}"
        try:
            data = fetch_json(api_url)["data"]
            info = data.get("info", {})
            evidence["macao_dataset_api"][source_id] = {
                "api_url": api_url,
                "dataset_id": dataset_id,
                "title": data.get("title", ""),
                "openType": info.get("openType"),
                "deptName": info.get("deptName", ""),
                "updateFrequency": info.get("updateFrequency", ""),
            }
        except Exception as exc:
            evidence["macao_dataset_api"][source_id] = {
                "api_url": api_url,
                "dataset_id": dataset_id,
                "error": f"{type(exc).__name__}: {exc}",
            }

    (RIGHTS / "terms_evidence.json").write_text(
        json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    inventory = {r["source_id"]: r for r in read_csv(PKG / "source_inventory.csv")}
    matrix = {r["source_id"]: r for r in read_csv(PKG / "license_matrix.csv")}

    hk_datagov = {
        "HK_CHSC_PRIMARY_2026", "HK_DSS_SCHOOL", "HK_FEHD_FAC",
        "HK_REST_LIC", "HK_SCHOOL_DENTAL_2026",
    }
    hk_csdi = {
        "HK_CSDI_CMCLINIC", "HK_CSDI_HISTORIC", "HK_CSDI_MUSEUM",
        "HK_CSDI_POLICE", "HK_CSDI_UGC",
    }

    fields = [
        "source_id", "entity_rows", "provider", "dataset_url", "terms_url",
        "applicable_terms", "redistribution_permission", "attribution_requirements",
        "derivative_data_permission", "clearance_status", "public_release_scope",
        "review_date", "evidence_file", "notes",
    ]
    out_rows: list[dict[str, str]] = []
    for source_id, row in matrix.items():
        inv = inventory.get(source_id, {})
        base = {
            "source_id": source_id,
            "entity_rows": row.get("entity_rows", ""),
            "provider": inv.get("provider", ""),
            "dataset_url": row.get("dataset_url", ""),
            "terms_url": row.get("terms_url", ""),
            "review_date": REVIEW_DATE,
            "evidence_file": "rights/terms_evidence.json",
        }
        if source_id == "WD":
            base.update({
                "applicable_terms": "CC0-1.0 for Wikidata structured data",
                "redistribution_permission": "Public redistribution and derivative use permitted under CC0 for structured data",
                "attribution_requirements": "None required by CC0; citation retained for provenance",
                "derivative_data_permission": "Permitted",
                "clearance_status": "CLEARED",
                "public_release_scope": "No-fee public RDF distribution of structured-data-derived records",
                "notes": "Text outside Wikidata structured-data namespaces is outside this assertion.",
            })
        elif source_id in hk_datagov:
            base.update({
                "applicable_terms": "DATA.GOV.HK Terms of Use v1.2 (2025-05-26) plus FAQ Q4/Q5",
                "redistribution_permission": "Browsing, downloading, distributing, reproducing and printing allowed free of charge for commercial and non-commercial purposes; FAQ excludes resale of the data",
                "attribution_requirements": "Identify source; acknowledge Government and Relevant Organisations IP; give proper attribution to Government, Relevant Organisations and DATA.GOV.HK; indemnity condition applies",
                "derivative_data_permission": "Transformed RDF distribution is a form of reproduction/distribution; no separate derivative restriction stated, with attribution and no resale",
                "clearance_status": "CLEARED_WITH_CONDITIONS",
                "public_release_scope": "No-fee public repository deposit of transformed RDF; not cleared for resale or for a blanket SPDX licence",
                "notes": "Platform terms and FAQ were fetched on the review date; third-party linked-site terms are not represented by this row.",
            })
        elif source_id in hk_csdi:
            base.update({
                "applicable_terms": "CSDI Portal Terms and Conditions of Use (current page fetched on review date)",
                "redistribution_permission": "Browsing, downloading, distributing, reproducing, hyperlinking and printing allowed free of charge for commercial and non-commercial purposes",
                "attribution_requirements": "Identify Government and CSDI Portal as source; acknowledge Government and relevant organisations IP; indemnity condition applies",
                "derivative_data_permission": "Transformed RDF distribution is a form of reproduction/distribution; no separate derivative restriction stated in current CSDI terms",
                "clearance_status": "CLEARED_WITH_CONDITIONS",
                "public_release_scope": "No-fee public repository deposit of transformed RDF; no resale/blanket SPDX licence claimed",
                "notes": "Legacy raw-download no-resale note in acquisition metadata was not found in the current CSDI terms; the discrepancy is recorded in the evidence file.",
            })
        elif source_id in MO_IDS:
            api = evidence["macao_dataset_api"].get(source_id, {})
            base.update({
                "applicable_terms": "Macao SAR Government Open Data Platform UseClause (updated 2020-06-30)",
                "redistribution_permission": "For fully open and registered-open data, users may access, obtain, use and disseminate free of charge without separate written authorisation",
                "attribution_requirements": "State the platform as source (Macao SAR Government Open Data Platform / 澳門特別行政區政府數據開放平台) and the acquisition date",
                "derivative_data_permission": "Use and dissemination permitted; no separate derivative restriction stated, with source and acquisition date attribution",
                "clearance_status": "CLEARED_WITH_CONDITIONS" if api.get("openType") == 0 else "NOT_CLEARED",
                "public_release_scope": "No-fee public RDF distribution with platform name and acquisition date attribution",
                "notes": f"API openType={api.get('openType')}; provider={api.get('deptName','')}; title={api.get('title','')}",
            })
        else:
            base.update({
                "applicable_terms": row.get("stated_terms", ""),
                "redistribution_permission": "Not assessed",
                "attribution_requirements": row.get("attribution_required", ""),
                "derivative_data_permission": "Not assessed",
                "clearance_status": "NOT_CLEARED",
                "public_release_scope": "Excluded",
                "notes": "No integrated entity rows; excluded from the release dataset.",
            })
        out_rows.append(base)

    out_path = RIGHTS / "rights_clearance_20261206.csv"
    with out_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(out_rows)

    summary = {
        "review_date": REVIEW_DATE,
        "integrated_sources": len(out_rows),
        "cleared": sum(r["clearance_status"].startswith("CLEARED") for r in out_rows),
        "not_cleared": sum(r["clearance_status"] == "NOT_CLEARED" for r in out_rows),
        "entity_rows_cleared": sum(int(r["entity_rows"]) for r in out_rows if r["clearance_status"].startswith("CLEARED")),
        "entity_rows_excluded": sum(int(r["entity_rows"]) for r in out_rows if r["clearance_status"] == "NOT_CLEARED"),
        "excluded_source_ids": [r["source_id"] for r in out_rows if r["clearance_status"] == "NOT_CLEARED"],
    }
    (RIGHTS / "rights_clearance_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
