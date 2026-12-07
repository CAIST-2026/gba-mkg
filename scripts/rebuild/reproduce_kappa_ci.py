#!/usr/bin/env python3
"""Standalone reproduction of the A/B Cohen's kappa percentile bootstrap CI.

Usage:
    python3 scripts/reproduce_kappa_ci.py

Reads the packaged final pair-label table and recomputes the 95% CI reported
in the manuscript. No third-party packages are required.
"""
from __future__ import annotations

import csv
import json
import random
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAIRS_CSV = ROOT.parent / "submission_data_package_20261206" / "final_pair_labels_240.csv"
OUT = ROOT / "reports" / "kappa_ci_reproduction.json"

LABELS = ("MATCH", "NON_MATCH", "RELATED", "UNCERTAIN")
SEED = 20261206
NBOOT = 5000
ALPHA = 0.05


def kappa(pairs: list[tuple[str, str]]) -> float:
    n = len(pairs)
    ca = Counter(a for a, _ in pairs)
    cb = Counter(b for _, b in pairs)
    po = sum(a == b for a, b in pairs) / n
    pe = sum((ca[x] / n) * (cb[x] / n) for x in set(ca) | set(cb))
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def main() -> None:
    with PAIRS_CSV.open("r", encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    pairs = [(r["model_a_label"], r["model_b_label"]) for r in rows]
    if len(pairs) != 240:
        raise SystemExit(f"expected 240 pairs, got {len(pairs)}")
    unknown = sorted({x for p in pairs for x in p} - set(LABELS))
    if unknown:
        raise SystemExit(f"unexpected labels: {unknown}")

    point = kappa(pairs)
    rng = random.Random(SEED)
    n = len(pairs)
    values = []
    for _ in range(NBOOT):
        sample = [pairs[rng.randrange(n)] for _ in range(n)]
        values.append(kappa(sample))
    values.sort()
    lo_idx = int((ALPHA / 2) * NBOOT)
    hi_idx = int((1 - ALPHA / 2) * NBOOT) - 1
    result = {
        "input": str(PAIRS_CSV.relative_to(ROOT.parent)),
        "n_pairs": n,
        "labels": list(LABELS),
        "point_estimate_kappa": point,
        "resamples": NBOOT,
        "random_seed": SEED,
        "random_generator": "Python random.Random (Mersenne Twister)",
        "resampling": "non-parametric paired bootstrap; sample 240 pairs with replacement per replicate",
        "confidence_interval_method": f"percentile; sorted bootstrap values at indices {lo_idx} and {hi_idx} (0-based)",
        "ci95_lower": values[lo_idx],
        "ci95_upper": values[hi_idx],
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
