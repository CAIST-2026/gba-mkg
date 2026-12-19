# Round 4.1 Rights Consistency Report

Generated: 2026-12-07T06:50:30.239983+00:00

## 1. Conclusion

The rights table covers all 18 contributing sources and all 28,122 source records. The 22,488 / 5,634 split is supported by the provenance index and the re-parsed PROV-O graph. The 300-record discrepancy was a derived-table transcription error, not a rights or provenance gap. Rights clearance remains **conditional and source-specific**; no blanket dataset licence and no unrestricted redistribution claim is made.

## 2. Corrected family totals

| Provider family | Sources | Records | Decision encoded in rights table |
|---|---:|---:|---|
| Hong Kong DATA.GOV.HK | 5 | 19,216 | Conditional (attribution / no resale of raw downloads where applicable) |
| Hong Kong CSDI | 5 | 1,251 | Conditional (attribution / no resale of raw downloads where applicable) |
| Macao Open Data Platform | 7 | 2,021 | Conditional (attribution / no resale of raw downloads where applicable) |
| Wikidata | 1 | 5,634 | CC0-cleared |
| **Total** | **18** | **28,122** | **Source-specific** |

- Attribution-conditioned records: **22,488**.
- Wikidata CC0 records: **5,634**.
- The Hong Kong DATA.GOV.HK family now correctly contains **19,216** records, not 18,916.

## 3. Source-level rights status

| source_id | Records | Provenance rights status | Clearance status | Attribution requirement | Restriction note |
|---|---:|---|---|---|---|
| `HK_CHSC_PRIMARY_2026` | 502 | CLEARED_WITH_CONDITIONS | CLEARED_WITH_CONDITIONS | Identify source; acknowledge Government and Relevant Organisations IP… | No-fee public repository deposit of transformed RDF; not cleared for … |
| `HK_CSDI_CMCLINIC` | 3 | CLEARED_WITH_CONDITIONS | CLEARED_WITH_CONDITIONS | Identify Government and CSDI Portal as source; acknowledge Government… | No-fee public repository deposit of transformed RDF; no resale/blanke… |
| `HK_CSDI_HISTORIC` | 1,182 | CLEARED_WITH_CONDITIONS | CLEARED_WITH_CONDITIONS | Identify Government and CSDI Portal as source; acknowledge Government… | No-fee public repository deposit of transformed RDF; no resale/blanke… |
| `HK_CSDI_MUSEUM` | 18 | CLEARED_WITH_CONDITIONS | CLEARED_WITH_CONDITIONS | Identify Government and CSDI Portal as source; acknowledge Government… | No-fee public repository deposit of transformed RDF; no resale/blanke… |
| `HK_CSDI_POLICE` | 40 | CLEARED_WITH_CONDITIONS | CLEARED_WITH_CONDITIONS | Identify Government and CSDI Portal as source; acknowledge Government… | No-fee public repository deposit of transformed RDF; no resale/blanke… |
| `HK_CSDI_UGC` | 8 | CLEARED_WITH_CONDITIONS | CLEARED_WITH_CONDITIONS | Identify Government and CSDI Portal as source; acknowledge Government… | No-fee public repository deposit of transformed RDF; no resale/blanke… |
| `HK_DSS_SCHOOL` | 78 | CLEARED_WITH_CONDITIONS | CLEARED_WITH_CONDITIONS | Identify source; acknowledge Government and Relevant Organisations IP… | No-fee public repository deposit of transformed RDF; not cleared for … |
| `HK_FEHD_FAC` | 1,352 | CLEARED_WITH_CONDITIONS | CLEARED_WITH_CONDITIONS | Identify source; acknowledge Government and Relevant Organisations IP… | No-fee public repository deposit of transformed RDF; not cleared for … |
| `HK_REST_LIC` | 17,275 | CLEARED_WITH_CONDITIONS | CLEARED_WITH_CONDITIONS | Identify source; acknowledge Government and Relevant Organisations IP… | No-fee public repository deposit of transformed RDF; not cleared for … |
| `HK_SCHOOL_DENTAL_2026` | 9 | CLEARED_WITH_CONDITIONS | CLEARED_WITH_CONDITIONS | Identify source; acknowledge Government and Relevant Organisations IP… | No-fee public repository deposit of transformed RDF; not cleared for … |
| `MO_BAR` | 102 | CLEARED_WITH_CONDITIONS | CLEARED_WITH_CONDITIONS | State the platform as source (Macao SAR Government Open Data Platform… | No-fee public RDF distribution with platform name and acquisition dat… |
| `MO_DSEC_CONTED` | 1,000 | CLEARED_WITH_CONDITIONS | CLEARED_WITH_CONDITIONS | State the platform as source (Macao SAR Government Open Data Platform… | No-fee public RDF distribution with platform name and acquisition dat… |
| `MO_DSEC_HEALTHCTR` | 6 | CLEARED_WITH_CONDITIONS | CLEARED_WITH_CONDITIONS | State the platform as source (Macao SAR Government Open Data Platform… | No-fee public RDF distribution with platform name and acquisition dat… |
| `MO_DSEC_HEI` | 14 | CLEARED_WITH_CONDITIONS | CLEARED_WITH_CONDITIONS | State the platform as source (Macao SAR Government Open Data Platform… | No-fee public RDF distribution with platform name and acquisition dat… |
| `MO_DSEC_NONSCH` | 77 | CLEARED_WITH_CONDITIONS | CLEARED_WITH_CONDITIONS | State the platform as source (Macao SAR Government Open Data Platform… | No-fee public RDF distribution with platform name and acquisition dat… |
| `MO_HOTEL` | 154 | CLEARED_WITH_CONDITIONS | CLEARED_WITH_CONDITIONS | State the platform as source (Macao SAR Government Open Data Platform… | No-fee public RDF distribution with platform name and acquisition dat… |
| `MO_RESTAURANT` | 668 | CLEARED_WITH_CONDITIONS | CLEARED_WITH_CONDITIONS | State the platform as source (Macao SAR Government Open Data Platform… | No-fee public RDF distribution with platform name and acquisition dat… |
| `WD` | 5,634 | CLEARED | CLEARED | None required by CC0; citation retained for provenance | No-fee public RDF distribution of structured-data-derived records |

## 4. Terms evidence

- Saved `terms_evidence.json` SHA-256: `fd0b629aaa44be1f5f2339b17b1950cdca22efc0b739b8a77a46532b4de30f70`.
- 2026-12-07 recheck SHA-256: `0c9a630cc47f16c36d39f8aa142c409e0226cd6ef067db31f12b44319d865df1`.
- All five re-fetched official terms pages returned HTTP 200 and matched the saved hash: **YES**.

| Page | Status | Bytes | Hash matches saved evidence |
|---|---:|---:|---|
| `HK_DATAGOV_TERMS` | 200 | 39948 | YES |
| `HK_DATAGOV_FAQ` | 200 | 38219 | YES |
| `HK_CSDI_TNC` | 200 | 21273 | YES |
| `MO_USECLAUSE` | 200 | 4709 | YES |
| `WIKIDATA_COPYRIGHT` | 200 | 103717 | YES |

The Macao `openType=0` fields in `terms_evidence.json` are recorded as an API openness classification. They are **not** used as a legal licence assertion. The Macao UseClause page and dataset-specific attribution requirements remain the governing evidence.

## 5. Licence wording required in manuscript and release metadata

- DATA.GOV.HK: no-fee browsing/downloading/distribution/reproduction with source identification, Government/IP acknowledgement and proper attribution; FAQ excludes resale of raw downloads.
- CSDI: no-fee public use with identification of the Government and CSDI Portal; raw-download resale is not authorised by the reviewed terms.
- Macao Open Data: source-platform citation and acquisition date required; `openType` alone is not a licence.
- Wikidata: structured data in the main, Property, Lexeme and EntitySchema namespaces is CC0 under the reviewed copyright page and revision identifier.
- No unified dataset licence is asserted. Reuse is governed per source family and per source record through PROV-O.

## 6. Corrected numeric relationships

- 28,122 canonical entities = 28,122 source records = 28,122 rights statuses.
- 22,488 attribution-conditioned + 5,634 CC0 = 28,122.
- 19,216 DATA.GOV.HK + 1,251 CSDI + 2,021 Macao + 5,634 Wikidata = 28,122.

Status: **rights statistics reconciled; legal publication decision remains external and non-fabricated.**
