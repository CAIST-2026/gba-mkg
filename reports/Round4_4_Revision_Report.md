# Round 4.4 — Revision Report

## Authoritative baseline

`Scientific_Data_Round4_3_Final_Manuscript_副本.pdf` on the Desktop had SHA-256 `9a152c4c18b3e81ce4daf9d9b6a2b4d800f539e9d1dd90f2bdb2190460a9a550`, identical to the Round 4.3 workspace PDF. The corresponding editable LaTeX source was used; the PDF was not reconstructed from scratch.

## Changes made

1. **Abstract**
   - Replaced the statement that no Release existed with a statement that one GitHub repository now carries a versioned `v1.0.0` Release.
   - Kept DOI, reviewer access, code licence and author declarations externally blocked until actually completed.

2. **Background & Summary**
   - Removed the outdated claim that the repository itself was blocked; retained the real external blockers.

3. **Data Availability**
   - Clarified that Data and Code remain in the same repository.
   - Stated that the repository remains private and that GitHub Release alone is not anonymous public download.
   - Added the audited checksum-scope explanation: 90 checksum-controlled files; the manifest and checksum files themselves are unchecksummed; 58 and 82 are historical package scopes.
   - Kept DOI and reviewer access BLOCKED pending Zenodo deposition.

4. **Code Availability**
   - Stated that code is included in the same `v1.0.0` Release and that no separate Data or Code repository was created.
   - Preserved the unresolved code-licence and raw-source-to-RDF reproduction boundaries.

## Evidence basis

All changes are traceable to the Round 4.4 repository, release and data-integrity audits:

- `Round4_4_Repository_Audit.md`
- `Round4_4_Release_and_Accessibility_Report.md`
- `Round4_4_Data_Integrity_and_Checksum_Reconciliation_Report.md`
- `Round4_4_PDF_Layout_QA.md`

No statistics were changed to improve the paper's appearance; all core statistics were independently recomputed and matched.

## Output files

- `Scientific_Data_Round4_4_Final_Manuscript.tex`
- `Scientific_Data_Round4_4_Final_Manuscript.pdf`
- `Scientific_Data_Round4_4_Final_Manuscript.docx`
- `Scientific_Data_Round4_4_Final_Manuscript.formatted.html`
