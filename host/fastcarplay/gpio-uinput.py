#!/usr/bin/env python3
"""Expose the Goggle Lite bench controls as a Linux input device."""

import contextlib
import os
from pathlib import Path
import signal
import socket
import time


GPIO_LINES = (17, 27, 22, 23)
Y_GPIO_LINES = (5, 6)
DEVICE_NAME = "Goggle Lite GPIO controls"
DEVICE_PHYS = "goggle-lite/gpio"
DETENT = 0b11
CLOCKWISE = {(0b11, 0b01), (0b01, 0b00), (0b00, 0b10), (0b10, 0b11)}
COUNTERCLOCKWISE = {(after, before) for before, after in CLOCKWISE}
PHASE_SETTLE_NS = 2_000_000
BUTTON_SETTLE_NS = 25_000_000
POLL_INTERVAL = 0.001


class StableInput:
    def __init__(self, initial, settle_ns):
        self.value = self.candidate = initial
        self.settle_ns = settle_ns
        self.candidate_since = 0

    def update(self, raw, now):
        if raw != self.candidate:
            self.candidate = raw
            self.candidate_since = now
        if raw == self.value or now - self.candidate_since < self.settle_ns:
            return None
        self.value = raw
        return raw


class Encoder:
    def __init__(self, initial):
        self.phase = initial
        self.anchored = initial == DETENT
        self.steps = 0

    def update(self, phase):
        if phase == self.phase:
            return 0
        transition = self.phase, phase
        self.phase = phase
        if self.anchored and transition in CLOCKWISE:
            self.steps += 1
        elif self.anchored and transition in COUNTERCLOCKWISE:
            self.steps -= 1
        else:
            self.anchored = False
            self.steps = 0
        if phase != DETENT:
            return 0

        direction = {4: 1, -4: -1}.get(self.steps, 0)
        self.anchored = True
        self.steps = 0
        return direction


class Dial:
    def __init__(self, a, b, clockwise, counterclockwise):
        phase = (a << 1) | b
        self.phase = StableInput(phase, PHASE_SETTLE_NS)
        self.encoder = Encoder(phase)
        self.clockwise = clockwise
        self.counterclockwise = counterclockwise

    def update(self, a, b, now):
        phase = self.phase.update((a << 1) | b, now)
        if phase is not None:
            direction = self.encoder.update(phase)
            if direction:
                key = self.clockwise if direction > 0 else self.counterclockwise
                yield key, 1
                yield key, 0


class Controls:
    def __init__(self, raw):
        a, b, select, back, *vertical = raw
        self.x = Dial(a, b, "right", "left")
        self.y = Dial(*vertical, "down", "up") if vertical else None
        self.buttons = {
            "enter": StableInput(select, BUTTON_SETTLE_NS),
            "back": StableInput(back, BUTTON_SETTLE_NS),
        }
        # A button held at startup has no matching key-down event to release.
        self.pressed = set()

    def update(self, raw, now):
        a, b, select, back, *vertical = raw
        yield from self.x.update(a, b, now)
        if self.y is not None:
            yield from self.y.update(*vertical, now)

        for key, level in (("enter", select), ("back", back)):
            value = self.buttons[key].update(level, now)
            if value == 0:
                self.pressed.add(key)
                yield key, 1
            elif value == 1 and key in self.pressed:
                self.pressed.remove(key)
                yield key, 0


def input_nodes():
    for event in Path("/sys/class/input").glob("event*"):
        try:
            name = (event / "device/name").read_text().strip()
            phys = (event / "device/phys").read_text().strip()
        except FileNotFoundError:
            continue
        if name == DEVICE_NAME and phys == DEVICE_PHYS:
            yield Path("/dev/input") / event.name


def wait_for_input(stopping):
    deadline = time.monotonic() + 5
    while not stopping() and time.monotonic() < deadline:
        nodes = list(input_nodes())
        if len(nodes) > 1:
            raise RuntimeError("More than one Goggle Lite GPIO input device")
        if nodes and os.access(nodes[0], os.R_OK):
            return nodes[0]
        time.sleep(0.05)
    if not stopping():
        raise RuntimeError("Goggle Lite GPIO evdev node did not become readable")
    return None


def announce_ready(node, evdev, keys):
    notify_socket = os.environ.get("NOTIFY_SOCKET")
    if notify_socket:
        with contextlib.closing(evdev.InputDevice(str(node))) as device:
            registered_keys = device.capabilities().get(evdev.ecodes.EV_KEY, ())
            if (device.name != DEVICE_NAME or device.phys != DEVICE_PHYS
                    or not set(keys).issubset(registered_keys)):
                raise RuntimeError("Goggle Lite GPIO evdev device failed the key readiness check")

    print(f"READY {node}", flush=True)
    if notify_socket:
        address = "\0" + notify_socket[1:] if notify_socket.startswith("@") else notify_socket
        with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as notifier:
            notifier.settimeout(1.0)
            notifier.sendto(b"READY=1", address)


def run():
    import evdev
    import gpiod

    stopping = False

    def stop(_signal, _frame):
        nonlocal stopping
        stopping = True

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    trace = os.environ.get("GOGGLE_GPIO_TRACE") == "1"
    y_enabled = os.environ.get("GOGGLE_GPIO_Y") == "1"
    gpio_lines = GPIO_LINES + Y_GPIO_LINES if y_enabled else GPIO_LINES
    keys = {
        "left": evdev.ecodes.KEY_LEFT,
        "right": evdev.ecodes.KEY_RIGHT,
        "enter": evdev.ecodes.KEY_ENTER,
        "back": evdev.ecodes.KEY_BACKSPACE,
    }
    if y_enabled:
        keys.update(up=evdev.ecodes.KEY_UP, down=evdev.ecodes.KEY_DOWN)
    if any(input_nodes()):
        raise RuntimeError("A Goggle Lite GPIO input device is already present")

    with contextlib.ExitStack() as resources:
        chip = gpiod.Chip("gpiochip0")
        resources.callback(chip.close)
        lines = chip.get_lines(list(gpio_lines))
        lines.request(
            consumer="goggle-lite-gpio",
            type=gpiod.LINE_REQ_DIR_IN,
            flags=gpiod.LINE_REQ_FLAG_BIAS_PULL_UP,
        )
        resources.callback(lines.release)
        keyboard = resources.enter_context(
            evdev.UInput(
                {evdev.ecodes.EV_KEY: list(keys.values())},
                name=DEVICE_NAME,
                phys=DEVICE_PHYS,
                bustype=evdev.ecodes.BUS_VIRTUAL,
            )
        )
        node = wait_for_input(lambda: stopping)
        if node is None:
            return
        previous = lines.get_values()
        controls = Controls(previous)
        held_keys = set()

        def emit(key, value):
            keyboard.write(evdev.ecodes.EV_KEY, keys[key], value)
            if value:
                held_keys.add(key)
            else:
                held_keys.discard(key)
            keyboard.syn()
            if trace:
                print(f"KEY {time.monotonic_ns()} {key} {value}", flush=True)

        announce_ready(node, evdev, keys.values())
        try:
            while not stopping:
                raw = lines.get_values()
                now = time.monotonic_ns()
                if trace and raw != previous:
                    print(f"GPIO {now} {' '.join(map(str, raw))}", flush=True)
                previous = raw
                for key, value in controls.update(raw, now):
                    emit(key, value)
                time.sleep(POLL_INTERVAL)
        finally:
            for key in sorted(held_keys):
                emit(key, 0)


if __name__ == "__main__":
    run()
