# Zenodo Deposition Checklist — GBA-MKG

**Status: PREPARED, NOT EXECUTED — no DOI exists.**

No Zenodo record or DOI has been created for GBA-MKG. Nothing in this repository or manuscript claims otherwise.
This checklist prepares the intended GitHub → Zenodo archiving path for the released snapshot.

## Intended architecture

```text
One GitHub repository (CAIST-2026/gba-mkg)
    → one archived snapshot of the default branch
        → one Zenodo archival copy with a persistent DOI
```

This does not create a second GitHub repository.

## Preconditions — all must be true before deposition

| # | Condition | State on 2026-12-19 |
|---:|---|---|
| 1 | Release verified from a fresh clone | DONE — checksum and manifest verification passed |
| 2 | Release pushed to `main` | TO DO — requires a GitHub token with write access |
| 3 | Anonymous archive download verified after publication | TO BE REPEATED after step 2 |
| 4 | Code licence selected and root `LICENSE` added | NOT DONE — author decision required; do not default to MIT/Apache/CC0 |
| 5 | Source-specific redistribution conditions reviewed for all 19 data sources | DONE (dated source-terms review; no blanket licence) |
| 6 | Release scope matches `Release_Manifest.csv` | DONE |
| 7 | Checksums verified after publication | TO BE REPEATED |
| 8 | Zenodo account authorization available | NOT VERIFIED — requires the corresponding author |

## Rights compatibility summary

- 19 contributing sources; 29,382 records.
- 23,748 records from sources cleared with attribution conditions; 5,634 from Wikidata structured data under CC0-1.0.
- DATA.GOV.HK: no-fee distribution permitted with source/IP attribution; FAQ excludes resale.
- CSDI: no-fee distribution permitted with Government and CSDI Portal attribution.
- Macao Open Data Platform: dissemination permitted with platform name and acquisition-date attribution.
- Shenzhen Government Data Open Platform: derived records released with attribution; transfer of acquired data
  resources prohibited, so the raw CSV is not redistributed.
- No blanket CC0 or SPDX licence is asserted for the mixed-source dataset.
- No code licence has been designated; Zenodo metadata therefore records the licence as `Other` with a rights description, not a Creative Commons licence.

## Required author actions (in order)

1. Supply a GitHub token with `Contents: write` (or push from a machine where the account is authenticated) and push `main`.
2. Re-run the anonymous archive download check on the published repository; run `shasum -a 256 -c SHA256SUMS.txt` on a fresh clone.
3. Choose a code licence, add a root `LICENSE` file, and state the licence in the manuscript's Code Availability section.
4. Enable the Zenodo GitHub integration for `CAIST-2026/gba-mkg` (or deposit the archive manually) and publish the record.
5. Confirm the resulting DOI resolves to the archived snapshot and that the archived file count matches `Release_Manifest.csv`.
6. Insert the real DOI into the manuscript (Data Availability) and `CITATION.cff`, then regenerate the PDF/DOCX and the integrity manifests.

## Post-deposition verification

Once a DOI is available:

```bash
curl -L -I <DOI URL>
```

Check that:

- the DOI resolves to the GBA-MKG record;
- the archived snapshot matches the released files cited in the manuscript;
- Zenodo metadata cites the same repository;
- the archived file count and checksums match `Release_Manifest.csv`;
- the manuscript Data Availability and Code Availability sections are updated with the real DOI and licence.

No placeholder DOI may be written into the manuscript.
