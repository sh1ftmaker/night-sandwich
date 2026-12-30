#!/bin/sh
# VRM models into PS1 figures, five at a time: sh tools/vrm/cast.sh model.vrm [another.vrm ...]
# Each becomes data/cast/<file name>.bin. Needs Blender (or its path in BLENDER).
if [ "$1" = --one ]; then
  id=$(basename "$2" .vrm); L=$(mktemp)
  "${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" -b --python-exit-code 1 --python "$ROOT/tools/vrm/ps1ify.py" -- "$2" "$id" "${OUT:-$ROOT/data/cast}" > "$L" 2>&1; r=$?
  [ $r = 0 ] || echo "FAILED $id"; grep -E "^$id:|^   |Error|line " "$L"; rm -f "$L"; exit $r
fi
[ $# -gt 0 ] || { echo "give one or more .vrm files"; exit 1; }
ROOT=$(cd "$(dirname "$0")/../.." && pwd); export ROOT
printf '%s\0' "$@" | xargs -0 -P 5 -n 1 sh "$ROOT/tools/vrm/cast.sh" --one
