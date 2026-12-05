#!/usr/bin/env sh
set -eu

profile=${AGENT_SYSTEM_PROFILE:-.agent-system/project-profile.json}
if [ ! -f "$profile" ]; then
  echo "Agent system: no project profile at $profile; repository rules remain authoritative."
  exit 0
fi

python3 - "$profile" <<'PY'
import json
import sys

profile = json.load(open(sys.argv[1], encoding="utf-8"))
print(f"Agent system project: {profile['project']}")
print("Human approval gates: " + ", ".join(profile.get("approval_gates", [])))
print("Protected branches: " + ", ".join(profile.get("protected_branches", [])))
PY
