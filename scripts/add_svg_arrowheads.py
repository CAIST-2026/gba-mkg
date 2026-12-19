#!/usr/bin/env python3
"""Draw explicit triangular arrowheads in SVG paths.

The local SVG-to-PDF/PNG conversion backend ignores SVG marker elements and
CSS/attribute marker-end. This post-processor adds geometry-only polygons so
arrowheads survive conversion in every renderer. It is idempotent.
"""
from __future__ import annotations

import math
import re
from pathlib import Path

FIGURES = Path("/Users/syx/Desktop/scientific data/GBA-MKG_submission_prep/round4_1_revision/figures")
FILES = ["Figure_1_Final.svg", "Figure_2_Final.svg", "Figure_3_Final.svg"]
NUM = re.compile(r"-?\d+(?:\.\d+)?")


def triangle_points(d: str, length: float = 11.0, half_width: float = 5.0) -> str:
    nums = [float(x) for x in NUM.findall(d)]
    if len(nums) < 8:
        raise ValueError(f"expected cubic path coordinates, got {d}")
    x0, y0, x1, y1, x2, y2, x3, y3 = nums[:8]
    dx, dy = x3 - x2, y3 - y2
    norm = math.hypot(dx, dy)
    if norm == 0:
        dx, dy = x3 - x0, y3 - y0
        norm = math.hypot(dx, dy) or 1.0
    ux, uy = dx / norm, dy / norm
    px, py = -uy, ux
    bx, by = x3 - ux * length, y3 - uy * length
    p1 = (bx + px * half_width, by + py * half_width)
    p2 = (bx - px * half_width, by - py * half_width)
    return f"{x3:.1f},{y3:.1f} {p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"


def main() -> None:
    for name in FILES:
        path = FIGURES / name
        lines = path.read_text(encoding="utf-8").splitlines()
        out: list[str] = []
        added = 0
        for line in lines:
            if 'class="arrow"' in line and "data-arrowhead" not in line:
                d_match = re.search(r'\bd="([^"]+)"', line)
                if not d_match:
                    out.append(line)
                    continue
                # Remove marker-based arrows; geometry-only polygons are authoritative.
                clean = re.sub(r'\s*marker-end="url\(#a\)"', "", line)
                clean = re.sub(r'\s*data-arrowhead="[^"]*"', "", clean)
                clean = clean.replace("/>", ' data-arrowhead="geometry"/>')
                out.append(clean)
                points = triangle_points(d_match.group(1))
                out.append(f'  <polygon points="{points}" fill="#475569" data-generated-arrowhead="1"/>')
                added += 1
            else:
                out.append(line)
        text = "\n".join(out) + "\n"
        text = text.replace("marker-end:url(#a)", "")
        path.write_text(text, encoding="utf-8")
        print(f"{name}: added {added} arrowheads")


if __name__ == "__main__":
    main()
