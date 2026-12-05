#!/usr/bin/env sh
set -eu

repository_root=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
profile=${AGENT_SYSTEM_PROFILE:-.agent-system/project-profile.json}
if [ ! -f "$profile" ]; then
  echo "Missing project profile: $profile" >&2
  exit 2
fi

python3 "$repository_root/scripts/system_tool.py" guard-command --profile "$profile" "$@"
