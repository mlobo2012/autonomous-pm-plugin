import json
from pathlib import Path

from lib import evidence, launch
from lib.drift import classify_drift
from lib.escalation import classify


FIXTURES = Path(__file__).resolve().parent / "fixtures"


def load_fixture(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def test_full_sense_decide_derisk_learn_align_cycle(tmp_path, monkeypatch):
    monkeypatch.setenv("AUTONOMOUS_PM_EVIDENCE_STORE", str(tmp_path / "records.jsonl"))
    monkeypatch.setenv("AUTONOMOUS_PM_LAUNCH_STORE", str(tmp_path / "launches.jsonl"))

    cycle = {"cycle": "sso-enterprise-t0-to-t-plus-30d", "stages": {}}

    # Sense: seed the evidence substrate with deterministic signal records.
    seeded_ids = []
    for record in load_fixture("signal_records.json"):
        seeded_ids.append(
            evidence.add_record(
                record["type"],
                record["source_uri"],
                record["claim"],
                record["strength"],
                links=record.get("links"),
            )
        )
    assert seeded_ids == ["ev-1", "ev-2", "ev-3", "ev-4"]

    drift_check = load_fixture("drift_check.json")
    drift_class = classify_drift(
        drift_check["doc_claim"],
        drift_check["doc_evidence_id"],
        drift_check["signal_record_id"],
        signals_oppose=drift_check["signals_oppose"],
    )
    assert drift_class == drift_check["expected"]
    cycle["stages"]["sense"] = {"drift": drift_class}

    # Decide: the evidence gate blocks the uncited payload and accepts the cited one.
    uncited_decision = load_fixture("decision_uncited.json")
    uncited_gate = evidence.verify_citations(uncited_decision)
    assert uncited_gate == {"ok": False, "missing": []}
    assert uncited_gate["ok"] is False

    cited_decision = load_fixture("decision_cited.json")
    for evidence_id in cited_decision["evidence_ids"]:
        assert evidence.get_record(evidence_id) is not None
    cited_gate = evidence.verify_citations(cited_decision)
    assert cited_gate == {"ok": True, "missing": []}
    assert cited_gate["ok"] is True

    cycle["stages"]["decide"] = {
        "uncited_gate": uncited_gate,
        "blocked_uncited": not uncited_gate["ok"],
        "cited_gate": cited_gate,
        "accepted_cited": cited_gate["ok"],
    }
    assert cycle["stages"]["decide"]["blocked_uncited"] is True
    assert cycle["stages"]["decide"]["accepted_cited"] is True

    # De-risk: route the scoped commit decision through the human-escalation boundary.
    commit_decision = load_fixture("commit_decision.json")
    route = classify(
        commit_decision["reversibility"],
        commit_decision["blast_radius"],
        commit_decision["confidence"],
        commit_decision["agents_disagree"],
    )
    assert route == commit_decision["expected_route"]
    cycle["stages"]["de_risk"] = {"route": route}

    # Learn: victory-bias check forbids a validated verdict below the pre-registered target.
    registration = load_fixture("launch_registration.json")
    launch_id = launch.register(
        registration["feature"],
        registration["predicted_metric"],
        registration["target"],
        registration["decision_date"],
    )
    actual = load_fixture("actual_outcome.json")["actual"]
    adjudication = launch.adjudicate(launch_id, actual)
    assert adjudication["verdict"] != "validated"
    assert adjudication == {"verdict": "iterate", "cleared_target": False}
    cycle["stages"]["learn"] = {"adjudication": adjudication}

    # Align: publish the single cycle verdict object for the SSO worked example.
    cycle["stages"]["align"] = {"final_verdict": adjudication["verdict"]}
    cycle["final_verdict"] = adjudication["verdict"]

    assert cycle == load_fixture("expected_cycle.json")
