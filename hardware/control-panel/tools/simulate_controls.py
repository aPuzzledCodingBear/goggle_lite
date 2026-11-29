#!/usr/bin/env python3
"""Simulate six 3.3 V inputs with ngspice and replay them through the GPIO decoder."""

import argparse
import bisect
import ctypes
import importlib.util
from itertools import product
import json
from pathlib import Path
import tempfile


ROOT = Path(__file__).resolve().parents[3]
CHANNELS = ("xa", "xb", "select", "back", "ya", "yb")
LOW_MAX, HIGH_MIN = .8, 2.0
STOP_MS = 520
PHASE_HIGH = {"xa": [(10, 30), (70, 90)], "xb": [(20, 40), (60, 80)],
              "ya": [(110, 130), (170, 190)], "yb": [(120, 140), (160, 180)],
              "select": [(210, 285)], "back": [(310, 385)]}
EXPECTED = [(key, event) for key in ("right", "left", "down", "up", "enter", "back")
            for event in (1, 0)]


class Spice:
    def __init__(self, library):
        self.lib = ctypes.CDLL(str(library))
        self.messages = []
        message_cb = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
        self.callback = message_cb(self.log_message)
        self.lib.ngSpice_Init.argtypes = [message_cb] + [ctypes.c_void_p] * 6
        self.lib.ngSpice_Command.argtypes = [ctypes.c_char_p]
        self.lib.ngSpice_Circ.argtypes = [ctypes.POINTER(ctypes.c_char_p)]
        if self.lib.ngSpice_Init(self.callback, None, None, None, None, None, None):
            raise RuntimeError("ngspice initialization failed")

    def log_message(self, message, _instance, _user):
        self.messages.append(message.decode(errors="replace"))
        return 0

    def command(self, command):
        if self.lib.ngSpice_Command(command.encode("ascii")):
            raise RuntimeError(f"{command}: {self.messages[-6:]}")

    def run(self, deck, output):
        self.messages.clear()
        data = deck.splitlines()
        lines = (ctypes.c_char_p * (len(data) + 1))(*(line.encode("ascii") for line in data), None)
        if self.lib.ngSpice_Circ(lines):
            raise RuntimeError(self.messages[-10:])
        self.command("run")
        self.command("set wr_singlescale")
        self.command("set wr_vecnames")
        vectors = " ".join(f"v({ch}) i(vsense_{ch})" for ch in CHANNELS)
        self.command(f"wrdata {output} {vectors} i(vsupply)")
        if not output.is_file():
            raise RuntimeError(self.messages[-12:])
        rows = output.read_text().splitlines()
        data = [list(map(float, row.split())) for row in rows[1:] if row.strip()]
        assert len(data) > 500 and len(data[0]) == 14, rows[:3]
        self.command("destroy all")
        self.command("remcirc")
        return data


def waveform(channel):
    closures = PHASE_HIGH[channel] + [(420, 490)]
    pairs = ["0 0"]
    for close, open_ in closures:
        pairs.extend((f"{close}m 0", f"{close + .005}m 1", f"{open_}m 1", f"{open_ + .005}m 0"))
    return " ".join(pairs)


def circuit(supply, pullup, leakage_ua, capacitance_nf, contact, module_pullup):
    lines = ["Goggle Lite input tolerance simulation", f"VSUPPLY vdd 0 {supply}", "RGND panel_ground 0 0.5"]
    for ch in CHANNELS:
        # Input leakage sourced from the Pi rail tapers to zero at that rail.
        if leakage_ua < 0:
            leakage = f"BLEAK_{ch} vdd {ch} I={{{-leakage_ua}u * min(max(V(vdd,{ch}) / 0.04,0),1)}}"
        else:
            leakage = f"ILEAK_{ch} {ch} 0 {leakage_ua}u"
        lines.extend((
            f"RPULL_{ch} vdd {ch} {pullup}",
            leakage,
            f"CGPIO_{ch} {ch} 0 5p",
            f"RPATH_{ch} {ch} panel_{ch} 2",
            f"CLOAD_{ch} panel_{ch} panel_ground {capacitance_nf}n",
            f"VDRIVE_{ch} ctrl_{ch} 0 PWL({waveform(ch)})",
            f"SCONTACT_{ch} panel_{ch} lead_{ch} ctrl_{ch} 0 CONTACT",
            f"VSENSE_{ch} lead_{ch} panel_ground 0",
        ))
        if ch != "back" and module_pullup:
            lines.append(f"RMODULE_{ch} vdd panel_{ch} {module_pullup}")
    lines.extend((f".model CONTACT SW(Ron={contact} Roff=1T Vt=0.5 Vh=0.1)",
                  ".options method=gear maxord=2 reltol=1e-5 abstol=1e-12",
                  f".tran 20u {STOP_MS}m 0 20u", ".end"))
    return "\n".join(lines)


def classify(volts):
    if volts >= HIGH_MIN:
        return 1
    if volts <= LOW_MAX:
        return 0
    return None


def replay(rows, decoder):
    time_ms = [row[0] * 1000 for row in rows]
    initial = [classify(value) for value in rows[0][1:13:2]]
    assert initial == [1] * 6
    states, events = initial.copy(), []
    for at in range(1, 420):
        sample = rows[bisect.bisect_left(time_ms, at)]
        for index, volts in enumerate(sample[1:13:2]):
            value = classify(volts)
            if value is not None:
                states[index] = value
        events.extend(decoder.update(states, at * 1_000_000))
    return events


def analyze(rows, decoder_class):
    time_ms = [row[0] * 1000 for row in rows]
    min_high, max_low, max_delay_us = float("inf"), float("-inf"), 0
    for index, ch in enumerate(CHANNELS):
        signal = index * 2 + 1
        edges = [(time, level) for start, end in PHASE_HIGH[ch] + [(420, 490)]
                 for time, level in ((start, 0), (end, 1))]
        for edge, level in edges:
            first = bisect.bisect_left(time_ms, edge)
            settled = next((i for i in range(first, len(rows)) if classify(rows[i][signal]) == level), None)
            if settled is None:
                raise ValueError(f"{ch} fails to cross threshold at {edge} ms")
            max_delay_us = max(max_delay_us, (time_ms[settled] - edge) * 1000)
            sample = rows[bisect.bisect_left(time_ms, edge + 4)][signal]
            if level:
                min_high = min(min_high, sample)
            else:
                max_low = max(max_low, sample)
    pressed = rows[bisect.bisect_left(time_ms, 470)]
    return {
        "max_signal_v": max(max(row[1:13:2]) for row in rows),
        "min_high_v_at_4ms": min_high,
        "max_low_v_at_4ms": max_low,
        "max_threshold_delay_us": max_delay_us,
        "back_contact_closed_ua": pressed[8] * 1e6,
        "total_modeled_supply_ma_all_closed": -pressed[-1] * 1000,
        "events": replay(rows, decoder_class([1] * 6)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--library", required=True, type=Path, help="ngspice shared library")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    source = ROOT / "host/fastcarplay/gpio-uinput.py"
    spec = importlib.util.spec_from_file_location("gpio_decoder", source)
    decoder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(decoder)
    model = Spice(args.library)
    model.command("version")
    engine = [message for message in model.messages if "ngspice" in message.lower()]
    cases = []
    with tempfile.TemporaryDirectory() as tmp:
        for supply, pullup, leakage, cap, contact, module in product(
            (3.135, 3.465), (50_000, 65_000), (-5, 5), (.2, 2), (1, 100), (None, 4700)
        ):
            values = (supply, pullup, leakage, cap, contact, module)
            destination = Path(tmp) / "wave.dat"
            destination.unlink(missing_ok=True)
            rows = model.run(circuit(*values), destination)
            results = analyze(rows, decoder.Controls)
            assert results["min_high_v_at_4ms"] >= HIGH_MIN, (values, results)
            # Bound modeled shared-ground transient overshoot separately
            # from the RP3A0's published steady-state logic thresholds.
            assert results["max_signal_v"] <= supply + .1, (values, results)
            assert results["max_low_v_at_4ms"] <= LOW_MAX, (values, results)
            assert results["max_threshold_delay_us"] <= 1000, (values, results)
            assert results["back_contact_closed_ua"] >= 10, (values, results)
            assert results["events"] == EXPECTED, (values, results["events"])
            cases.append({"inputs": values, **results})
    args.output.write_text(json.dumps({"engine": engine, "cases": cases}, indent=2) + "\n")
    print(f"{len(cases)} ngspice corners passed the logic, timing, Back current and decoder event checks.")


if __name__ == "__main__":
    main()
