#!/usr/bin/env python3
"""Regenerate Release_Manifest.csv and SHA256SUMS.txt for the GBA-MKG release tree.

Rules
-----
* Scope: every regular file in the repository tree except `.git/`, `.DS_Store`,
  `Release_Manifest.csv` and `SHA256SUMS.txt` (the two manifest files are not
  self-checksummed).
* Algorithm: SHA-256 over the raw file bytes.
* Paths are POSIX-style, relative to the repository root and sorted.
* `Release_Manifest.csv` columns: path,bytes,sha256
* `SHA256SUMS.txt` lines: "<sha256>  <path>" (two spaces, compatible with `shasum -a 256 -c`
  and `sha256sum -c`).

Usage:
    python3 scripts/round4_5_1/build_release_manifests.py [--check]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "Release_Manifest.csv"
CHECKSUMS = ROOT / "SHA256SUMS.txt"
EXCLUDED_NAMES = {"Release_Manifest.csv", "SHA256SUMS.txt"}
EXCLUDED_DIRS = {".git"}
EXCLUDED_FILES = {".DS_Store"}


def iter_files(root: Path) -> list[Path]:
    out = []
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(root)
        if any(part in EXCLUDED_DIRS for part in rel.parts):
            continue
        if p.name in EXCLUDED_FILES:
            continue
        if str(rel) in EXCLUDED_NAMES:
            continue
        out.append(rel)
    return sorted(out, key=lambda r: r.as_posix())


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build(check_only: bool = False) -> tuple[int, list[str]]:
    rels = iter_files(ROOT)
    rows = []
    for rel in rels:
        p = ROOT / rel
        rows.append((rel.as_posix(), p.stat().st_size, sha256(p)))

    manifest_buf = io.StringIO()
    w = csv.writer(manifest_buf, lineterminator="\n")
    w.writerow(["path", "bytes", "sha256"])
    for path, size, digest in rows:
        w.writerow([path, size, digest])
    manifest_text = manifest_buf.getvalue()
    checksums_text = "".join(f"{digest}  {path}\n" for path, _, digest in rows)

    problems: list[str] = []
    if MANIFEST.exists() and MANIFEST.read_text(encoding="utf-8") != manifest_text:
        problems.append("Release_Manifest.csv differs from the tree")
    if CHECKSUMS.exists() and CHECKSUMS.read_text(encoding="utf-8") != checksums_text:
        problems.append("SHA256SUMS.txt differs from the tree")

    if not check_only:
        MANIFEST.write_text(manifest_text, encoding="utf-8")
        CHECKSUMS.write_text(checksums_text, encoding="utf-8")
    return len(rows), problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="only verify that both manifests match the tree")
    args = ap.parse_args()
    n, problems = build(check_only=args.check)
    if args.check:
        if problems:
            for p in problems:
                print("FAIL:", p)
            return 1
        print(f"MANIFESTS_MATCH_TREE files={n}")
        return 0
    print(f"wrote {MANIFEST.name} and {CHECKSUMS.name}: {n} checksum-controlled files (+2 manifests = {n + 2} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
