#!/usr/bin/env bash

set -u

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
if [ -n "${CLAUDE_PLUGIN_ROOT:-}" ] && [ -d "${CLAUDE_PLUGIN_ROOT}/lib" ]; then
    LIB_PARENT="${CLAUDE_PLUGIN_ROOT}"
else
    LIB_PARENT=$(cd "$SCRIPT_DIR/.." && pwd)
fi
INPUT=$(cat)

HOOK_INPUT=$INPUT PYTHONPATH="$LIB_PARENT${PYTHONPATH:+:$PYTHONPATH}" python3 - <<'PY'
import json
import os
import sys

from lib.escalation import classify


def block(reason):
    print(json.dumps({"decision": "block", "reason": reason}))


raw = os.environ.get("HOOK_INPUT", "")
try:
    action = json.loads(raw)
    result = classify(
        action.get("reversibility"),
        action.get("blast_radius"),
        action.get("confidence"),
        action.get("agents_disagree"),
    )
except Exception as exc:
    block("invalid proposed action: human approval required (%s)" % exc)
    sys.exit(0)

if result.get("decision") == "escalate":
    reasons = ", ".join(result.get("reasons") or [])
    block("human approval required: " + reasons)
PY
