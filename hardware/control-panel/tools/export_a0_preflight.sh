#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 || $# -gt 2 ]]; then
    printf 'Usage: %s OUTPUT_DIRECTORY [KICAD_CLI]\n' "$0" >&2
    exit 2
fi

output="$1"
cli="${2:-kicad-cli}"
project="$(cd "$(dirname "$0")/../prototype-a0" && pwd)"
stage="$(mktemp -d "${TMPDIR:-/tmp}/goggle-a0-preflight.XXXXXX")"
trap 'rm -rf "$stage"' EXIT
source="$stage/project"
mkdir -p "$source"
cp -R "$project/." "$source/"
layers='F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts'

for name in panel pi-adapter; do
    board="$source/$name.kicad_pcb"
    files="$output/$name"
    mkdir -p "$files"
    "$cli" sch erc --severity-all --exit-code-violations \
        -o "$output/$name-erc.rpt" "$source/$name.kicad_sch"
    "$cli" pcb drc --schematic-parity --format json --severity-all --exit-code-violations \
        -o "$output/$name-drc.json" "$board"
    "$cli" pcb export gerbers --layers "$layers" --precision 6 --output "$files/" "$board"
    "$cli" pcb export drill --format excellon --excellon-separate-th --excellon-units mm \
        --drill-origin absolute --output "$files/" "$board"
done
