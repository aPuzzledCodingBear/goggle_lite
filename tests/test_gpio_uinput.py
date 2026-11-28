from contextlib import redirect_stdout
import io
import os
from pathlib import Path
import runpy
import socket
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch


BRIDGE = runpy.run_path(
    str(Path(__file__).resolve().parents[1] / "host/fastcarplay/gpio-uinput.py")
)
Controls = BRIDGE["Controls"]
Encoder = BRIDGE["Encoder"]
announce_ready = BRIDGE["announce_ready"]


class GPIOReadinessTest(unittest.TestCase):
    def setUp(self):
        self.output = io.StringIO()
        self.node = Path("/dev/input/event2")
        self.keys = [105, 106, 103, 108, 28, 14]
        self.device = Mock()
        self.device.name = BRIDGE["DEVICE_NAME"]
        self.device.phys = BRIDGE["DEVICE_PHYS"]
        self.device.capabilities.return_value = {1: self.keys}
        self.evdev = SimpleNamespace(
            InputDevice=Mock(return_value=self.device), ecodes=SimpleNamespace(EV_KEY=1)
        )

    def test_manual_readiness_preserves_ready_line_without_probe(self):
        with patch.dict(os.environ, {"NOTIFY_SOCKET": ""}), redirect_stdout(self.output):
            announce_ready(self.node, self.evdev, self.keys)

        self.evdev.InputDevice.assert_not_called()
        self.assertEqual(self.output.getvalue(), "READY /dev/input/event2\n")

    def test_systemd_readiness_is_sent_after_evdev_probe(self):
        def check_probe_finished(_message, _address):
            self.device.capabilities.assert_called_once()
            self.device.close.assert_called_once()
            self.assertEqual(self.output.getvalue(), "READY /dev/input/event2\n")

        address = "/run/systemd/notify"
        with patch.dict(os.environ, {"NOTIFY_SOCKET": address}), redirect_stdout(self.output):
            with patch.object(socket, "socket") as notifier:
                send = notifier.return_value.__enter__.return_value.sendto
                send.side_effect = check_probe_finished
                announce_ready(self.node, self.evdev, self.keys)

        self.evdev.InputDevice.assert_called_once_with(str(self.node))
        send.assert_called_once_with(b"READY=1", address)

    def test_incomplete_key_capabilities_do_not_signal_ready(self):
        self.device.capabilities.return_value = {1: [105, 106, 28, 14]}
        with patch.dict(os.environ, {"NOTIFY_SOCKET": "@goggle-test"}), redirect_stdout(self.output):
            with patch.object(socket, "socket") as notifier:
                with self.assertRaisesRegex(RuntimeError, "failed the key readiness check"):
                    announce_ready(self.node, self.evdev, self.keys)

        self.device.close.assert_called_once()
        notifier.assert_not_called()
        self.assertEqual(self.output.getvalue(), "")

    def test_systemd_abstract_address_uses_a_nul_prefix(self):
        with patch.dict(os.environ, {"NOTIFY_SOCKET": "@goggle-test"}), redirect_stdout(self.output):
            with patch.object(socket, "socket") as notifier:
                announce_ready(self.node, self.evdev, self.keys)

        notifier.assert_called_once_with(socket.AF_UNIX, socket.SOCK_DGRAM)
        notifier.return_value.__enter__.return_value.sendto.assert_called_once_with(
            b"READY=1", "\0goggle-test"
        )


class GPIOControlsTest(unittest.TestCase):
    def setUp(self):
        self.levels = [1, 1, 1, 1]
        self.now = 0
        self.controls = Controls(self.levels)
        self.events = []

    def sample(self, changes, milliseconds):
        for index, value in changes.items():
            self.levels[index] = value
        self.events.extend(self.controls.update(self.levels, self.now))
        self.now += milliseconds * 1_000_000
        self.events.extend(self.controls.update(self.levels, self.now))

    def rotate(self, sequence, offset=0):
        for phase in sequence:
            self.sample({offset: phase >> 1, offset + 1: phase & 1}, 3)

    def test_each_complete_detent_emits_one_tap(self):
        for _ in range(10):
            self.rotate((1, 0, 2, 3))
            self.rotate((2, 0, 1, 3))
        self.assertEqual(
            self.events, [("right", 1), ("right", 0), ("left", 1), ("left", 0)] * 10
        )

    def test_short_bounce_and_partial_reversal_emit_no_tap(self):
        self.sample({0: 0}, 1)
        self.sample({0: 1}, 3)
        self.rotate((1, 0, 1, 3))
        self.assertEqual(self.events, [])
        self.rotate((2, 0, 1, 3))
        self.assertEqual(self.events, [("left", 1), ("left", 0)])

    def test_invalid_transition_discards_the_partial_detent(self):
        self.rotate((1, 2, 3))
        self.assertEqual(self.events, [])
        self.rotate((1, 0, 2, 3))
        self.assertEqual(self.events, [("right", 1), ("right", 0)])

    def test_start_off_detent_waits_for_anchor(self):
        encoder = Encoder(1)
        self.assertEqual([encoder.update(p) for p in (0, 2, 3, 3)], [0, 0, 0, 0])
        self.assertEqual([encoder.update(p) for p in (1, 0, 2, 3)], [0, 0, 0, 1])

    def test_held_at_start_releases_without_emitting_until_new_press(self):
        self.levels = [1, 1, 0, 0]
        self.controls = Controls(self.levels)
        self.sample({2: 1, 3: 1}, 26)
        self.assertEqual(self.events, [])
        self.sample({2: 0}, 26)
        self.sample({2: 1}, 26)
        self.assertEqual(self.events, [("enter", 1), ("enter", 0)])

    def test_100_buttons_with_contact_bounce(self):
        for _ in range(50):
            for index in (2, 3):
                for active in (0, 1):
                    self.sample({index: active}, 3)
                    self.sample({index: 1 - active}, 1)
                    self.sample({index: active}, 26)
        self.assertEqual(
            self.events, [("enter", 1), ("enter", 0), ("back", 1), ("back", 0)] * 50
        )

    def test_y_direction_and_x_reverse_are_independent(self):
        self.levels.extend((1, 1))
        self.controls = Controls(self.levels)
        self.rotate((1, 0))
        self.rotate((1, 0, 2, 3), offset=4)
        self.rotate((1, 3))
        self.rotate((2, 0, 1, 3), offset=4)
        self.rotate((1, 0, 2, 3))
        self.assertEqual(
            self.events,
            [("down", 1), ("down", 0), ("up", 1), ("up", 0), ("right", 1), ("right", 0)],
        )

    def test_y_illegal_transition_does_not_discard_valid_x_detent(self):
        self.levels.extend((1, 1))
        self.controls = Controls(self.levels)
        for x, y in ((1, 1), (0, 2), (2, 3), (3, 3)):
            self.sample({0: x >> 1, 1: x & 1, 4: y >> 1, 5: y & 1}, 3)
        self.assertEqual(self.events, [("right", 1), ("right", 0)])


if __name__ == "__main__":
    unittest.main()
