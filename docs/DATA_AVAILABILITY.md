# Data availability status

GBA-MKG is stored in one public GitHub repository shared by data and code.

- Repository: `https://github.com/CAIST-2026/gba-mkg` (public; verified anonymously on 2026-12-19)
- Release: one data release containing all data, provenance, rights and validation files (the manuscript is not redistributed in the repository)
- DOI: **not yet assigned** — Zenodo deposition pending (see `docs/Zenodo_Deposition_Checklist.md`)
- Prepared date: 2026-12-19

## What is verified, and what is still pending

Verified without authentication:

- the repository page and API return HTTP 200 (visibility `public`);
- the released tree passes a fresh local checksum verification: every entry in `SHA256SUMS.txt` matches.

Still pending (external action required before submission):

- no Zenodo record or DOI exists; no DOI has been invented;
- the repository has no code licence (GitHub API `license: null`); the authors must choose one.

Scientific Data requires reviewer-accessible data at submission and a persistent public deposit for publication.
The release satisfies the internal checksum and consistency requirements; the DOI and code-licence items remain
open until the corresponding author completes them.

## Contents

The release contains source-cleared data: four language RDF graphs, two alignment graphs, the PROV-O
provenance graph, ontology, SHACL shapes, SPARQL queries, the 240-pair annotation table with explicit curation
fields, 76 recorded single-reviewer decisions, Model C v2 outputs, rights evidence, validation records and
rebuild scripts. Source downloads are not bundled wholesale; collection metadata, source URLs and artifact
hashes are retained instead. The acquired Shenzhen CSV is not redistributed; only derived records are released.
