import json

import pytest

from lib import launch


def test_register_persists_launch_and_sequential_ids(tmp_path, monkeypatch):
    store = tmp_path / "launches.jsonl"
    monkeypatch.setenv("AUTONOMOUS_PM_LAUNCH_STORE", str(store))

    first_id = launch.register("Onboarding v2", "activation", 0.42, "2026-06-01")
    second_id = launch.register("Search v2", "retention", 0.12, "2026-06-02")

    assert first_id == "lc-1"
    assert second_id == "lc-2"

    rows = [json.loads(line) for line in store.read_text(encoding="utf-8").splitlines()]
    assert rows[0] == {
        "launch_id": "lc-1",
        "feature": "Onboarding v2",
        "predicted_metric": "activation",
        "target": 0.42,
        "decision_date": "2026-06-01",
        "actual": None,
        "verdict": None,
    }


def test_actual_below_target_can_never_validate(tmp_path, monkeypatch):
    monkeypatch.setenv("AUTONOMOUS_PM_LAUNCH_STORE", str(tmp_path / "launches.jsonl"))
    launch_id = launch.register("Onboarding v2", "activation", 100.0, "2026-06-01")

    result = launch.adjudicate(launch_id, 75.0)

    assert result["verdict"] != "validated"
    assert result == {"verdict": "iterate", "cleared_target": False}


def test_actual_above_target_validates(tmp_path, monkeypatch):
    monkeypatch.setenv("AUTONOMOUS_PM_LAUNCH_STORE", str(tmp_path / "launches.jsonl"))
    launch_id = launch.register("Onboarding v2", "activation", 100.0, "2026-06-01")

    result = launch.adjudicate(launch_id, 101.0)

    assert result == {"verdict": "validated", "cleared_target": True}


def test_actual_equal_to_target_boundary_validates(tmp_path, monkeypatch):
    monkeypatch.setenv("AUTONOMOUS_PM_LAUNCH_STORE", str(tmp_path / "launches.jsonl"))
    launch_id = launch.register("Onboarding v2", "activation", 100.0, "2026-06-01")

    result = launch.adjudicate(launch_id, 100.0)

    assert result == {"verdict": "validated", "cleared_target": True}


def test_adjudicating_unregistered_launch_raises_value_error(tmp_path, monkeypatch):
    monkeypatch.setenv("AUTONOMOUS_PM_LAUNCH_STORE", str(tmp_path / "launches.jsonl"))

    with pytest.raises(ValueError):
        launch.adjudicate("lc-404", 100.0)


def test_iterate_and_kill_threshold_branches(tmp_path, monkeypatch):
    monkeypatch.setenv("AUTONOMOUS_PM_LAUNCH_STORE", str(tmp_path / "launches.jsonl"))
    iterate_id = launch.register("Onboarding v2", "activation", 100.0, "2026-06-01")
    kill_id = launch.register("Search v2", "retention", 100.0, "2026-06-02")

    assert launch.adjudicate(iterate_id, 50.0) == {
        "verdict": "iterate",
        "cleared_target": False,
    }
    assert launch.adjudicate(kill_id, 49.0) == {
        "verdict": "kill",
        "cleared_target": False,
    }
