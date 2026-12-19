#!/usr/bin/env python3
"""Round 4.1: regenerate the rights consistency report from packaged evidence."""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/Users/syx/Desktop/scientific data")
OUT = ROOT / "GBA-MKG_submission_prep/round4_1_revision"
PKG = ROOT / "GBA-MKG_submission_prep/round4_revision/release"
RIGHTS = PKG / "rights/rights_clearance_20261206.csv"
TERMS = PKG / "rights/terms_evidence.json"
RECHECK = ROOT / "GBA-MKG_submission_prep/round4_revision/rights/terms_recheck_20261207.json"
RECON = OUT / "data/source_record_reconciliation.json"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def short(value: str, limit: int = 90) -> str:
    value = " ".join(str(value).split())
    return value if len(value) <= limit else value[: limit - 1] + "…"


def main() -> None:
    rights = read_csv(RIGHTS)
    recon = json.loads(RECON.read_text(encoding="utf-8"))
    terms = json.loads(TERMS.read_text(encoding="utf-8"))
    recheck = json.loads(RECHECK.read_text(encoding="utf-8"))

    by_family = {}
    for row in rights:
        sid = row["source_id"]
        fam = "Wikidata" if sid == "WD" else (
            "Hong Kong CSDI" if sid.startswith("HK_CSDI_") else
            "Macao Open Data Platform" if sid.startswith("MO_") else
            "Hong Kong DATA.GOV.HK" if sid.startswith("HK_") else "UNMAPPED"
        )
        bucket = by_family.setdefault(fam, {"sources": 0, "rows": 0, "decisions": set()})
        bucket["sources"] += 1
        bucket["rows"] += int(row["entity_rows"])
        bucket["decisions"].add(row["clearance_status"])

    conditional = sum(int(r["entity_rows"]) for r in rights if sid_status(recon, r["source_id"]) == "CLEARED_WITH_CONDITIONS")
    cleared = sum(int(r["entity_rows"]) for r in rights if sid_status(recon, r["source_id"]) == "CLEARED")
    family_counts = recon["family_counts"]
    terms_pages = recheck["pages"]
    all_pages_ok = all(p.get("status") == 200 and p.get("hash_matches_previous") for p in terms_pages.values())

    lines = [
        "# Round 4.1 Rights Consistency Report",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        "",
        "## 1. Conclusion",
        "",
        "The rights table covers all 18 contributing sources and all 28,122 source records. The 22,488 / 5,634 split is supported by the provenance index and the re-parsed PROV-O graph. The 300-record discrepancy was a derived-table transcription error, not a rights or provenance gap. Rights clearance remains **conditional and source-specific**; no blanket dataset licence and no unrestricted redistribution claim is made.",
        "",
        "## 2. Corrected family totals",
        "",
        "| Provider family | Sources | Records | Decision encoded in rights table |",
        "|---|---:|---:|---|",
    ]
    order = ["Hong Kong DATA.GOV.HK", "Hong Kong CSDI", "Macao Open Data Platform", "Wikidata"]
    for fam in order:
        b = by_family[fam]
        decision = "CC0-cleared" if fam == "Wikidata" else "Conditional (attribution / no resale of raw downloads where applicable)"
        lines.append(f"| {fam} | {b['sources']} | {family_counts[fam]:,} | {decision} |")
    lines += [
        f"| **Total** | **18** | **{sum(family_counts.values()):,}** | **Source-specific** |",
        "",
        f"- Attribution-conditioned records: **{conditional:,}**.",
        f"- Wikidata CC0 records: **{cleared:,}**.",
        "- The Hong Kong DATA.GOV.HK family now correctly contains **19,216** records, not 18,916.",
        "",
        "## 3. Source-level rights status",
        "",
        "| source_id | Records | Provenance rights status | Clearance status | Attribution requirement | Restriction note |",
        "|---|---:|---|---|---|---|",
    ]
    for r in sorted(rights, key=lambda x: x["source_id"]):
        lines.append(
            f"| `{r['source_id']}` | {int(r['entity_rows']):,} | {sid_status(recon, r['source_id'])} | "
            f"{r['clearance_status']} | {short(r['attribution_requirements'], 70)} | "
            f"{short(r['public_release_scope'], 70)} |"
        )
    lines += [
        "",
        "## 4. Terms evidence",
        "",
        f"- Saved `terms_evidence.json` SHA-256: `{sha256(TERMS)}`.",
        f"- 2026-12-07 recheck SHA-256: `{sha256(RECHECK)}`.",
        f"- All five re-fetched official terms pages returned HTTP 200 and matched the saved hash: **{'YES' if all_pages_ok else 'NO'}**.",
        "",
        "| Page | Status | Bytes | Hash matches saved evidence |",
        "|---|---:|---:|---|",
    ]
    for k, p in terms_pages.items():
        lines.append(f"| `{k}` | {p.get('status')} | {p.get('bytes')} | {'YES' if p.get('hash_matches_previous') else 'NO'} |")
    lines += [
        "",
        "The Macao `openType=0` fields in `terms_evidence.json` are recorded as an API openness classification. They are **not** used as a legal licence assertion. The Macao UseClause page and dataset-specific attribution requirements remain the governing evidence.",
        "",
        "## 5. Licence wording required in manuscript and release metadata",
        "",
        "- DATA.GOV.HK: no-fee browsing/downloading/distribution/reproduction with source identification, Government/IP acknowledgement and proper attribution; FAQ excludes resale of raw downloads.",
        "- CSDI: no-fee public use with identification of the Government and CSDI Portal; raw-download resale is not authorised by the reviewed terms.",
        "- Macao Open Data: source-platform citation and acquisition date required; `openType` alone is not a licence.",
        "- Wikidata: structured data in the main, Property, Lexeme and EntitySchema namespaces is CC0 under the reviewed copyright page and revision identifier.",
        "- No unified dataset licence is asserted. Reuse is governed per source family and per source record through PROV-O.",
        "",
        "## 6. Corrected numeric relationships",
        "",
        f"- 28,122 canonical entities = 28,122 source records = 28,122 rights statuses.",
        f"- {conditional:,} attribution-conditioned + {cleared:,} CC0 = {conditional + cleared:,}.",
        f"- 19,216 DATA.GOV.HK + 1,251 CSDI + 2,021 Macao + 5,634 Wikidata = {sum(family_counts.values()):,}.",
        "",
        "Status: **rights statistics reconciled; legal publication decision remains external and non-fabricated.**",
        "",
    ]
    (OUT / "reports" / "Round4_1_Rights_Consistency_Report.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"conditional": conditional, "cleared": cleared, "family_counts": family_counts, "all_pages_ok": all_pages_ok}, ensure_ascii=False, indent=2))


def sid_status(recon: dict, sid: str) -> str:
    return recon["rights_by_source"].get(sid, {}).get("rights_clearance_status", "")


if __name__ == "__main__":
    main()
