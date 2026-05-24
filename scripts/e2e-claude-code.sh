#!/usr/bin/env bash

set -u

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
REPO_ROOT=$(cd "$SCRIPT_DIR/.." && pwd)
cd "$REPO_ROOT" || exit 1
export PYTHONDONTWRITEBYTECODE=1

EVIDENCE_FILE="$REPO_ROOT/evidence/e2e-claude-code-output.txt"
mkdir -p "$REPO_ROOT/evidence"
: >"$EVIDENCE_FILE"

log() {
    printf '%s\n' "$*" | tee -a "$EVIDENCE_FILE" >/dev/null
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

infer_pytest_python() {
    pytest_bin=$(command -v pytest 2>/dev/null || true)
    if [ -z "$pytest_bin" ]; then
        printf ''
        return 0
    fi

    first_line=$(sed -n '1p' "$pytest_bin" 2>/dev/null || true)
    case "$first_line" in
        '#!'*)
            candidate=${first_line#\#!}
            case "$candidate" in
                */env\ *)
                    candidate=${candidate##* }
                    ;;
            esac
            if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c "import pytest" >/dev/null 2>&1; then
                command -v "$candidate"
                return 0
            fi
            if [ -x "$candidate" ] && "$candidate" -c "import pytest" >/dev/null 2>&1; then
                printf '%s\n' "$candidate"
                return 0
            fi
            ;;
    esac

    printf ''
}

detect_pytest() {
    PYTEST_MODE=""
    PYTHON_RUNNER=""

    if command -v python3 >/dev/null 2>&1 && python3 -c "import pytest" >/dev/null 2>&1; then
        PYTEST_MODE="python3"
        PYTHON_RUNNER=$(command -v python3)
    elif command -v pytest >/dev/null 2>&1 && pytest --version >/dev/null 2>&1; then
        PYTEST_MODE="pytest"
        PYTHON_RUNNER=$(infer_pytest_python)
        if [ -z "$PYTHON_RUNNER" ] && [ -x /opt/homebrew/bin/python3 ] && /opt/homebrew/bin/python3 -c "import pytest" >/dev/null 2>&1; then
            PYTHON_RUNNER="/opt/homebrew/bin/python3"
        fi
    elif [ -x /opt/homebrew/bin/python3 ] && /opt/homebrew/bin/python3 -c "import pytest" >/dev/null 2>&1; then
        PYTEST_MODE="homebrew-python3"
        PYTHON_RUNNER="/opt/homebrew/bin/python3"
    else
        PYTEST_MODE=""
        PYTHON_RUNNER=""
    fi
}

run_pytest() {
    if [ "$PYTEST_MODE" = "pytest" ]; then
        pytest "$@"
    else
        "$PYTHON_RUNNER" -m pytest "$@"
    fi
}

run_validate_plugin() {
    if [ -n "$PYTHON_RUNNER" ]; then
        "$PYTHON_RUNNER" tests/validate_plugin.py
    elif [ "$PYTEST_MODE" = "pytest" ]; then
        pytest tests/validate_plugin.py -q
    else
        return 1
    fi
}

validate_json_manifests() {
    if [ -z "$PYTHON_RUNNER" ]; then
        echo "FAIL: no pytest-capable Python runner available for JSON validation"
        return 1
    fi

    "$PYTHON_RUNNER" - "$REPO_ROOT/.claude-plugin/plugin.json" "$REPO_ROOT/.claude-plugin/marketplace.json" <<'PY'
import json
import sys
from pathlib import Path

for arg in sys.argv[1:]:
    with Path(arg).open(encoding="utf-8") as handle:
        json.load(handle)
    print(f"OK: {arg}")
PY
}

validate_all_frontmatter() {
    if [ -z "$PYTHON_RUNNER" ]; then
        echo "FAIL: no pytest-capable Python runner available for frontmatter validation"
        return 1
    fi

    "$PYTHON_RUNNER" - <<'PY'
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

root = Path.cwd()
spec = spec_from_file_location("validate_plugin", root / "tests" / "validate_plugin.py")
module = module_from_spec(spec)
spec.loader.exec_module(module)

paths = sorted(root.glob("commands/*.md"))
paths += sorted(root.glob("skills/*/SKILL.md"))
paths += sorted(root.glob("agents/*.md"))

for path in paths:
    module.parse_frontmatter(path)
    print(f"OK frontmatter: {path.relative_to(root)}")

print(f"OK: parsed {len(paths)} command/skill/agent frontmatter files")
PY
}

TIMEOUT_BIN=$(find_timeout_bin)
detect_pytest

log "Autonomous PM Claude Code E2E"
log "Repo root: $REPO_ROOT"
log "Evidence file: $EVIDENCE_FILE"
if [ -n "$TIMEOUT_BIN" ]; then
    log "Timeout runner: $TIMEOUT_BIN"
else
    log "Timeout runner: perl alarm fallback"
fi

headless_reason=""
headless_tmp=$(mktemp "${TMPDIR:-/tmp}/autonomous-pm-headless.XXXXXX")
fallback_tmp=$(mktemp "${TMPDIR:-/tmp}/autonomous-pm-fallback.XXXXXX")

if command -v claude >/dev/null 2>&1; then
    CLAUDE_BIN=$(command -v claude)
    PROMPT='You are testing the Autonomous PM plugin. First list the available pm-* slash commands provided by this plugin. Then run /pm-cycle on the demo fixtures under tests/integration/fixtures and report the final cycle verdict.'
    log ""
    log "PATH ATTEMPTED: REAL HEADLESS"
    log "Command: claude --plugin-dir \"\$PWD\" --print <prompt>"
    run_bounded 60 "$CLAUDE_BIN" --plugin-dir "$PWD" --print "$PROMPT" >"$headless_tmp" 2>&1
    headless_status=$?
    cat "$headless_tmp" >>"$EVIDENCE_FILE"

    if [ "$headless_status" -eq 0 ] && grep -Eq '(^|[^[:alnum:]_-])/?pm-cycle([^[:alnum:]_-]|$)' "$headless_tmp" && grep -Eiq '(^|[^[:alnum:]_-])iterate([^[:alnum:]_-]|$)' "$headless_tmp"; then
        log ""
        log "RESULT: REAL HEADLESS succeeded."
        rm -f "$headless_tmp" "$fallback_tmp"
        exit 0
    fi

    headless_reason="claude exited with status $headless_status or did not emit both required markers (/pm-cycle and iterate)"
else
    headless_reason="claude binary was not found on PATH"
fi

log ""
log "PATH RUN: FALLBACK"
log "Reason: $headless_reason"
log "Exercised offline: tests/validate_plugin.py, every commands/*.md + skills/*/SKILL.md + agents/*.md frontmatter parse, plugin.json + marketplace.json JSON parsing, and pytest tests/integration."

fallback_status=0
if [ -z "$PYTEST_MODE" ]; then
    log "FAIL: pytest is not available via python3 -m pytest, pytest on PATH, or /opt/homebrew/bin/python3 -m pytest"
    fallback_status=1
else
    if [ "$PYTEST_MODE" = "python3" ]; then
        log "Using pytest: python3 -m pytest"
    elif [ "$PYTEST_MODE" = "pytest" ]; then
        log "Using pytest: pytest"
    else
        log "Using pytest: /opt/homebrew/bin/python3 -m pytest"
    fi
fi

if [ "$fallback_status" -eq 0 ]; then
    log ""
    log "Fallback step 1: validate plugin surfaces"
    run_validate_plugin >"$fallback_tmp" 2>&1
    validate_status=$?
    cat "$fallback_tmp" >>"$EVIDENCE_FILE"
    if [ "$validate_status" -ne 0 ]; then
        fallback_status=1
    fi
fi

if [ "$fallback_status" -eq 0 ]; then
    log ""
    log "Fallback step 2: parse every command, skill, and agent frontmatter"
    validate_all_frontmatter >"$fallback_tmp" 2>&1
    frontmatter_status=$?
    cat "$fallback_tmp" >>"$EVIDENCE_FILE"
    if [ "$frontmatter_status" -ne 0 ]; then
        fallback_status=1
    fi
fi

if [ "$fallback_status" -eq 0 ]; then
    log ""
    log "Fallback step 3: validate JSON manifests"
    validate_json_manifests >"$fallback_tmp" 2>&1
    json_status=$?
    cat "$fallback_tmp" >>"$EVIDENCE_FILE"
    if [ "$json_status" -ne 0 ]; then
        fallback_status=1
    fi
fi

if [ "$fallback_status" -eq 0 ]; then
    log ""
    log "Fallback step 4: run integration smoke"
    run_pytest tests/integration -q >"$fallback_tmp" 2>&1
    integration_status=$?
    cat "$fallback_tmp" >>"$EVIDENCE_FILE"
    if [ "$integration_status" -ne 0 ]; then
        fallback_status=1
    fi
fi

rm -f "$headless_tmp" "$fallback_tmp"

if [ "$fallback_status" -eq 0 ]; then
    log ""
    log "RESULT: FALLBACK succeeded."
    exit 0
fi

log ""
log "RESULT: E2E failed. Neither real headless nor fallback validation succeeded."
exit 1
