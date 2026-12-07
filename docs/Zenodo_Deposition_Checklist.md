# Zenodo Deposition Checklist — GBA-MKG v1.0.0

**Status: PREPARED, NOT EXECUTED**

No Zenodo deposition or DOI has been created. A web search of Zenodo for `GBA-MKG` / `gba-mkg` returned no matching project record. This checklist prepares the intended GitHub → Zenodo archiving path without claiming that it is complete.

## Intended architecture

```text
One GitHub repository (CAIST-2026/gba-mkg)
    → one versioned GitHub Release (proposed v1.0.0)
        → one Zenodo archival copy with a version DOI
```

This does not create a second GitHub repository.

## Preconditions — all must be true before deposition

| # | Condition | Current state |
|---:|---|---|
| 1 | Final Round 4.4 manuscript and reports pushed to `main` | NOT DONE; remote HEAD is `d38e305...` and remote manuscript is Round 4.1 |
| 2 | Authors approve version `v1.0.0` | PENDING |
| 3 | Git tag `v1.0.0` created at the approved commit | NOT DONE; tags `[]` |
| 4 | GitHub Release created from that tag | NOT DONE; releases `0` |
| 5 | Anonymous download verified without GitHub login | NOT AVAILABLE; repository is private |
| 6 | Code licence selected and root licence file added | NOT DONE |
| 7 | Source-specific redistribution conditions reviewed for every included file | DONE for 18 data sources; code licence remains unresolved |
| 8 | Release scope matches `proposed_release_manifest_v1.0.0.csv` | PREPARED; must be revalidated after final push |
| 9 | Checksums verified after final push | TO BE REPEATED |
| 10 | Zenodo account authorization available | NOT VERIFIED |

## Rights compatibility summary

- 18 contributing sources; 28,122 records.
- 22,488 records from sources cleared with attribution conditions; 5,634 from Wikidata structured data under CC0-1.0.
- DATA.GOV.HK: no-fee distribution permitted with source/IP attribution; FAQ excludes resale.
- CSDI: no-fee distribution permitted with Government and CSDI Portal attribution.
- Macao Open Data Platform: dissemination permitted with platform name and acquisition-date attribution.
- No blanket CC0 or SPDX licence is asserted for the mixed-source dataset.
- Code licence is unresolved and must be supplied by the authors.

## Required user actions

1. Confirm the final manuscript and repository snapshot.
2. Supply or approve the code licence.
3. Authorize pushing Round 4.4 final files to the existing repository.
4. Approve `v1.0.0` as the first release version.
5. Create or authorize the GitHub tag and Release.
6. Make the release publicly downloadable or provide a journal-approved reviewer access mechanism.
7. Authorize Zenodo GitHub-release archiving.
8. Confirm the resulting DOI resolves to the correct version.
9. Return the DOI and release URL so the manuscript can be updated.

## Post-deposition verification

Once a DOI is available:

```bash
curl -L -I <DOI URL>
```

Check that:

- the DOI resolves to the GBA-MKG v1.0.0 record;
- the archived version matches the manuscript's cited commit;
- Zenodo metadata cites the same repository and version;
- the archived file count and checksums match the release manifest;
- the manuscript Abstract, Data Availability and Code Availability are updated with the real DOI and access URL.

No placeholder DOI may be written into the manuscript.
