#!/usr/bin/env sh
set -eu

evidence_file=${AGENT_EVIDENCE_FILE:-}
if [ -z "$evidence_file" ]; then
  echo "Reminder: record the commands, results, revision, environment, and unresolved risks."
  exit 0
fi

if [ ! -s "$evidence_file" ]; then
  echo "Evidence file is missing or empty: $evidence_file" >&2
  exit 1
fi

echo "Evidence recorded: $evidence_file"
