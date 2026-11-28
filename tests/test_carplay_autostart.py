import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


SOURCE = Path(__file__).resolve().parents[1] / "host/fastcarplay"
SPEC = importlib.util.spec_from_file_location("install_autostart", SOURCE / "install-autostart.py")
INSTALLER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(INSTALLER)
USER = "bench"
CHECKOUT = Path("/home/bench/FastCarPlay")
TOKEN = "515ca3b6-a2b0-45c1-8e53-5210de612a21"


class USBRuleTest(unittest.TestCase):
    def test_only_matching_usb_device_add_activates_canonical_service(self):
        rule = (SOURCE / INSTALLER.USB_RULE.name).read_text().strip()
        terms = [re.fullmatch(r'([^=+]+)(==|\+=)"([^"]+)"', term)
                 for term in rule.split(", ")]
        self.assertTrue(all(terms))
        self.assertEqual(len(terms), 7)
        match = {key: value for key, operator, value in (term.groups() for term in terms)
                 if operator == "=="}
        actions = {key: value for key, operator, value in (term.groups() for term in terms)
                   if operator == "+="}
        box_add = {
            "ACTION": "add", "SUBSYSTEM": "usb", "ENV{DEVTYPE}": "usb_device",
            "ATTR{idVendor}": "1314", "ATTR{idProduct}": "1521",
        }
        self.assertEqual(match, box_add)
        self.assertEqual(actions, {
            "TAG": "systemd", "ENV{SYSTEMD_WANTS}": INSTALLER.VIDEO,
        })

        def wants(event):
            if all(event.get(field) == value for field, value in match.items()):
                return actions["ENV{SYSTEMD_WANTS}"]
            return None

        self.assertEqual(wants(box_add), INSTALLER.VIDEO)
        for field, value in (
            ("ACTION", "remove"), ("ACTION", "change"), ("SUBSYSTEM", "hid"),
            ("ENV{DEVTYPE}", "usb_interface"), ("ATTR{idVendor}", "1234"),
            ("ATTR{idProduct}", "1522"),
        ):
            with self.subTest(field=field, value=value):
                self.assertIsNone(wants(box_add | {field: value}))


class InstallerTest(unittest.TestCase):
    def setUp(self):
        # The fixture calls install/remove directly, bypassing main's setup.
        previous_umask = os.umask(0o022)
        self.addCleanup(os.umask, previous_umask)
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.state = self.root / "var/lib"
        self.manifest = self.state / INSTALLER.MANIFEST.name
        self.units = self.root / "etc/systemd/system"
        self.rules = self.root / "etc/udev/rules.d"
        self.usb_rule = self.rules / INSTALLER.USB_RULE.name
        self.module = self.root / "etc/modules-load.d" / INSTALLER.MODULE.name
        self.bridge = self.state / INSTALLER.BRIDGE.name
        self.gpio_unit = self.units / INSTALLER.GPIO
        self.video_unit = self.units / INSTALLER.VIDEO
        self.files = (self.gpio_unit, self.video_unit, self.module, self.bridge, self.usb_rule)
        for parent in (self.state, self.units, self.rules, self.module.parent):
            parent.mkdir(parents=True)
        self.permissions = {}
        for name in ("70-goggle-ccpa.rules", "71-goggle-uinput.rules"):
            path = self.rules / name
            path.write_bytes((SOURCE / name).read_bytes())
            path.chmod(0o644)
            self.permissions[path] = (path.read_bytes(), path.stat().st_mode, path.stat().st_ino)

        self.calls = []
        self.box_is_connected = False
        self.isolated_service = ""
        self.fail_command = None
        self.shadowed = {}
        self.drop_ins_after_reload = {}
        self.drop_ins = {}
        self.video_settings = f"{CHECKOUT}/conf/settings.txt"
        self.fragments = {unit: f"/run/systemd/transient/{unit}" for unit in (INSTALLER.VIDEO, INSTALLER.GPIO)}
        self.enter(patch.multiple(
            INSTALLER, MANIFEST=self.manifest, UNITS=self.units,
            RULE_DIR=self.rules, USB_RULE=self.usb_rule, MODULE=self.module, BRIDGE=self.bridge,
            FILES=self.files, box_present=lambda: self.box_is_connected,
            check_baseline=lambda user, checkout: TOKEN, command=self.command,
        ))

        lstat = Path.lstat

        def fixture_lstat(path):
            result = lstat(path)
            if path.is_relative_to(self.root):
                values = list(result)
                values[stat.ST_UID] = 0
                return os.stat_result(values)
            return result

        self.enter(patch.object(Path, "lstat", fixture_lstat))

    def enter(self, context):
        context.__enter__()
        self.addCleanup(context.__exit__, None, None, None)

    def command(self, *args):
        self.calls.append((args, self.usb_rule.exists()))
        if args[:2] == self.fail_command:
            self.fail_command = None
            raise subprocess.CalledProcessError(1, args)
        if args[:2] == ("systemctl", "list-units"):
            return self.isolated_service
        if args[:2] == ("systemctl", "show"):
            prop, unit = args[3], args[5]
            return {
                "FragmentPath": self.fragments.get(unit, ""),
                "User": USER,
                "ExecStart": f"{{ path={CHECKOUT}/out/app ; argv[]={CHECKOUT}/out/app {self.video_settings} ; }}",
                "WorkingDirectory": str(CHECKOUT),
                "DropInPaths": self.drop_ins.get(unit, ""),
                "Description": f"Goggle Lite GPIO {TOKEN}",
            }[prop]
        if args[:2] == ("systemctl", "stop"):
            unit = args[2]
            if self.fragments[unit].startswith("/run/systemd/transient/"):
                del self.fragments[unit]
            return ""
        if args == ("systemctl", "daemon-reload"):
            self.fragments = {
                unit: str(self.units / unit)
                for unit in (INSTALLER.VIDEO, INSTALLER.GPIO) if (self.units / unit).exists()
            }
            self.fragments.update(self.shadowed)
            self.drop_ins.update(self.drop_ins_after_reload)
            return ""
        if args[:2] in (("udevadm", "control"), ("udevadm", "settle"), ("systemd-analyze", "verify")):
            return ""
        if args == ("modprobe", "uinput"):
            return ""
        self.fail(f"Unexpected command: {args}")

    def install(self):
        INSTALLER.install(USER, CHECKOUT)

    def calls_for(self, executable, operation):
        return [(command, rule_exists) for command, rule_exists in self.calls
                if command[:2] == (executable, operation)]

    def assert_prior_permissions(self):
        for path, expected in self.permissions.items():
            actual = path.read_bytes(), path.stat().st_mode, path.stat().st_ino
            self.assertEqual(actual, expected)

    def test_first_install_cuts_over_to_ordered_canonical_units(self):
        self.install()

        mutations = [(args, rule_exists) for args, rule_exists in self.calls
                     if args[1] not in ("show", "list-units")]
        self.assertEqual(mutations, [
            (("systemctl", "stop", INSTALLER.VIDEO), False),
            (("systemctl", "stop", INSTALLER.GPIO), False),
            (("modprobe", "uinput"), False),
            (("systemd-analyze", "verify", str(self.gpio_unit), str(self.video_unit)), False),
            (("systemctl", "daemon-reload"), False),
            (("udevadm", "control", "--reload-rules"), True),
        ])
        self.assertEqual(self.fragments, {
            INSTALLER.VIDEO: str(self.video_unit), INSTALLER.GPIO: str(self.gpio_unit),
        })
        video = self.video_unit.read_text().splitlines()
        gpio = self.gpio_unit.read_text().splitlines()
        self.assertIn(f"Requires={INSTALLER.GPIO}", video)
        self.assertIn(f"After={INSTALLER.GPIO} systemd-user-sessions.service", video)
        self.assertIn(f"User={USER}", video)
        self.assertIn(f"ExecStart={CHECKOUT}/out/app {CHECKOUT}/conf/settings.txt", video)
        self.assertFalse(any(line.startswith("SupplementaryGroups=") for line in video))
        self.assertIn(f"PartOf={INSTALLER.VIDEO}", gpio)
        self.assertIn(f"User={USER}", gpio)
        self.assertIn("Type=notify", gpio)
        self.assertIn("NotifyAccess=main", gpio)
        self.assertIn("SupplementaryGroups=goggle-uinput", gpio)
        self.assertIn("Environment=GOGGLE_GPIO_Y=1", gpio)
        self.assertNotIn("[Install]", video)
        self.assertEqual(self.module.read_bytes(), b"uinput\n")
        self.assertEqual(self.bridge.read_bytes(), (SOURCE / "gpio-uinput.py").read_bytes())
        self.assertEqual(json.loads(self.manifest.read_text()), {
            str(path): INSTALLER.digest(path) for path in self.files
        })
        self.assert_prior_permissions()

    def test_repeated_install_keeps_same_managed_files_and_active_service(self):
        self.install()
        inodes = {path: path.stat().st_ino for path in (*self.files, self.manifest)}
        self.calls.clear()
        self.box_is_connected = True

        self.install()

        self.assertEqual(inodes, {path: path.stat().st_ino for path in inodes})
        self.assertEqual(self.calls_for("systemctl", "stop"), [])
        self.assertEqual(self.calls_for("systemd-analyze", "verify"), [])
        self.assert_prior_permissions()

    def test_foreign_unit_is_never_replaced_or_stopped(self):
        self.video_unit.write_text("# Configured by another project\n")

        with self.assertRaisesRegex(RuntimeError, "conflicts with the installation"):
            self.install()

        self.assertEqual(self.video_unit.read_text(), "# Configured by another project\n")
        self.assertFalse(self.manifest.exists())
        self.assertFalse(self.usb_rule.exists())
        self.assertEqual(self.calls_for("systemctl", "stop"), [])

    def test_active_isolated_service_blocks_installation(self):
        self.isolated_service = "goggle-fastcarplay-paging-p4.service loaded active running Paging trial"

        with self.assertRaisesRegex(RuntimeError, "Stop the active isolated CarPlay service"):
            self.install()

        self.assertFalse(self.manifest.exists())
        self.assertEqual(self.calls_for("systemctl", "stop"), [])

    def test_failed_verification_resumes_without_activating_unverified_units(self):
        self.fail_command = ("systemd-analyze", "verify")
        with self.assertRaises(subprocess.CalledProcessError):
            self.install()

        self.assertTrue(self.manifest.exists())
        self.assertTrue(all(path.exists() for path in self.files[:-1]))
        self.assertFalse(self.usb_rule.exists())
        self.assertEqual(self.calls_for("udevadm", "control"), [])
        previous_inodes = {path: path.stat().st_ino for path in self.files[:-1]}

        self.install()

        self.assertTrue(self.usb_rule.is_file())
        self.assertEqual(previous_inodes, {path: path.stat().st_ino for path in previous_inodes})
        self.assert_prior_permissions()

    def test_shadowed_canonical_unit_cannot_arm_usb_activation(self):
        self.shadowed[INSTALLER.VIDEO] = f"/run/systemd/transient/{INSTALLER.VIDEO}"

        with self.assertRaisesRegex(RuntimeError, INSTALLER.VIDEO):
            self.install()

        self.assertTrue(self.manifest.exists())
        self.assertFalse(self.usb_rule.exists())
        self.assertEqual(self.calls_for("udevadm", "control"), [])
        self.assert_prior_permissions()

    def test_drop_in_cannot_arm_usb_activation(self):
        self.drop_ins_after_reload[INSTALLER.VIDEO] = "/etc/systemd/system/goggle-fastcarplay-bench.service.d/override.conf"

        with self.assertRaisesRegex(RuntimeError, "Unexpected effective configuration"):
            self.install()

        self.assertFalse(self.usb_rule.exists())

    def test_foreign_transient_settings_are_not_stopped(self):
        self.video_settings = "/var/tmp/other-settings.txt"

        with self.assertRaisesRegex(RuntimeError, "does not match this checkout"):
            self.install()

        self.assertFalse(self.usb_rule.exists())
        self.assertEqual(self.calls_for("systemctl", "stop"), [])

    def test_remove_disables_usb_sourcing_before_stopping_units(self):
        self.install()
        self.calls.clear()

        INSTALLER.remove()

        mutations = [(args, rule_exists) for args, rule_exists in self.calls if "show" not in args]
        self.assertEqual(mutations, [
            (("udevadm", "control", "--reload-rules"), False),
            (("udevadm", "settle", "--timeout=10"), False),
            (("systemctl", "stop", INSTALLER.VIDEO), False),
            (("systemctl", "stop", INSTALLER.GPIO), False),
            (("systemctl", "daemon-reload"), False),
        ])
        self.assertFalse(self.manifest.exists())
        self.assertTrue(self.state.is_dir())
        self.assertTrue(all(not path.exists() for path in self.files))
        self.assert_prior_permissions()

    def test_modified_managed_file_blocks_removal_before_every_mutation(self):
        self.install()
        self.video_unit.write_text("# Modified by an administrator\n")
        self.calls.clear()

        with self.assertRaisesRegex(RuntimeError, "Managed file changed"):
            INSTALLER.remove()

        self.assertEqual(self.calls, [])
        self.assertTrue(self.manifest.exists())
        self.assertTrue(self.usb_rule.exists())
        self.assert_prior_permissions()

    def test_interrupted_removal_retries_with_auto_trigger_already_removed(self):
        self.install()
        self.calls.clear()
        self.fail_command = ("udevadm", "settle")

        with self.assertRaises(subprocess.CalledProcessError):
            INSTALLER.remove()

        self.assertFalse(self.usb_rule.exists())
        self.assertTrue(self.manifest.exists())
        self.assertEqual(self.calls_for("systemctl", "stop"), [])
        INSTALLER.remove()
        self.assertTrue(all(not path.exists() for path in self.files))
        self.assert_prior_permissions()


if __name__ == "__main__":
    unittest.main()
