#!/usr/bin/env sh
set -eu

repository_root=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
if [ -n "${AGENT_SYSTEM_PRIVATE_TERMS:-}" ]; then
  python3 "$repository_root/scripts/system_tool.py" scan-input --denylist "$AGENT_SYSTEM_PRIVATE_TERMS"
else
  python3 "$repository_root/scripts/system_tool.py" scan-input
fi
