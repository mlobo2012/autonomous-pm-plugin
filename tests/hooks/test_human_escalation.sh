#!/usr/bin/env bash

set -eu

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
REPO_ROOT=$(cd "$SCRIPT_DIR/../.." && pwd)
TMP_DIR=$(mktemp -d "${TMPDIR:-/tmp}/autonomous-pm-human-escalation.XXXXXX")
trap 'rm -rf "$TMP_DIR"' EXIT HUP INT TERM

export AUTONOMOUS_PM_EVIDENCE_STORE="$TMP_DIR/records.jsonl"
export PYTHONDONTWRITEBYTECODE=1

fail() {
    echo "FAIL: $1"
    exit 1
}

escalate_payload='{"reversibility":"irreversible","blast_radius":0.1,"confidence":0.95,"agents_disagree":false}'
escalate_output=$(printf '%s' "$escalate_payload" | bash "$REPO_ROOT/hooks/human-escalation.sh")
case "$escalate_output" in
    *block*) ;;
    *) fail "irreversible action was not blocked" ;;
esac

auto_payload='{"reversibility":"reversible","blast_radius":0.1,"confidence":0.95,"agents_disagree":false}'
auto_output=$(printf '%s' "$auto_payload" | bash "$REPO_ROOT/hooks/human-escalation.sh")
if [ -n "$auto_output" ]; then
    fail "auto-class action produced output: $auto_output"
fi

echo "PASS: human escalation hook"
