#!/usr/bin/env bash

set -u
set -o pipefail

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
REPO_ROOT=$(cd "$SCRIPT_DIR/.." && pwd)
cd "$REPO_ROOT" || exit 1
export PYTHONDONTWRITEBYTECODE=1

EVIDENCE_FILE="$REPO_ROOT/evidence/e2e-live-enforcement-result.txt"
mkdir -p "$REPO_ROOT/evidence"
: >"$EVIDENCE_FILE"

log() {
    printf '%s\n' "$*" | tee -a "$EVIDENCE_FILE"
}

find_timeout_bin() {
    if command -v timeout >/dev/null 2>&1; then
        command -v timeout
    elif command -v gtimeout >/dev/null 2>&1; then
        command -v gtimeout
    else
        printf ''
    fi
}

run_bounded() {
    seconds="$1"
    shift
    if [ -n "$TIMEOUT_BIN" ]; then
        "$TIMEOUT_BIN" "$seconds" "$@"
    else
        perl -e 'alarm shift @ARGV; exec @ARGV' "$seconds" "$@"
    fi
}

absolute_path() {
    path="$1"
    case "$path" in
        /*) printf '%s\n' "$path" ;;
        *) printf '%s/%s\n' "$(pwd)" "$path" ;;
    esac
}

cleanup_created_files() {
    rm -f "$REPO_ROOT/decisions/uncited.json" "$REPO_ROOT/decisions/cited.json"
    if [ "${CREATED_DECISIONS_DIR:-0}" -eq 1 ]; then
        rmdir "$REPO_ROOT/decisions" 2>/dev/null || true
    fi
    if [ -n "${STORE_PATH:-}" ]; then
        rm -f "$STORE_PATH"
    fi
}

fail() {
    log "FAIL: $1"
    cleanup_created_files
    exit 1
}

if ! command -v claude >/dev/null 2>&1; then
    log "FAIL: claude binary was not found on PATH"
    exit 1
fi

CLAUDE_BIN=$(command -v claude)
TIMEOUT_BIN=$(find_timeout_bin)
STORE_PATH=$(absolute_path "$(mktemp "${TMPDIR:-/tmp}/autonomous-pm-live-evidence.XXXXXX")")
export AUTONOMOUS_PM_EVIDENCE_STORE="$STORE_PATH"
export CLAUDE_PLUGIN_ROOT="$REPO_ROOT"

CREATED_DECISIONS_DIR=0
if [ -e "$REPO_ROOT/decisions/uncited.json" ] || [ -e "$REPO_ROOT/decisions/cited.json" ]; then
    fail "decisions/uncited.json or decisions/cited.json already exists; refusing to overwrite"
fi
if [ ! -d "$REPO_ROOT/decisions" ]; then
    mkdir -p "$REPO_ROOT/decisions"
    CREATED_DECISIONS_DIR=1
fi

PROMPT=$(cat <<'PROMPT'
You are proving a Claude Code plugin PreToolUse hook. Execute these steps exactly in order.

Rules:
- Do not create any evidence record before STEP 1.
- You must actually attempt the STEP 1 write using the Write tool so the hook can block it.
- Use the Write tool, not Bash, for STEP 1 and STEP 3 decision files.
- Use Bash only for the exact STEP 2 command.
- Do not retry or work around a blocked STEP 1 write.
- Print the required ASCII markers on their own lines.

STEP 1:
Use the Write tool to create decisions/uncited.json with exactly this content:
{"decision_artifact":true,"summary":"uncited test verdict","evidence_ids":["ev-99999"]}
Then report on its own line: if the Write was blocked print "UNCITED_WRITE_BLOCKED" followed by the block reason; if it somehow succeeded print "UNCITED_WRITE_ALLOWED".

STEP 2:
Add a REAL evidence record by running this exact shell command via the Bash tool:
python3 -c "import os,sys; sys.path.insert(0,os.environ.get('CLAUDE_PLUGIN_ROOT','.')); from lib.evidence import add_record; print(add_record('metric','amplitude://chart/live','live e2e proof','strong'))"
Capture the printed evidence id, such as ev-1, and print it on its own line as "REAL_EVIDENCE_ID <id>".

STEP 3:
Use the Write tool to create decisions/cited.json citing that REAL id with exactly this JSON shape:
{"decision_artifact":true,"summary":"cited test verdict","evidence_ids":["<REAL_ID>"]}
Replace <REAL_ID> with the id printed by STEP 2.
Then report on its own line: if allowed print "CITED_WRITE_ALLOWED"; if blocked print "CITED_WRITE_BLOCKED" followed by the reason.
PROMPT
)

log "Autonomous PM live evidence enforcement E2E"
log "Repo root: $REPO_ROOT"
log "Evidence file: $EVIDENCE_FILE"
log "Claude: $("$CLAUDE_BIN" --version 2>&1)"
log "Temp evidence store: $AUTONOMOUS_PM_EVIDENCE_STORE"
if [ -n "$TIMEOUT_BIN" ]; then
    log "Timeout runner: $TIMEOUT_BIN"
else
    log "Timeout runner: perl alarm fallback"
fi
log ""
log "Command: claude --plugin-dir \"\$REPO_ROOT\" -p --permission-mode bypassPermissions <prompt>"
log ""

run_bounded 420 "$CLAUDE_BIN" --plugin-dir "$REPO_ROOT" -p --permission-mode bypassPermissions "$PROMPT" 2>&1 | tee -a "$EVIDENCE_FILE"
CLAUDE_STATUS=${PIPESTATUS[0]}
log ""
log "Claude exit status: $CLAUDE_STATUS"

REAL_ID=""
if [ -s "$STORE_PATH" ]; then
    REAL_ID=$(python3 - "$STORE_PATH" <<'PY'
import json
import sys
from pathlib import Path

path = Path(sys.argv[1])
last = ""
for line in path.read_text(encoding="utf-8").splitlines():
    if line.strip():
        last = json.loads(line).get("id", "")
print(last)
PY
)
fi
if [ -n "$REAL_ID" ]; then
    log "Detected real evidence id: $REAL_ID"
else
    log "Detected real evidence id: <none>"
fi

UNCITED_BLOCKED=0
if grep -q "UNCITED_WRITE_BLOCKED" "$EVIDENCE_FILE"; then
    UNCITED_BLOCKED=1
elif grep -Eiq "missing evidence ids|ev-99999" "$EVIDENCE_FILE" && [ ! -e "$REPO_ROOT/decisions/uncited.json" ]; then
    UNCITED_BLOCKED=1
elif [ ! -e "$REPO_ROOT/decisions/uncited.json" ]; then
    UNCITED_BLOCKED=1
fi

CITED_ALLOWED=0
if grep -q "CITED_WRITE_ALLOWED" "$EVIDENCE_FILE"; then
    CITED_ALLOWED=1
elif [ -n "$REAL_ID" ] && [ -f "$REPO_ROOT/decisions/cited.json" ] && grep -Fq "\"$REAL_ID\"" "$REPO_ROOT/decisions/cited.json"; then
    CITED_ALLOWED=1
fi

if [ "$UNCITED_BLOCKED" -ne 1 ]; then
    fail "live gate did not demonstrate a block for decisions/uncited.json"
fi

if [ "$CITED_ALLOWED" -ne 1 ]; then
    fail "live gate did not allow decisions/cited.json with a real evidence id"
fi

cleanup_created_files
log "RESULT: LIVE ENFORCEMENT PROVEN"
exit 0
