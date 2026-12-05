#!/usr/bin/env sh
set -eu

repository_root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
python3 "$repository_root/scripts/system_tool.py" --root "$repository_root" validate
python3 "$repository_root/scripts/system_tool.py" --root "$repository_root" check-drift
