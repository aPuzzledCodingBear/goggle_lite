#!/usr/bin/env python3
"""Export a stepped, full-scale OL23 envelope block for bench fit trials."""

import argparse
from math import sqrt
from pathlib import Path


# Coordinates in mm: x points away from the mirror, y runs along its edge,
# and z runs from the housing end opposite the FPC toward the FPC exit.
EDGE_LENGTH = 15.0
BODY_WIDTH = 7.0
TAIL_WIDTH = 10.0
BODY_THICKNESS = 13.2
TOTAL_THICKNESS = 24.0


def triangles():
    profile = [
        (0, 0), (BODY_WIDTH, 0),
        (BODY_WIDTH, BODY_THICKNESS), (TAIL_WIDTH, BODY_THICKNESS),
        (TAIL_WIDTH, TOTAL_THICKNESS), (0, TOTAL_THICKNESS),
        (0, BODY_THICKNESS),
    ]
    front = [(x, 0, z) for x, z in profile]
    back = [(x, EDGE_LENGTH, z) for x, z in profile]
    for a, b, c in [(0, 1, 2), (0, 2, 6), (6, 2, 5), (2, 3, 4), (2, 4, 5)]:
        yield front[a], front[b], front[c]
        yield back[c], back[b], back[a]
    for a in range(len(profile)):
        b = (a + 1) % len(profile)
        yield front[a], back[a], back[b]
        yield front[a], back[b], front[b]


def unit_normal(a, b, c):
    ux, uy, uz = [end - start for start, end in zip(a, b)]
    vx, vy, vz = [end - start for start, end in zip(a, c)]
    normal = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    magnitude = sqrt(sum(component**2 for component in normal))
    return tuple(component / magnitude for component in normal)


def render_stl(faces, name):
    lines = [f"solid {name}"]
    for a, b, c in faces:
        normal = " ".join(f"{component:g}" for component in unit_normal(a, b, c))
        lines.extend((f"  facet normal {normal}", "    outer loop"))
        for vertex in (a, b, c):
            point = " ".join(f"{coordinate:g}" for coordinate in vertex)
            lines.append(f"      vertex {point}")
        lines.extend(("    endloop", "  endfacet"))
    lines.append(f"endsolid {name}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="path to the STL file")
    path = parser.parse_args().output
    path.write_text(render_stl(triangles(), "ol23_trial_envelope_mm"), encoding="ascii")
