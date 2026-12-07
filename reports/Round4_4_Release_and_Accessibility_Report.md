# Round 4.4 — Release and Accessibility Report

**Repository:** `https://github.com/CAIST-2026/gba-mkg`  
**Audited commit:** `d38e3055430b2482cfad87f91b161bfa6fd4e2ba`  
**Status:** `BLOCKED — PRIVATE REPOSITORY, NO RELEASE, NO DOI, NO REVIEWER ACCESS`

## 4.1 Actual repository visibility

Visibility was checked through the GitHub API, not inferred from the URL.

- Authenticated repository record: `private = true`.
- Unauthenticated `GET /repos/CAIST-2026/gba-mkg`: HTTP `404`.
- Anonymous repository browse/download: **not available**.
- GitHub account, personal identification or permission would be required for a reviewer to obtain the release.

Because the repository is private, the manuscript must not describe the dataset or code as publicly downloadable.

## 4.2 GitHub Release

Actual API state:

- Tags: `[]`.
- Releases: `0`.
- No draft, prerelease or published release exists.

No Release or tag was created during this audit. Creating one would expose a version whose manuscript and report files have not yet been pushed: the current remote HEAD is `d38e305...`, and the remote manuscript files are still named `Scientific_Data_Round4_1_Final_Manuscript.*`.

### Prepared release artifacts

| Artifact | Contents | Status |
|---|---|---|
| `proposed_release_manifest_v1.0.0.csv` | 103 files: 101 checksum-controlled release files plus `Release_Manifest.csv` and `SHA256SUMS.txt` | prepared; included in v1.0.0 |
| `Proposed_Release_Notes_v1.0.0.md` | Version description, contents, rights notice, checksum command, limitations | prepared, not published |
| `Zenodo_Deposition_Checklist.md` | Preconditions, rights compatibility, required user actions, post-deposition checks | prepared, not executed |

### Exact release procedure (to be executed only after authorization)

1. Push the final Round 4.4 manuscript, reports and any updated manifests to `main` in the existing repository.
2. Confirm `git rev-parse HEAD` and the GitHub API report the same final commit.
3. Re-run checksum verification from a fresh clone.
4. Confirm the source-specific rights table and code licence status.
5. Create tag `v1.0.0` at the approved commit.
6. Create a GitHub Release from `v1.0.0` using `Proposed_Release_Notes_v1.0.0.md`.
7. Verify anonymous download without a GitHub account.
8. Only then initiate Zenodo archiving.

This procedure preserves one GitHub repository for both Data and Code. It does not create a separate Data or Code repository.

## 4.3 Zenodo DOI strategy

A Zenodo search for `GBA-MKG` / `gba-mkg` returned no matching project record. No DOI exists in the project files or manuscript.

The intended architecture remains:

```text
One GitHub repository
  → one versioned GitHub Release
    → one Zenodo archival copy with a version DOI
```

This does not violate the single-repository constraint.

### Rights compatibility

The source-level rights table supports no-fee public repository deposit of transformed RDF for all 18 contributing sources under attribution and non-resale conditions where applicable. It does not support a blanket CC0 claim for the mixed-source dataset. It also does not supply a code licence.

Therefore, before Zenodo deposition:

- the code licence must be chosen by the authors;
- the released file set must be rechecked against the rights table;
- the Zenodo record must cite the same version and commit as the manuscript;
- the DOI must be verified to resolve before it is written into the paper.

No DOI was invented or inserted.

## 4.4 Anonymous reviewer access

Anonymous access is **not available**. Evidence:

- repository visibility is private;
- unauthenticated API probe returned HTTP 404;
- no Release exists;
- no reviewer-specific public link or token-free archive exists.

A secure anonymous review mechanism can be implemented either by making the approved Release public, or by depositing the Release in Zenodo and providing the private-reviewer link/version DOI, provided that source-specific rights and the code licence are satisfied. Neither mechanism has been executed.

## Required user actions

1. Approve the final Round 4.4 snapshot.
2. Choose and add a code licence.
3. Authorize pushing the final files to the existing repository.
4. Approve `v1.0.0` as the first release version.
5. Authorize creation of the GitHub Release.
6. Authorize Zenodo archiving and supply/confirm Zenodo access.
7. Return the final DOI and public/reviewer URL for manuscript update.

## Status

```text
RELEASE STATUS: BLOCKED
GITHUB RELEASE: NOT CREATED
TAG: NONE
DOI: NONE
ZENODO DEPOSITION: NONE
ANONYMOUS REVIEWER ACCESS: NOT AVAILABLE
REPOSITORY IDENTITY: UNCHANGED — SINGLE REPOSITORY
```
