"""JSONL launch registry with victory-bias-checked adjudication.

When a launch misses its target, the deterministic fallback is:
- actual >= 0.5 * target -> "iterate"
- actual < 0.5 * target -> "kill"
"""

import json
import os
from pathlib import Path


DEFAULT_STORE_PATH = "evidence-store/launches.jsonl"


def _store_path():
    return Path(os.environ.get("AUTONOMOUS_PM_LAUNCH_STORE", DEFAULT_STORE_PATH))


def _read_launches():
    path = _store_path()
    if not path.exists():
        return []

    launches = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                launches.append(json.loads(line))
    return launches


def _write_launches(launches):
    path = _store_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for launch in launches:
            handle.write(json.dumps(launch, sort_keys=True, separators=(",", ":")) + "\n")


def register(feature, predicted_metric, target: float, decision_date):
    launches = _read_launches()
    launch_id = "lc-%d" % (len(launches) + 1)
    launch = {
        "launch_id": launch_id,
        "feature": feature,
        "predicted_metric": predicted_metric,
        "target": target,
        "decision_date": decision_date,
        "actual": None,
        "verdict": None,
    }
    launches.append(launch)
    _write_launches(launches)
    return launch_id


def adjudicate(launch_id, actual: float):
    launches = _read_launches()
    matched = None

    for launch in launches:
        if launch.get("launch_id") == launch_id:
            matched = launch
            break

    if matched is None:
        raise ValueError("unregistered launch_id: %s" % launch_id)

    target = matched["target"]
    if actual >= target:
        verdict = "validated"
        cleared_target = True
    else:
        cleared_target = False
        if actual >= 0.5 * target:
            verdict = "iterate"
        else:
            verdict = "kill"

    matched["actual"] = actual
    matched["verdict"] = verdict
    _write_launches(launches)

    return {"verdict": verdict, "cleared_target": cleared_target}
