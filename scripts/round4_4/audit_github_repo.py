#!/usr/bin/env python3
"""Round 4.4 repository audit: local Git state plus authenticated GitHub API state."""

from __future__ import annotations

import json
import subprocess
import sys
import urllib.error
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path("/Users/syx/Desktop/scientific data/GBA-MKG_submission_prep/round4_4_revision")
RELEASE = Path("/Users/syx/Desktop/scientific data/GBA-MKG_submission_prep/round4_1_revision/RELEASE_FINAL")
OWNER_REPO = "CAIST-2026/gba-mkg"
AUDITED_SHA = "d38e3055430b2482cfad87f91b161bfa6fd4e2ba"
API = "https://api.github.com"


def git(*args: str) -> str:
    proc = subprocess.run(
        ["git", "-C", str(RELEASE), *args],
        text=True, capture_output=True, check=True,
    )
    return proc.stdout.strip()


def github_token() -> str:
    proc = subprocess.run(
        ["git", "credential", "fill"],
        input="protocol=https\nhost=github.com\n\n",
        text=True, capture_output=True, check=True,
    )
    for line in proc.stdout.splitlines():
        if line.startswith("password="):
            return line.split("=", 1)[1]
    raise RuntimeError("No cached GitHub credential found")


def api_get(path: str, token: str | None = None, timeout: int = 30):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "gba-mkg-round4-4-audit",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(API + path, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.load(resp)
    except urllib.error.HTTPError as exc:
        return exc.code, {"message": exc.reason}


def classify(path: str) -> str:
    p = path.lower()
    if p.startswith(("validation/", "environment/")) or p in {"sha256sums.txt", "data/final_consistency.json"}:
        return "Validation and Reproducibility Evidence"
    if p.startswith("scripts/") or p.endswith((".py", ".sh")):
        return "Code"
    if p.startswith(("rdf/", "data/", "rights/", "provenance/", "ontology/", "queries/")):
        return "Data"
    if p.startswith(("docs/", "manuscript/", "reports/", "figures/")) or p in {
        "readme.md", "citation.cff", "release_manifest.csv"
    }:
        return "Documentation"
    return "Other"


def main() -> None:
    token = github_token()
    status_repo, repo = api_get(f"/repos/{OWNER_REPO}", token)
    if status_repo != 200:
        raise RuntimeError(f"Authenticated repo lookup failed: HTTP {status_repo}")
    status_pub, _ = api_get(f"/repos/{OWNER_REPO}")
    status_commit, commit = api_get(f"/repos/{OWNER_REPO}/commits/main", token)
    status_hist, hist = api_get(f"/repos/{OWNER_REPO}/commits/{AUDITED_SHA}", token)
    status_tree, tree = api_get(f"/repos/{OWNER_REPO}/git/trees/main?recursive=1", token)
    status_tags, tags = api_get(f"/repos/{OWNER_REPO}/tags", token)
    status_rel, releases = api_get(f"/repos/{OWNER_REPO}/releases", token)
    if any(s != 200 for s in (status_commit, status_hist, status_tree, status_tags, status_rel)):
        raise RuntimeError(
            f"API failure: commit={status_commit} historical={status_hist} "
            f"tree={status_tree} tags={status_tags} releases={status_rel}"
        )

    paths = sorted(e["path"] for e in tree.get("tree", []) if e.get("type") == "blob")
    remote_set = set(paths)
    groups: dict[str, list[str]] = defaultdict(list)
    for p in paths:
        groups[classify(p)].append(p)

    local_files = sorted(
        str(p.relative_to(RELEASE))
        for p in RELEASE.rglob("*")
        if p.is_file() and ".git" not in p.parts and p.name != ".DS_Store"
    )
    local_set = set(local_files)

    status_lines = git("status", "--porcelain=v1").splitlines()
    meaningful_status = [line for line in status_lines if ".DS_Store" not in line]

    expected = {
        "README.md", "CITATION.cff", "Release_Manifest.csv", "SHA256SUMS.txt",
        "docs/DATA_DICTIONARY.md", "docs/LICENSE_NOTICE.md",
        "rdf/gba_entity_provenance.ttl", "data/final_pair_labels_240_round2.csv",
        "data/human_review_answers_76_single_reviewer.csv",
        "data/model_c_adjudication_76_v2.csv", "environment/requirements.lock.txt",
        "validation/gba_round2_shapes.ttl",
    }
    expected_status = {p: p in remote_set for p in sorted(expected)}

    audit = {
        "methods": [
            "git -C <RELEASE_FINAL> rev-parse --show-toplevel / branch --show-current / rev-parse HEAD / status --porcelain=v1",
            "git credential fill (token used only in Authorization header; never written to disk or report)",
            "GET /repos/CAIST-2026/gba-mkg with and without authentication",
            "GET /repos/CAIST-2026/gba-mkg/commits/main",
            f"GET /repos/CAIST-2026/gba-mkg/commits/{AUDITED_SHA}",
            "GET /repos/CAIST-2026/gba-mkg/git/trees/main?recursive=1",
            "GET /repos/CAIST-2026/gba-mkg/tags",
            "GET /repos/CAIST-2026/gba-mkg/releases",
        ],
        "local_git": {
            "root": str(RELEASE),
            "branch": git("branch", "--show-current"),
            "head": git("rev-parse", "HEAD"),
            "remote": git("remote", "get-url", "origin"),
            "status_lines_all": status_lines,
            "status_lines_excluding_DS_Store": meaningful_status,
        },
        "repository": {
            "url": repo.get("html_url"),
            "full_name": repo.get("full_name"),
            "owner": repo.get("owner", {}).get("login"),
            "visibility": "private" if repo.get("private") else "public",
            "unauthenticated_probe_status": status_pub,
            "default_branch": repo.get("default_branch"),
            "current_commit": commit.get("sha"),
            "current_commit_message": commit.get("commit", {}).get("message", "").splitlines()[0],
            "archived": repo.get("archived"),
            "size_kb": repo.get("size"),
        },
        "historical_commit": {
            "sha": AUDITED_SHA,
            "api_status": status_hist,
            "accessible": status_hist == 200,
            "sha_returned": hist.get("sha") if status_hist == 200 else None,
        },
        "versions": {
            "tags": [t.get("name") for t in tags],
            "releases": [
                {
                    "tag_name": r.get("tag_name"),
                    "name": r.get("name"),
                    "draft": r.get("draft"),
                    "prerelease": r.get("prerelease"),
                    "published_at": r.get("published_at"),
                }
                for r in releases
            ],
        },
        "file_counts": {k: len(v) for k, v in groups.items()},
        "all_blob_paths": paths,
        "local_vs_remote": {
            "local_files_including_manifests": len(local_set),
            "remote_blobs": len(remote_set),
            "local_only": sorted(local_set - remote_set),
            "remote_only": sorted(remote_set - local_set),
        },
        "expected_item_status": expected_status,
        "licence_evidence": {
            "root_license_file_present": any(p.lower().startswith("license") for p in paths),
            "license_notice_present": "docs/LICENSE_NOTICE.md" in remote_set,
            "model": "source-specific; no blanket dataset licence",
        },
    }

    (ROOT / "data").mkdir(parents=True, exist_ok=True)
    (ROOT / "data" / "github_repository_audit.json").write_text(
        json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    md = [
        "# Round 4.4 — Repository Audit",
        "",
        "## Execution methods",
        "",
    ]
    md += [f"- `{m}`" for m in audit["methods"]]
    md += [
        "",
        "## Local Git state",
        "",
        f"- Root: `{audit['local_git']['root']}`",
        f"- Branch: `{audit['local_git']['branch']}`",
        f"- HEAD: `{audit['local_git']['head']}`",
        f"- Remote: `{audit['local_git']['remote']}`",
        f"- Meaningful working-tree changes (excluding .DS_Store): {audit['local_git']['status_lines_excluding_DS_Store'] or 'none'}",
        "",
        "## GitHub repository state",
        "",
        f"- URL: {audit['repository']['url']}",
        f"- Owner/repository: {audit['repository']['full_name']}",
        f"- Visibility: **{audit['repository']['visibility']}**",
        f"- Unauthenticated repository probe: HTTP {audit['repository']['unauthenticated_probe_status']}",
        f"- Default branch: `{audit['repository']['default_branch']}`",
        f"- Current commit: `{audit['repository']['current_commit']}`",
        f"- Commit message: {audit['repository']['current_commit_message']}",
        f"- Audited historical commit `{AUDITED_SHA}`: accessible={audit['historical_commit']['accessible']}, API HTTP {audit['historical_commit']['api_status']}",
        f"- Tags: {audit['versions']['tags'] or 'none'}",
        f"- Releases: {audit['versions']['releases'] or 'none'}",
        "",
        "## File classification",
        "",
        "| Category | Files |",
        "|---|---:|",
    ]
    for k in ("Data", "Code", "Documentation", "Validation and Reproducibility Evidence", "Other"):
        md.append(f"| {k} | {audit['file_counts'].get(k, 0)} |")
    md += [
        "",
        "## Expected manuscript-referenced files",
        "",
        "| Path | Present in repository |",
        "|---|---|",
    ]
    for p, present in audit["expected_item_status"].items():
        md.append(f"| `{p}` | {'yes' if present else 'NO'} |")
    md += [
        "",
        "## Local release vs remote",
        "",
        f"- Local files including manifests: {audit['local_vs_remote']['local_files_including_manifests']}",
        f"- Remote blobs: {audit['local_vs_remote']['remote_blobs']}",
        f"- Local-only: {audit['local_vs_remote']['local_only'] or 'none'}",
        f"- Remote-only: {audit['local_vs_remote']['remote_only'] or 'none'}",
        "",
        "## Licence evidence",
        "",
        f"- Root licence file: {'present' if audit['licence_evidence']['root_license_file_present'] else 'absent'}",
        f"- Source-specific rights notice: {'present' if audit['licence_evidence']['license_notice_present'] else 'absent'}",
        f"- Data licence model: {audit['licence_evidence']['model']}",
        "",
        "## Unresolved issues",
        "",
        "- Repository visibility, DOI, Release/tag, anonymous reviewer access and code licence are reported as observed; no unapproved external action was taken.",
        "- Credentials were read from the local Git credential helper and never written to reports.",
        "",
        "## Complete remote tree",
        "",
        "```text",
    ]
    md.extend(paths)
    md += ["```", ""]
    (ROOT / "Round4_4_Repository_Audit.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps({
        "visibility": audit["repository"]["visibility"],
        "unauthenticated_probe_status": status_pub,
        "head": audit["local_git"]["head"],
        "current_commit": audit["repository"]["current_commit"],
        "historical_commit_accessible": audit["historical_commit"]["accessible"],
        "tags": audit["versions"]["tags"],
        "releases": len(audit["versions"]["releases"]),
        "remote_blobs": len(paths),
        "meaningful_local_changes": len(meaningful_status),
    }, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
