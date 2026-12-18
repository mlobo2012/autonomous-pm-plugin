#!/usr/bin/env bash

set -eu

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
REPO_ROOT=$(cd "$SCRIPT_DIR/../.." && pwd)
TMP_DIR=$(mktemp -d "${TMPDIR:-/tmp}/autonomous-pm-evidence-gate.XXXXXX")
trap 'rm -rf "$TMP_DIR"' EXIT HUP INT TERM

export AUTONOMOUS_PM_EVIDENCE_STORE="$TMP_DIR/records.jsonl"
export PYTHONDONTWRITEBYTECODE=1

fail() {
    echo "FAIL: $1"
    exit 1
}

REAL_ID=$(PYTHONPATH="$REPO_ROOT${PYTHONPATH:+:$PYTHONPATH}" python3 - <<'PY'
from lib.evidence import add_record

print(add_record("metric", "amplitude://chart/1", "Activation improved.", "strong"))
PY
)

missing_payload='{"tool_input":{"file_path":"decisions/verdict.json","content":"{\"decision_artifact\":true,\"evidence_ids\":[\"ev-999\"]}"}}'
missing_output=$(printf '%s' "$missing_payload" | bash "$REPO_ROOT/hooks/evidence-gate.sh")
case "$missing_output" in
    *block*) ;;
    *) fail "decision artifact with missing evidence id was not blocked" ;;
esac

real_payload=$(printf '{"tool_input":{"file_path":"decisions/verdict.json","content":"{\\"decision_artifact\\":true,\\"evidence_ids\\":[\\"%s\\"]}"}}' "$REAL_ID")
real_output=$(printf '%s' "$real_payload" | bash "$REPO_ROOT/hooks/evidence-gate.sh")
if [ -n "$real_output" ]; then
    fail "decision artifact with real evidence id was blocked: $real_output"
fi

plain_payload='{"tool_input":{"file_path":"notes/research.txt","content":"plain non-decision content"}}'
plain_output=$(printf '%s' "$plain_payload" | bash "$REPO_ROOT/hooks/evidence-gate.sh")
if [ -n "$plain_output" ]; then
    fail "non-decision write produced output: $plain_output"
fi

# Exercise the configured command as Claude does when the plugin path has spaces.
ln -s "$REPO_ROOT" "$TMP_DIR/plugin with spaces"
export CLAUDE_PLUGIN_ROOT="$TMP_DIR/plugin with spaces"
configured_command=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["hooks"]["PreToolUse"][0]["hooks"][0]["command"])' "$REPO_ROOT/hooks/hooks.json")
configured_output=$(printf '%s' "$missing_payload" | sh -c "$configured_command") || fail "configured hook failed with spaces in plugin path"
case "$configured_output" in
    *block*) ;;
    *) fail "configured hook did not block missing evidence" ;;
esac

echo "PASS: evidence gate hook"
