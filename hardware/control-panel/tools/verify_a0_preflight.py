#!/usr/bin/env python3
"""Read back the A0 Gerber rectangles, plated/nonplated drill files and DRC."""

import argparse
from collections import Counter
from decimal import Decimal as D
import json
from pathlib import Path
import re
import shutil
import tempfile

import pcbnew as pcb


SOURCE = Path(__file__).resolve().parents[1] / "prototype-a0"
LAYER_EXTENSIONS = {".gtl", ".gbl", ".gto", ".gbo", ".gts", ".gbs", ".gm1"}
DECIMAL = r"[-+]?\d+(?:\.\d+)?"


def drill_file(path, plated):
    source = path.read_text()
    assert "METRIC" in source and "G90" in source, path
    assert ("TF.FileFunction,Plated,1,2,PTH" if plated else
            "TF.FileFunction,NonPlated,1,2,NPTH") in source, path
    tools = {}
    active = None
    holes = Counter()
    for line in source.splitlines():
        if match := re.fullmatch(rf"T(\d+)C({DECIMAL})", line):
            tools[match[1]] = D(match[2])
        elif match := re.fullmatch(r"T(\d+)", line):
            active = tools[match[1]]
        elif match := re.fullmatch(rf"X({DECIMAL})Y({DECIMAL})", line):
            assert active is not None
            holes[D(match[1]), -D(match[2]), active] += 1
    assert tools and holes and source.rstrip().endswith("M30"), path
    return holes


def gerber_outline(path):
    source = path.read_text()
    assert "TF.FileFunction,Profile,NP" in source and "%FSLAX46Y46*%" in source, path
    entries = re.findall(r"^X(-?\d+)Y(-?\d+)D0([12])\*$", source, re.M)
    assert [kind for _, _, kind in entries] == ["2", "1", "1", "1", "1"], path
    points = [(D(x) / 10**6, -D(y) / 10**6) for x, y, _ in entries]
    assert points[0] == points[-1] and len(set(points[:-1])) == 4, path
    return points[:-1]


def millimeters(internal):
    return D(internal) / 10**6


def readback(root, project, name, dimensions, hole_counts):
    board = pcb.LoadBoard(str(project / f"{name}.kicad_pcb"))
    layers = {file.suffix for file in (root / name).iterdir()}
    assert layers >= LAYER_EXTENSIONS | {".drl"}
    for suffix in LAYER_EXTENSIONS:
        file = next((root / name).glob(f"*{suffix}"))
        text = file.read_text()
        assert "%MOMM*%" in text and "TF.FileFunction" in text and text.rstrip().endswith("M02*")
        assert re.search(r"^X-?\d+Y-?\d+D0[123]\*$", text, re.M), file
    edge, = [item for item in board.GetDrawings() if item.GetLayer() == pcb.Edge_Cuts]
    assert edge.GetShape() == pcb.SHAPE_T_RECT
    x0, y0 = map(millimeters, (edge.GetStart().x, edge.GetStart().y))
    x1, y1 = map(millimeters, (edge.GetEnd().x, edge.GetEnd().y))
    assert (x1 - x0, y1 - y0) == dimensions
    points = gerber_outline(root / name / f"{name}-Edge_Cuts.gm1")
    assert set(points) == {(x0, y0), (x1, y0), (x1, y1), (x0, y1)}

    expected = {True: Counter(), False: Counter()}
    nearest_hole = D("1000")
    for footprint in board.GetFootprints():
        for pad in footprint.Pads():
            x, y = map(millimeters, (pad.GetPosition().x, pad.GetPosition().y))
            diameter, diameter_y = map(millimeters, (pad.GetDrillSize().x, pad.GetDrillSize().y))
            assert diameter == diameter_y > 0
            plated = not pad.IsNPTHWithNoCopper()
            if plated:
                pad_size = millimeters(min(pad.GetSize().x, pad.GetSize().y))
                assert (pad_size - diameter) / 2 >= D(".25")
            expected[plated][x, y, diameter] += 1
            nearest_hole = min(nearest_hole, min(x-x0, x1-x, y-y0, y1-y) - diameter/2)
    assert nearest_hole >= D(".50")
    header, = [footprint for footprint in board.GetFootprints() if footprint.GetReference() == "J1"]
    boss, = [pad for pad in header.Pads() if pad.IsNPTHWithNoCopper()]
    lead_1, = [pad for pad in header.Pads() if pad.GetNumber() == "1"]
    assert (millimeters(boss.GetPosition().x - lead_1.GetPosition().x),
            millimeters(boss.GetPosition().y - lead_1.GetPosition().y)) == (D("-1.5"), D("1.7"))
    assert lead_1.GetNetname() == "/GND"
    for plated, file_suffix in ((True, "PTH"), (False, "NPTH")):
        assert drill_file(root / name / f"{name}-{file_suffix}.drl", plated) == expected[plated]
    assert [sum(expected[key].values()) for key in (True, False)] == list(hole_counts)

    tracks = list(board.GetTracks())
    assert tracks and all(type(track) is pcb.PCB_TRACK and
                          millimeters(track.GetWidth()) == D(".30") for track in tracks)
    assert board.GetCopperLayerCount() == 2
    assert millimeters(board.GetDesignSettings().GetBoardThickness()) == D("1.6")
    report = json.loads((root / f"{name}-drc.json").read_text())
    assert not any(report[key] for key in ("violations", "schematic_parity", "unconnected_items"))
    return {"outline_mm": dimensions, "PTH": hole_counts[0], "NPTH": hole_counts[1],
            "minimum_hole_edge_mm": float(nearest_hole), "track_segments": len(tracks)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as stage:
        project = Path(stage) / "project"
        shutil.copytree(SOURCE, project)
        summary = {
            "panel": readback(args.folder, project, "panel", (86, 48), (24, 1)),
            "pi-adapter": readback(args.folder, project, "pi-adapter", (56, 18), (48, 1)),
        }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
