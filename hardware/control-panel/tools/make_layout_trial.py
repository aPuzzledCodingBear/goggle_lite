#!/usr/bin/env python3
"""Create editable two-board placement trials using KiCad's pcbnew module."""

import argparse
import json
from pathlib import Path

import pcbnew as pcb


ROOT = Path(__file__).resolve().parents[1]
PIN_SOCKET = "Connector_PinSocket_2.54mm"
BUTTONS = "Button_Switch_THT"


def xy(x, y):
    return pcb.VECTOR2I(pcb.FromMM(x), pcb.FromMM(y))


def mark(board, text, x, y):
    item = pcb.PCB_TEXT(board)
    item.SetText(text)
    item.SetTextSize(xy(1, 1))
    item.SetLayer(pcb.Dwgs_User)
    item.SetPosition(xy(x, y))
    board.Add(item)


def outline(board, x0, y0, x1, y1):
    item = pcb.PCB_SHAPE(board)
    item.SetShape(pcb.SHAPE_T_RECT)
    item.SetLayer(pcb.Dwgs_User)
    item.SetStart(xy(x0, y0))
    item.SetEnd(xy(x1, y1))
    item.SetWidth(pcb.FromMM(0.2))
    board.Add(item)


def connector_reserve(board):
    """Temporary J1 pin row for placement; the locating boss is unmodeled."""
    name = "Trial_PA_8Pin_Row"
    footprint = pcb.FOOTPRINT(board)
    footprint.SetFPID(pcb.LIB_ID(pcb.UTF8("GoggleTrial"), pcb.UTF8(name)))
    footprint.SetAttributes(pcb.FP_THROUGH_HOLE)
    footprint.Reference().SetPosition(xy(7, -2.3))
    body = pcb.PCB_SHAPE(footprint)
    body.SetShape(pcb.SHAPE_T_RECT)
    body.SetStart(xy(-2, -3.5))
    body.SetEnd(xy(16, 3.5))
    body.SetLayer(pcb.F_Fab)
    body.SetWidth(pcb.FromMM(0.15))
    footprint.Add(body)
    for number in range(1, 9):
        pad = pcb.PAD(footprint)
        pad.SetNumber(str(number))
        pad.SetAttribute(pcb.PAD_ATTRIB_PTH)
        pad.SetShape(pcb.PAD_SHAPE_RECT if number == 1 else pcb.PAD_SHAPE_CIRCLE)
        pad.SetSize(xy(1.5, 1.5))
        pad.SetDrillSize(xy(0.9, 0.9))
        pad.SetLayerSet(pcb.PAD.PTHMask())
        pad.SetPosition(xy(2 * (number - 1), 0))
        footprint.Add(pad)
    return footprint


def load_footprint(directory, library, name):
    footprint = pcb.FootprintLoad(str(directory / f"{library}.pretty"), name)
    if footprint is None:
        raise RuntimeError(f"Cannot open {library}:{name}")
    footprint.SetFPID(pcb.LIB_ID(pcb.UTF8(library), pcb.UTF8(name)))
    return footprint


def place(board, footprint, ref, value, position, *, angle=0, bottom=False):
    footprint.SetReference(ref)
    footprint.SetValue(value)
    board.Add(footprint)
    footprint.SetPosition(xy(*position))
    if bottom:
        footprint.Flip(footprint.GetPosition(), pcb.FLIP_DIRECTION_LEFT_RIGHT)
    footprint.SetOrientationDegrees(angle)
    footprint.Value().SetVisible(False)
    return footprint


def assign_nets(board, definitions):
    nets = {}
    for part in definitions.values():
        for name in part.values():
            if name is not None and name not in nets:
                net = pcb.NETINFO_ITEM(board, f"/{name}")
                board.Add(net)
                nets[name] = net
    for footprint in board.GetFootprints():
        pinout = definitions[footprint.GetReference()]
        for pad in footprint.Pads():
            name = pinout.get(pad.GetNumber())
            if name is not None:
                pad.SetNet(nets[name])


def make_panel(footprints, centers):
    board = pcb.BOARD()
    width, height = centers["outline_trial"]
    outline(board, 0, 0, width, height)
    outline(board, 4, 3, width - 4, 51)
    mark(board, "PLACEMENT TRIAL / NO FABRICATION OUTLINE", width / 2, -4)
    mark(board, "Ink lines: trial face and carrier envelopes", width / 2, 54)
    place(board, connector_reserve(board), "J1", "PA 8-pin reservation", (41, 6))
    for ref, key in (("J2", "x_center"), ("J3", "y_center")):
        center_x, center_y = centers[key]
        outline(board, center_x - 12, center_y - 13, center_x + 12, center_y + 13)
        mark(board, f"{ref} shaft", center_x, center_y)
        footprint = load_footprint(footprints, PIN_SOCKET, "PinSocket_1x06_P2.54mm_Horizontal")
        place(board, footprint, ref, "6-pin RA candidate", (center_x - 6.35, 48), angle=-90, bottom=True)
    back_x, back_y = centers["back_center"]
    switch = load_footprint(footprints, BUTTONS, "SW_PUSH_6mm_H5mm")
    place(board, switch, "SW1", "Back switch candidate", (back_x - 3.25, back_y - 2.25))
    # The library numbers the two common pairs 1 and 2. Preserve the
    # schematic's four distinct numbers while retaining the two pairs.
    for pad in switch.Pads():
        if pad.GetPosition().x > xy(back_x, back_y).x:
            pad.SetNumber(str(int(pad.GetNumber()) + 2))
    return board


def make_adapter(footprints):
    board = pcb.BOARD()
    outline(board, 0, 0, 56, 18)
    mark(board, "PLACEMENT TRIAL / NO FABRICATION OUTLINE", 28, -4)
    mark(board, "GPIO Pin 1", 8, 16.4)
    place(board, connector_reserve(board), "J1", "PA 8-pin reservation", (8.5, 11.75))
    socket = load_footprint(footprints, PIN_SOCKET, "PinSocket_2x20_P2.54mm_Vertical")
    place(board, socket, "J2", "40-pin underside candidate", (3.87, 5), angle=-90, bottom=True)
    return board


def load_pinouts(project):
    return {
        ref: {str(index): net for index, net in enumerate(part["pins"], 1)}
        if "pins" in part else part["physical_pin_nets"]
        for ref, part in project.items()
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--footprints", required=True, type=Path, help="KiCad footprints directory")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    model = json.loads((ROOT / "interface.json").read_text())
    projects = (
        ("panel-placement", "control_panel", make_panel(args.footprints, model["panel_layout_mm"])),
        ("pi-adapter-placement", "pi_adapter", make_adapter(args.footprints)),
    )
    args.output.mkdir(parents=True, exist_ok=True)
    for filename, project, board in projects:
        assign_nets(board, load_pinouts(model[project]))
        if not pcb.SaveBoard(str(args.output / f"{filename}.kicad_pcb"), board):
            raise RuntimeError(f"Cannot save {filename}")


if __name__ == "__main__":
    main()
