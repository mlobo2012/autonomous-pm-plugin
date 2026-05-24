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

from lib.evidence import verify_citations


def block(reason):
    print(json.dumps({"decision": "block", "reason": reason}))


raw = os.environ.get("HOOK_INPUT", "")
try:
    envelope = json.loads(raw)
except Exception:
    block("invalid hook input")
    sys.exit(0)

tool_input = envelope.get("tool_input") or {}
file_path = str(tool_input.get("file_path") or "")
content = tool_input.get("content", "")

parts = [part for part in file_path.replace("\\", "/").split("/") if part]
is_decision_path = "decisions" in parts

payload = None
content_is_json = False
if isinstance(content, dict):
    payload = content
    content_is_json = True
elif isinstance(content, str):
    try:
        payload = json.loads(content)
        content_is_json = True
    except Exception:
        payload = None

is_decision_content = (
    isinstance(payload, dict)
    and ("evidence_ids" in payload or payload.get("decision_artifact") is True)
)

if not (is_decision_content or is_decision_path):
    sys.exit(0)

if not content_is_json or not isinstance(payload, dict):
    block("decision artifact content must be JSON")
    sys.exit(0)

result = verify_citations(payload)
if not result.get("ok"):
    missing = result.get("missing") or []
    if missing:
        reason = "missing evidence ids: " + ", ".join(missing)
    else:
        reason = "decision artifact must cite existing evidence_ids"
    block(reason)
PY
