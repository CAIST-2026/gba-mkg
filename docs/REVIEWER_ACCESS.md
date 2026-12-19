# Reviewer access status

**Status: anonymous access available for the public repository; no token, private link or login is required.**

Verified on 2026-12-19 from an unauthenticated session:

| Target | Result |
|---|---|
| Repository page `https://github.com/CAIST-2026/gba-mkg` | HTTP 200 |
| GitHub API `GET /repos/CAIST-2026/gba-mkg` | HTTP 200, `private: false`, `visibility: public` |

Reviewer instructions:

```bash
git clone https://github.com/CAIST-2026/gba-mkg.git
cd gba-mkg
shasum -a 256 -c SHA256SUMS.txt
```

The repository holds a single data release on its default branch. A persistent DOI has not yet been assigned;
the manuscript states that the DOI is pending. No reviewer URL, token or expiry date is invented here.
