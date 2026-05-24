#!/usr/bin/env bash

set -u

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
REPO_ROOT=$(cd "$SCRIPT_DIR/.." && pwd)
cd "$REPO_ROOT" || exit 1
export PYTHONDONTWRITEBYTECODE=1

PYTEST_MODE=""
if command -v python3 >/dev/null 2>&1 && python3 -c "import pytest" >/dev/null 2>&1; then
    PYTEST_MODE="python3"
elif command -v pytest >/dev/null 2>&1 && pytest --version >/dev/null 2>&1; then
    PYTEST_MODE="pytest"
elif [ -x /opt/homebrew/bin/python3 ] && /opt/homebrew/bin/python3 -c "import pytest" >/dev/null 2>&1; then
    PYTEST_MODE="homebrew-python3"
else
    echo "FAIL: pytest is not available via python3 -m pytest, pytest on PATH, or /opt/homebrew/bin/python3 -m pytest"
    exit 1
fi

if [ "$PYTEST_MODE" = "python3" ]; then
    echo "Using pytest: python3 -m pytest"
elif [ "$PYTEST_MODE" = "pytest" ]; then
    echo "Using pytest: pytest"
else
    echo "Using pytest: /opt/homebrew/bin/python3 -m pytest"
fi

unit_status=0
validator_status=0
hook_evidence_status=0
hook_escalation_status=0

if [ "$PYTEST_MODE" = "python3" ]; then
    python3 -m pytest tests/unit tests/integration -q
    unit_status=$?
    python3 tests/validate_plugin.py
    validator_status=$?
elif [ "$PYTEST_MODE" = "pytest" ]; then
    pytest tests/unit tests/integration -q
    unit_status=$?
    python3 tests/validate_plugin.py
    validator_status=$?
else
    /opt/homebrew/bin/python3 -m pytest tests/unit tests/integration -q
    unit_status=$?
    /opt/homebrew/bin/python3 tests/validate_plugin.py
    validator_status=$?
fi

bash tests/hooks/test_evidence_gate.sh
hook_evidence_status=$?

bash tests/hooks/test_human_escalation.sh
hook_escalation_status=$?

if [ "$unit_status" -ne 0 ] || [ "$validator_status" -ne 0 ] || [ "$hook_evidence_status" -ne 0 ] || [ "$hook_escalation_status" -ne 0 ]; then
    echo "FAIL: unit_status=$unit_status validator_status=$validator_status evidence_hook_status=$hook_evidence_status human_hook_status=$hook_escalation_status"
    exit 1
fi

echo "PASS: all unit tests, plugin validation, and hook tests passed"
exit 0
