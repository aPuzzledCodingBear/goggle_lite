#!/usr/bin/env python3
"""Install the Goggle Lite FastCarPlay USB activation and its GPIO dependency."""

import argparse
import errno
import fcntl
import grp
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import stat
import subprocess
import sys
import tempfile
import time


HERE = Path(__file__).resolve().parent
MANIFEST = Path("/var/lib/goggle-carplay-autostart.json")
VIDEO = "goggle-fastcarplay-bench.service"
GPIO = "goggle-fastcarplay-gpio.service"
UNITS = Path("/etc/systemd/system")
RULE_DIR = Path("/etc/udev/rules.d")
USB_RULE = RULE_DIR / "72-goggle-carplay-autostart.rules"
MODULE = Path("/etc/modules-load.d/goggle-carplay-autostart.conf")
BRIDGE = Path("/var/lib/goggle-carplay-gpio.py")
FILES = (UNITS / GPIO, UNITS / VIDEO, MODULE, BRIDGE, USB_RULE)
OWNER_MARKER = "# Managed by Goggle Lite CarPlay USB autostart"


def command(*args):
    return subprocess.run(args, check=True, text=True, stdout=subprocess.PIPE).stdout.strip()


def property_of(unit, name):
    return command("systemctl", "show", "--property", name, "--value", unit)


def exists(path):
    return path.exists() or path.is_symlink()


def fingerprint(data):
    return hashlib.sha256(data).hexdigest()


def digest(path):
    return fingerprint(path.read_bytes())


def root_file(path, mode=None):
    current = path.lstat()
    if (not stat.S_ISREG(current.st_mode) or current.st_uid != 0 or
            (mode is not None and stat.S_IMODE(current.st_mode) != mode)):
        raise RuntimeError(f"Unexpected owner, permissions or type: {path}")


def atomic_create(path, content, mode=0o644):
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".goggle-", delete=False) as stream:
        pending = Path(stream.name)
        try:
            stream.write(content)
            stream.flush()
            os.fchmod(stream.fileno(), mode)
            os.fsync(stream.fileno())
            os.link(pending, path)  # A competing file is never replaced.
        finally:
            pending.unlink()


def read_manifest():
    root_file(MANIFEST, 0o600)
    value = json.loads(MANIFEST.read_text())
    if not isinstance(value, dict) or set(value) != {str(path) for path in FILES}:
        raise RuntimeError(f"Unexpected installation manifest: {MANIFEST}")
    if not all(isinstance(sha, str) and re.fullmatch(r"[0-9a-f]{64}", sha) for sha in value.values()):
        raise RuntimeError(f"Unexpected digest in {MANIFEST}")
    return value


def verify_owned_files(manifest):
    for path in FILES:
        if exists(path):
            root_file(path, 0o644)
            if digest(path) != manifest[str(path)]:
                raise RuntimeError(f"Managed file changed: {path}")


def box_present():
    for device in Path("/sys/bus/usb/devices").iterdir():
        try:
            if ((device / "idVendor").read_text().strip(), (device / "idProduct").read_text().strip()) == ("1314", "1521"):
                return True
        except FileNotFoundError:
            continue
    return False


def check_baseline(user, checkout):
    account = pwd.getpwnam(user)
    if account.pw_uid == 0:
        raise RuntimeError("Use the existing non-root FastCarPlay account")
    groups = set(os.getgrouplist(user, account.pw_gid))
    if any(grp.getgrnam(name).gr_gid not in groups for name in ("plugdev", "gpio", "input", "video")):
        raise RuntimeError(f"{user} needs the existing plugdev, gpio, input and video group access")
    special = grp.getgrnam("goggle-uinput")
    if special.gr_mem or special.gr_gid in groups:
        raise RuntimeError("The goggle-uinput group must be reserved for the GPIO service")

    settings = checkout / "conf/settings.txt"
    program = checkout / "out/app"
    command("runuser", "-u", user, "--", "test", "-x", str(program))
    command("runuser", "-u", user, "--", "test", "-r", str(settings))
    values = re.findall(r"(?m)^\s*(vendor-id|product-id)[ \t]*=[ \t]*(\d+)[ \t]*(?:#.*)?$", settings.read_text())
    if sorted(values) != [("product-id", "5409"), ("vendor-id", "4884")]:
        raise RuntimeError("Run the regular CarPlay setup to configure the CCPA USB identifiers")

    for name in ("70-goggle-ccpa.rules", "71-goggle-uinput.rules"):
        existing = RULE_DIR / name
        root_file(existing, 0o644)
        if existing.read_bytes() != (HERE / name).read_bytes():
            raise RuntimeError(f"Existing permission rule differs: {existing}")

    gpio_state = Path(account.pw_dir) / ".local/state/goggle-fastcarplay-gpio"
    directory = gpio_state.lstat()
    if (not stat.S_ISDIR(directory.st_mode) or directory.st_uid != account.pw_uid or
            stat.S_IMODE(directory.st_mode) != 0o700):
        raise RuntimeError(f"Unexpected GPIO prerequisites: {gpio_state}")
    if command("runuser", "-u", user, "--", "cat", str(gpio_state / "group.owned")) != str(special.gr_gid):
        raise RuntimeError("Existing GPIO state does not own the goggle-uinput group")
    if command("runuser", "-u", user, "--", "cat", str(gpio_state / "rule.owned")) != (HERE / "71-goggle-uinput.rules").read_text().strip():
        raise RuntimeError("Existing GPIO state does not own the uinput rule")
    token = command("runuser", "-u", user, "--", "cat", str(gpio_state / "token"))
    if not re.fullmatch(r"[0-9a-f-]{36}", token):
        raise RuntimeError("Existing GPIO ownership token is missing or invalid")
    if Path("/dev/uinput").exists():
        device = Path("/dev/uinput").lstat()
        if (not stat.S_ISCHR(device.st_mode) or device.st_uid != 0 or device.st_gid != special.gr_gid or
                stat.S_IMODE(device.st_mode) != 0o660):
            raise RuntimeError("The current uinput node does not have its expected scoped permissions")
        try:
            os.getxattr("/dev/uinput", "system.posix_acl_access", follow_symlinks=False)
        except OSError as error:
            if error.errno not in (errno.ENODATA, errno.ENOTSUP):
                raise
        else:
            raise RuntimeError("The current uinput node has an unexpected extended ACL")
        access = subprocess.run(("runuser", "-u", user, "--", "test", "-w", "/dev/uinput"))
        if access.returncode != 1:
            raise RuntimeError("Only the GPIO service should have write access to /dev/uinput")
    command("runuser", "-u", user, "--", "/usr/bin/python3", "-c", "import evdev, gpiod")
    return token


def configuration(user, checkout):
    if not re.fullmatch(r"[a-z_][a-z0-9_-]*", user):
        raise RuntimeError("Use a simple Linux user name")
    if not re.fullmatch(r"/[a-zA-Z0-9_./-]+", str(checkout)):
        raise RuntimeError("Use an absolute checkout path without systemd escapes or spaces")
    video = f"""{OWNER_MARKER}
[Unit]
Description=Goggle Lite FastCarPlay
Requires={GPIO}
After={GPIO} systemd-user-sessions.service

[Service]
Type=simple
User={user}
WorkingDirectory={checkout}
Environment=SDL_VIDEODRIVER=KMSDRM
ExecStart={checkout}/out/app {checkout}/conf/settings.txt
Restart=on-failure
RestartSec=2s
"""
    gpio = f"""{OWNER_MARKER}
[Unit]
Description=Goggle Lite FastCarPlay dual-axis GPIO
PartOf={VIDEO}
After=systemd-modules-load.service

[Service]
Type=notify
NotifyAccess=main
User={user}
SupplementaryGroups=goggle-uinput
Environment=GOGGLE_GPIO_Y=1
NoNewPrivileges=yes
ExecStartPre=/usr/bin/udevadm settle --timeout=10
ExecStartPre=/usr/bin/test -w /dev/uinput
ExecStart=/usr/bin/python3 -u {BRIDGE}
TimeoutStartSec=20s
"""
    return {
        UNITS / GPIO: gpio.encode(),
        UNITS / VIDEO: video.encode(),
        MODULE: b"uinput\n",
        BRIDGE: (HERE / "gpio-uinput.py").read_bytes(),
        USB_RULE: (HERE / USB_RULE.name).read_bytes(),
    }


def check_isolated_units():
    listing = command("systemctl", "list-units", "--type=service", "--state=active,activating,reloading,deactivating",
                      "--no-legend", "--plain", "goggle-fastcarplay*.service")
    for line in listing.splitlines():
        if line.split()[0] not in (VIDEO, GPIO):
            raise RuntimeError(f"Stop the active isolated CarPlay service first: {line.split()[0]}")


def stop_manual_units(user, checkout, gpio_token):
    bench = [(VIDEO, str(checkout / "out/app")), (GPIO, f"Goggle Lite GPIO {gpio_token}")]
    transient = []
    for unit, expected in bench:
        fragment = property_of(unit, "FragmentPath")
        if property_of(unit, "DropInPaths"):
            raise RuntimeError(f"Unexpected systemd drop-in for {unit}")
        if not fragment or fragment == str(UNITS / unit):
            continue
        if fragment != f"/run/systemd/transient/{unit}" or property_of(unit, "User") != user:
            raise RuntimeError(f"Unexpected existing service: {unit}")
        field = "ExecStart" if unit == VIDEO else "Description"
        actual = property_of(unit, field)
        if unit == VIDEO:
            argv = f"argv[]={expected} {checkout}/conf/settings.txt ;"
            matches = (f"path={expected} ;" in actual and argv in actual and
                       property_of(unit, "WorkingDirectory") == str(checkout))
        else:
            matches = actual == expected
        if not matches:
            raise RuntimeError(f"Existing service does not match this checkout or GPIO owner: {unit}")
        transient.append(unit)
    for unit in transient:
        command("systemctl", "stop", unit)
        # Reclaim the canonical name once the transient unit has been collected.
        for _ in range(50):
            if not property_of(unit, "FragmentPath"):
                break
            time.sleep(0.1)
        else:
            raise RuntimeError(f"Transient service was not released: {unit}")


def reload_units(user):
    command("systemctl", "daemon-reload")
    for unit in (GPIO, VIDEO):
        if property_of(unit, "FragmentPath") != str(UNITS / unit):
            raise RuntimeError(f"Canonical service did not load from the installed file: {unit}")
        if property_of(unit, "DropInPaths") or property_of(unit, "User") != user:
            raise RuntimeError(f"Unexpected effective configuration for {unit}")


def install(user, checkout):
    check_isolated_units()
    gpio_token = check_baseline(user, checkout)
    content = configuration(user, checkout)
    manifest = {str(path): fingerprint(data) for path, data in content.items()}
    if exists(MANIFEST):
        saved = read_manifest()
        if saved != manifest:
            raise RuntimeError("Installed inputs differ; remove this install before using another version")
        verify_owned_files(saved)
        if all(exists(path) for path in FILES):
            reload_units(user)
            command("udevadm", "control", "--reload-rules")
            return
    else:
        if any(exists(path) for path in FILES):
            raise RuntimeError("An existing service or file conflicts with the installation")
        if box_present():
            raise RuntimeError("Unplug the CarPlay Kit before installing")
        atomic_create(MANIFEST, (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode(), 0o600)

    if box_present():
        raise RuntimeError("Unplug the CarPlay Kit before continuing installation")
    stop_manual_units(user, checkout, gpio_token)
    command("modprobe", "uinput")
    for path in FILES[:-1]:
        if not exists(path):
            atomic_create(path, content[path])
    command("systemd-analyze", "verify", str(UNITS / GPIO), str(UNITS / VIDEO))
    reload_units(user)
    if not exists(USB_RULE):
        atomic_create(USB_RULE, content[USB_RULE])
    command("udevadm", "control", "--reload-rules")


def remove():
    if not exists(MANIFEST):
        if any(exists(path) for path in FILES):
            raise RuntimeError("There are autostart files with no verified ownership record")
        return
    manifest = read_manifest()
    verify_owned_files(manifest)
    USB_RULE.unlink(missing_ok=True)
    command("udevadm", "control", "--reload-rules")
    command("udevadm", "settle", "--timeout=10")
    for unit in (VIDEO, GPIO):
        if property_of(unit, "FragmentPath") == str(UNITS / unit):
            command("systemctl", "stop", unit)
    for path in FILES[:-1]:
        path.unlink(missing_ok=True)
    command("systemctl", "daemon-reload")
    MANIFEST.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    operations = parser.add_subparsers(dest="operation", required=True)
    setup = operations.add_parser("install")
    setup.add_argument("user")
    setup.add_argument("checkout", type=Path)
    operations.add_parser("remove")
    args = parser.parse_args()
    if os.geteuid() != 0:
        parser.error("Use sudo to install or remove systemd and udev configuration")
    os.umask(0o022)
    lock_path = Path("/run/goggle-carplay-autostart.lock")
    fd = os.open(lock_path, os.O_CREAT | os.O_NOFOLLOW | os.O_RDWR, 0o644)
    with os.fdopen(fd, "r+") as lock:
        metadata = os.fstat(fd)
        if not stat.S_ISREG(metadata.st_mode) or metadata.st_uid != 0 or stat.S_IMODE(metadata.st_mode) != 0o644:
            raise RuntimeError(f"Unexpected lock owner, permissions or type: {lock_path}")
        fcntl.flock(lock, fcntl.LOCK_EX)
        if args.operation == "install":
            if not args.checkout.is_absolute():
                parser.error("Use an absolute FastCarPlay checkout path")
            install(args.user, args.checkout.resolve(strict=True))
            print("USB autostart installed. Insert the CarPlay Kit to activate FastCarPlay.")
        else:
            remove()
            print("USB autostart removed. Use the manual bench launchers to restore the session.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        print(f"Goggle CarPlay autostart: {error}", file=sys.stderr)
        sys.exit(1)
