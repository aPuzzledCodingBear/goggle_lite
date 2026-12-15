#!/usr/bin/env python3
"""Export an open OL23 test shell with a stepped tail relief."""

import argparse
from itertools import product
from pathlib import Path

from trial_envelope import (
    BODY_THICKNESS,
    BODY_WIDTH,
    EDGE_LENGTH,
    TAIL_WIDTH,
    TOTAL_THICKNESS,
    render_stl,
)


FIT_CLEARANCE = 0.5
WALL = 1.8
LENS_SETBACK = 1.0
TAIL_START_ALLOWANCE = 1.2

# Corner numbers use ix + 2 * iy + 4 * iz. Each face runs counterclockwise
# from outside the cell and is exported only if no solid cell borders it.
FACES = (
    ((-1, 0, 0), (0, 4, 6, 2)),
    ((1, 0, 0), (1, 3, 7, 5)),
    ((0, -1, 0), (0, 1, 5, 4)),
    ((0, 1, 0), (2, 6, 7, 3)),
    ((0, 0, -1), (0, 2, 3, 1)),
    ((0, 0, 1), (4, 5, 7, 6)),
)


def triangles():
    x_planes = (
        LENS_SETBACK, BODY_WIDTH + FIT_CLEARANCE, TAIL_WIDTH + FIT_CLEARANCE,
        TAIL_WIDTH + FIT_CLEARANCE + WALL,
    )
    y_planes = (
        -FIT_CLEARANCE - WALL, -FIT_CLEARANCE, EDGE_LENGTH + FIT_CLEARANCE,
        EDGE_LENGTH + FIT_CLEARANCE + WALL,
    )
    z_planes = (0, BODY_THICKNESS - TAIL_START_ALLOWANCE, TOTAL_THICKNESS)
    solid = {
        (i, j, k)
        for i, j, k in product(range(3), range(3), range(2))
        if j != 1 or i >= 1 + k
    }
    for i, j, k in sorted(solid):
        corners = [
            (x_planes[i + dx], y_planes[j + dy], z_planes[k + dz])
            for dz, dy, dx in product(range(2), repeat=3)
        ]
        for (dx, dy, dz), (a, b, c, d) in FACES:
            if (i + dx, j + dy, k + dz) not in solid:
                yield corners[a], corners[b], corners[c]
                yield corners[a], corners[c], corners[d]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="path to the STL file")
    output = parser.parse_args().output
    output.write_text(render_stl(triangles(), "ol23_trial_shell_mm"), encoding="ascii")
