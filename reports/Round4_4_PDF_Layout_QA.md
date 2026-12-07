# Round 4.4 — PDF Layout QA

**Manuscript:** `Scientific_Data_Round4_4_Final_Manuscript.pdf`  
**Source:** `Scientific_Data_Round4_4_Final_Manuscript.tex`  
**Compilation:** `pdflatex → bibtex → pdflatex → pdflatex`; no undefined references or citations in the final log.  
**Render check:** all 14 pages rendered at 150 dpi to `qa/final_pages/`.

## Result

**PASS.** The manuscript remains 14 pages. No text overflow, table/figure collision, orphan heading or single-reference last page was observed.

## Focused checks

- Page 12 contains both `Data Availability` and `Code Availability`. The revised Release/checksum scope paragraph and the private-repository/Zenodo-pending boundary are fully visible.
- Page 13 begins with `Author Contributions` and contains all author declarations plus References [1]–[6].
- Page 14 contains References [7]–[12]. It is not a single stranded reference.
- Throughout the manuscript, no `TODO` marker, broken URL or unexplained placeholder DOI was found.

## DOCX verification

The HTML-to-DOCX converter again reports the known false positive for `Vrandečić,D.&Krö`. Direct editor-based verification confirms that the new `versioned v1.0.0 Release` wording and the full Wikidata reference are present in the DOCX.

```text
PDF LAYOUT QA: PASS
PAGES: 14
DATA/CODE AVAILABILITY: page 12
REFERENCES: [1]–[12] complete
```
