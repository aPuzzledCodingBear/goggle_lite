#!/usr/bin/env bash
set -euo pipefail

die() { printf 'Goggle GPIO: %s\n' "$*" >&2; exit 1; }

action=${1:-start}
[[ $# -le 1 && $EUID != 0 ]] || die "Run as the bench user: bash run-gpio.sh [start|stop|restart|disable]"
case "$action" in
    start|stop|restart|disable) ;;
    *) die "Unknown action: $action" ;;
esac

here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
unit=goggle-fastcarplay-gpio.service
group=goggle-uinput
node=/dev/uinput
sysnode=/sys/class/misc/uinput
module=/sys/module/uinput
rule=/etc/udev/rules.d/71-goggle-uinput.rules
state=${XDG_STATE_HOME:-"$HOME/.local/state"}/goggle-fastcarplay-gpio
user=$(id -un)
migration_lock=/run/goggle-carplay-autostart.lock
if [[ -f "$migration_lock" ]]; then
    exec 8<"$migration_lock"
    flock -s 8
fi

fragment=$(systemctl show "$unit" -p FragmentPath --value)
if [[ "$fragment" == "/etc/systemd/system/$unit" ]]; then
    [[ ! -L "$fragment" && $(stat -c %u -- "$fragment") == 0 ]] &&
        grep -Fxq '# Managed by Goggle Lite CarPlay USB autostart' "$fragment" &&
        [[ $(systemctl show "$unit" -p User --value) == "$user" ]] ||
        die "Conflicting installed service: $unit"
    case "$action" in
        disable) die "Remove CarPlay USB autostart before disabling the shared GPIO setup." ;;
        stop) sudo systemctl stop "$unit"; exit ;;
        start|restart)
            [[ ${GOGGLE_GPIO_Y:-1} == 1 ]] || die "CarPlay USB autostart uses both axes."
            video=goggle-fastcarplay-bench.service
            if [[ "$action" == restart ]] && systemctl is-active --quiet "$video"; then
                sudo systemctl restart "$video"
            else
                sudo systemctl "$action" "$unit"
            fi
            systemctl is-active "$unit"
            exit ;;
    esac
fi
umask 077
mkdir -p -- "$state"
[[ -d "$state" && -O "$state" && ! -L "$state" ]] || die "Unsafe state directory: $state"
[[ $(stat -c %a -- "$state") == 700 ]] || die "State directory must have mode 0700: $state"
exec 9>"$state/lock"
flock -n 9 || die "Another GPIO setup is active."
read -r boot_id < /proc/sys/kernel/random/boot_id
[[ "$boot_id" =~ ^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$ ]] ||
    die "Could not identify the current kernel boot."

module_fingerprint() {
    local fingerprint
    [[ -d "$module" ]] || return 1
    fingerprint=$(stat -c '%d:%i' -- "$module") || return 1
    [[ "$fingerprint" =~ ^[0-9]+:[0-9]+$ ]] || return 1
    printf '%s %s\n' "$boot_id" "$fingerprint"
}

own_loaded_module() {
    local fingerprint
    [[ -f "$state/module.owned" && ! -L "$state/module.owned" ]] || return 1
    fingerprint=$(module_fingerprint) || return 1
    [[ $(cat "$state/module.owned") == "$fingerprint" ]]
}

load_module_if_needed() {
    [[ ! -d "$module" ]] || return 0
    if sudo modprobe --first-time uinput; then
        local fingerprint
        loaded_here=1
        fingerprint=$(module_fingerprint) || die "The loaded uinput module is missing from sysfs."
        printf '%s\n' "$fingerprint" > "$state/module.owned"
    elif [[ ! -d "$module" ]]; then
        die "Could not load the uinput module."
    fi
}

load_state() {
    systemctl show "$unit" -p LoadState --value
}

owned_unit() {
    [[ -f "$state/token" && $(systemctl show "$unit" -p Description --value) == "Goggle Lite GPIO $(cat "$state/token")" ]]
}

group_gid() {
    local entry
    entry=$(getent group "$group") || return 1
    local name password gid members
    IFS=: read -r name password gid members <<< "$entry"
    [[ "$name" == "$group" && "$gid" =~ ^[0-9]+$ && -z "$members" ]] || return 1
    printf '%s\n' "$gid"
}

node_identity() {
    [[ -c "$node" && ! -L "$node" ]] || return 1
    stat -c '%Hr:%Lr' -- "$node"
}

node_permissions() {
    stat -c '%u:%g:%a' -- "$node"
}

no_extended_acl() {
    /usr/bin/python3 - "$node" <<'PY'
import errno
import os
import sys

try:
    os.getxattr(sys.argv[1], "system.posix_acl_access", follow_symlinks=False)
except OSError as error:
    if error.errno not in (errno.ENODATA, errno.ENOTSUP):
        raise
else:
    sys.exit("An existing uinput ACL requires a separate permission migration.")
PY
}

ordinary_access_denied() {
    /usr/bin/python3 - "$node" <<'PY'
import os
import sys

try:
    fd = os.open(sys.argv[1], os.O_WRONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
except PermissionError:
    pass
else:
    os.close(fd)
    sys.exit("Ordinary bench process unexpectedly opened /dev/uinput.")
PY
}

reload_rule() {
    sudo udevadm control --reload-rules &&
        sudo udevadm trigger --action=change --subsystem-match=misc --sysname-match=uinput --settle
}

stop_bridge() {
    local status attempt
    status=$(load_state) || return 1
    if [[ "$status" != not-found ]]; then
        owned_unit || { printf 'Conflicting systemd unit: %s\n' "$unit" >&2; return 1; }
        sudo systemctl stop "$unit" || return 1
        for attempt in {1..30}; do
            status=$(load_state) || return 1
            [[ "$status" == not-found ]] && return 0
            sleep 0.1
        done
        printf 'Systemd has not released %s. Retry once it is collected.\n' "$unit" >&2
        return 1
    fi
}

restore_node() {
    local baseline_identity=$1 baseline_permissions=$2
    if [[ "$baseline_identity" == absent ]]; then
        [[ ! -e "$node" && ! -L "$node" ]] || {
            printf 'Expected the initially absent uinput node to disappear.\n' >&2
            return 1
        }
        return 0
    fi
    [[ "$baseline_identity" =~ ^[0-9]+:[0-9]+$ &&
        "$baseline_permissions" =~ ^[0-9]+:[0-9]+:[0-7]{3,4}$ ]] || return 1

    local major minor uid gid mode
    IFS=: read -r major minor <<< "$baseline_identity"
    IFS=: read -r uid gid mode <<< "$baseline_permissions"
    if [[ ! -e "$node" && ! -L "$node" ]]; then
        sudo mknod -m "$mode" "$node" c "$major" "$minor" || return 1
    fi
    [[ $(node_identity) == "$baseline_identity" ]] || {
        printf 'The current uinput node has a different device identity.\n' >&2
        return 1
    }
    no_extended_acl || return 1
    if [[ $(node_permissions) != "$baseline_permissions" ]]; then
        sudo chown -- "$uid:$gid" "$node" && sudo chmod -- "$mode" "$node" || return 1
    fi
    [[ $(node_permissions) == "$baseline_permissions" ]] &&
        no_extended_acl &&
        ordinary_access_denied
}

rollback_existing_start() {
    stop_bridge || return 1
    if (( loaded_here )); then
        own_loaded_module || return 1
        sudo rmmod uinput || return 1
        rm -- "$state/module.owned" || return 1
        restore_node "$resume_identity" "$resume_permissions" || return 1
    elif [[ -n "$resume_identity" && "$resume_identity" != absent &&
        $(node_identity) == "$resume_identity" && $(node_permissions) == "0:$resume_gid:660" ]]; then
        restore_node "$resume_identity" "$resume_permissions" || return 1
    fi
}

disable_setup() {
    stop_bridge || return 1
    [[ -f "$state/node.before" ]] || return 0

    local tmp= baseline_identity baseline_permissions current_permissions expected_gid
    read -r baseline_identity baseline_permissions < "$state/node.before" || return 1
    expected_gid=$(cat "$state/group.owned" 2>/dev/null || true)
    if [[ -f "$state/rule.tmp" ]]; then
        tmp=$(cat "$state/rule.tmp") || return 1
        [[ "$tmp" =~ ^/etc/udev/rules\.d/\.goggle-uinput\.[a-zA-Z0-9]{8}$ ]] || return 1
        # The shared inode identifies our rule if setup stopped before recording it.
        if [[ ! -e "$state/rule.owned" && ! -L "$rule" && -f "$state/rule.staged" &&
            -n "$tmp" && "$rule" -ef "$tmp" ]]; then
            mv -- "$state/rule.staged" "$state/rule.owned" || return 1
        fi
    fi
    if [[ -f "$state/rule.owned" && ( -e "$rule" || -L "$rule" ) ]]; then
        [[ ! -L "$rule" ]] && cmp -s "$state/rule.owned" "$rule" || {
            printf 'Installed uinput rule changed; resolve before disabling: %s\n' "$rule" >&2
            return 1
        }
        sudo rm -- "$rule" || return 1
    fi
    if [[ -n "$tmp" ]]; then
        sudo rm -f -- "$tmp" || return 1
    fi
    if [[ -f "$state/rule.owned" || -f "$state/module.owned" ]]; then
        reload_rule || return 1
    fi
    if own_loaded_module; then
        sudo rmmod uinput || {
            printf 'uinput still has a user. Stop it and retry disable.\n' >&2
            return 1
        }
    fi
    if [[ -f "$state/rule.owned" || -f "$state/module.owned" ]]; then
        if [[ -d "$module" ]]; then
            # A module owned by another process or another boot must remain loaded.
            current_permissions=$(node_permissions) || return 1
            if [[ "$baseline_identity" == absent && "$current_permissions" == "0:$expected_gid:660" ]]; then
                printf 'Externally loaded uinput has our permissions but no saved node baseline. Resolve before disabling.\n' >&2
                return 1
            elif [[ "$baseline_identity" != absent &&
                ( "$current_permissions" == "0:$expected_gid:660" || "$current_permissions" == "$baseline_permissions" ) ]]; then
                restore_node "$baseline_identity" "$baseline_permissions" || return 1
            else
                ordinary_access_denied || return 1
            fi
        else
            restore_node "$baseline_identity" "$baseline_permissions" || return 1
        fi
    fi
    if [[ -f "$state/group.owned" ]] && getent group "$group" >/dev/null; then
        [[ $(group_gid) == "$(cat "$state/group.owned")" ]] || {
            printf 'The uinput group has changed; inspect it before disabling.\n' >&2
            return 1
        }
        sudo groupdel "$group" || return 1
    fi
    rm -f -- "$state/node.before" "$state/rule.owned" "$state/rule.tmp" "$state/rule.staged" \
        "$state/module.owned" "$state/group.owned" "$state/token"
}

wait_ready() {
    local invocation node_path properties attempt
    invocation=$(systemctl show "$unit" -p InvocationID --value) || return 1
    [[ "$invocation" =~ ^[0-9a-f]{32}$ ]] || return 1
    for attempt in {1..40}; do
        systemctl is-active --quiet "$unit" || return 1
        node_path=$(journalctl -b "_SYSTEMD_INVOCATION_ID=$invocation" -o cat --no-pager 2>/dev/null |
            sed -nE 's|^READY (/dev/input/event[0-9]+)$|\1|p' | tail -n 1) || return 1
        if [[ -n "$node_path" && -c "$node_path" && -r "$node_path" ]]; then
            properties=$(udevadm info --query=property --name="$node_path") || return 1
            if grep -qx 'ID_INPUT_KEY=1' <<< "$properties"; then
                printf 'GPIO keyboard ready on %s\n' "$node_path"
                return 0
            fi
        fi
        sleep 0.25
    done
    return 1
}

install_rule() {
    local tmp
    cp -- "$here/71-goggle-uinput.rules" "$state/rule.staged"
    tmp=$(sudo mktemp -p /etc/udev/rules.d .goggle-uinput.XXXXXXXX)
    printf '%s\n' "$tmp" > "$state/rule.tmp"
    sudo install -m 0644 -- "$state/rule.staged" "$tmp"
    # Hard-link creation within /etc fails atomically if the destination exists.
    sudo ln -T -- "$tmp" "$rule" || die "Could not install $rule without replacing another file."
    mv -- "$state/rule.staged" "$state/rule.owned"
    sudo rm -- "$tmp"
    rm -- "$state/rule.tmp"
}

case "$action" in
    stop) stop_bridge || die "Could not stop the GPIO service."; exit ;;
    disable) disable_setup || die "GPIO rollback is incomplete. Retry after resolving the reported conflict."; exit ;;
    restart) stop_bridge || die "Could not stop the GPIO service before restart." ;;
esac

case "${GOGGLE_GPIO_TRACE:-0}" in
    0|1) ;;
    *) die "GOGGLE_GPIO_TRACE must be 0 or 1." ;;
esac
case "${GOGGLE_GPIO_Y:-0}" in
    0|1) ;;
    *) die "GOGGLE_GPIO_Y must be 0 or 1." ;;
esac
[[ -f "$here/gpio-uinput.py" ]] || die "Missing gpio-uinput.py beside the launcher."
/usr/bin/python3 -c 'import evdev, gpiod' || die "Install python3-evdev and python3-libgpiod."
[[ -c /dev/gpiochip0 && -r /dev/gpiochip0 && -w /dev/gpiochip0 ]] || die "The bench user needs GPIO access."
status=$(load_state) || die "Unable to query the systemd unit."
if [[ "$status" != not-found ]]; then
    owned_unit || die "Conflicting systemd unit: $unit"
    if [[ "${GOGGLE_GPIO_Y+x}" == x ]]; then
        environment=$(systemctl show "$unit" -p Environment --value)
        active_y=0
        if [[ " $environment " == *" GOGGLE_GPIO_Y=1 "* ]]; then active_y=1; fi
        [[ "$active_y" == "${GOGGLE_GPIO_Y:-0}" ]] || die "Run restart to change the Y-axis setting."
    fi
    wait_ready || die "Existing GPIO unit is not ready. Check journalctl -u $unit."
    exit
fi

start_bridge() {
    local gid identity permissions token
    loaded_here=0
    if [[ -f "$state/node.before" ]]; then
        [[ -f "$state/token" && -f "$state/group.owned" && -f "$state/rule.owned" ]] ||
            die "Previous GPIO setup is incomplete. Run disable, then retry."
        [[ $(group_gid) == "$(cat "$state/group.owned")" && ! -L "$rule" ]] &&
            cmp -s "$state/rule.owned" "$rule" &&
            cmp -s "$here/71-goggle-uinput.rules" "$rule" ||
            die "GPIO setup resources changed. Inspect them or run disable before retrying."
        resume_gid=$(cat "$state/group.owned")
        resume_identity=absent
        resume_permissions=-
        if [[ -e "$node" || -L "$node" ]]; then
            resume_identity=$(node_identity) || die "Unexpected uinput node type."
            resume_permissions=$(node_permissions) || die "Could not read uinput permissions."
            no_extended_acl || die "Cannot safely restore the current uinput ACL."
            read -r identity permissions < "$state/node.before" || die "Missing uinput baseline."
            [[ "$resume_permissions" == "0:$resume_gid:660" ||
                "$resume_permissions" == "$permissions" ]] ||
                die "Current uinput permissions conflict with the existing GPIO setup."
        elif [[ -d "$sysnode" ]]; then
            die "The registered uinput driver is missing its device node."
        fi
        trap 'result=$?; if (( result != 0 )); then rollback_existing_start || printf "GPIO restart cleanup incomplete. Run disable after checking the reported error.\n" >&2; fi' EXIT
    else
        if getent group "$group" >/dev/null || [[ -e "$rule" || -L "$rule" ]]; then
            die "Existing group or rule conflicts with GPIO enablement."
        fi
        if [[ -e "$node" || -L "$node" ]]; then
            identity=$(node_identity) || die "Unexpected uinput node type."
            permissions=$(node_permissions)
            no_extended_acl || die "Cannot safely restore the original uinput ACL."
            if [[ "$permissions" == *:600 ]]; then
                ordinary_access_denied || die "Ordinary access is already enabled."
            else
                [[ ! -w "$node" ]] || die "Ordinary access is already enabled."
            fi
        else
            [[ ! -d "$sysnode" ]] || die "The registered uinput driver is missing its device node."
            identity=absent
            permissions=-
        fi
        read -r token < /proc/sys/kernel/random/uuid
        printf '%s\n' "$token" > "$state/token"
        printf '%s %s\n' "$identity" "$permissions" > "$state/node.before"
        trap 'result=$?; if (( result != 0 )); then disable_setup || printf "GPIO rollback incomplete. Run disable after checking the reported error.\n" >&2; fi' EXIT
        printf '%s\n' pending > "$state/group.owned"
        if ! sudo groupadd --system "$group"; then
            rm -- "$state/group.owned"
            die "Could not create an unshared uinput group."
        fi
        gid=$(group_gid) || die "Could not verify ownership of the new uinput group."
        printf '%s\n' "$gid" > "$state/group.owned"
        install_rule
    fi

    load_module_if_needed
    gid=$(group_gid) || die "Missing or changed uinput group."
    [[ -d "$sysnode" ]] || die "uinput does not have a live sysfs device."
    reload_rule || die "Unable to refresh the uinput device rule."
    local device_path sys_identity
    device_path=$(udevadm info --query=path --name="$node") || die "uinput is not a live udev device."
    sys_identity=$(cat "$sysnode/dev")
    [[ "$device_path" == /devices/virtual/misc/uinput && $(node_identity) == "$sys_identity" ]] ||
        die "Unexpected sysfs identity for uinput."
    [[ $(node_permissions) == "0:$gid:660" ]] || die "uinput rule did not set the expected permissions."
    ordinary_access_denied || die "The ordinary bench process already has uinput write access."
    if ! sudo systemd-run --unit="$unit" --collect --uid="$user" \
        --description="Goggle Lite GPIO $(cat "$state/token")" \
        --property="SupplementaryGroups=$group" --property=NoNewPrivileges=yes \
        --setenv="GOGGLE_GPIO_TRACE=${GOGGLE_GPIO_TRACE:-0}" \
        --setenv="GOGGLE_GPIO_Y=${GOGGLE_GPIO_Y:-0}" \
        /usr/bin/python3 -u "$here/gpio-uinput.py"; then
        stop_bridge || true
        die "Unable to start $unit."
    fi
    if ! wait_ready; then
        stop_bridge || true
        die "GPIO keyboard did not become ready. Check journalctl -u $unit."
    fi
    trap - EXIT
}

start_bridge
