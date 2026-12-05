#!/usr/bin/env sh
set -eu

repository_root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
if [ "$#" -gt 1 ]; then
  echo "usage: $0 [private-denylist-file]" >&2
  exit 2
fi

if [ "$#" -eq 1 ]; then
  python3 "$repository_root/scripts/system_tool.py" --root "$repository_root" audit --denylist "$1"
else
  python3 "$repository_root/scripts/system_tool.py" --root "$repository_root" audit
fi
