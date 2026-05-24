from lib import evidence


def test_add_get_round_trip_and_sequential_ids(tmp_path, monkeypatch):
    store = tmp_path / "records.jsonl"
    monkeypatch.setenv("AUTONOMOUS_PM_EVIDENCE_STORE", str(store))

    first_id = evidence.add_record(
        "interview",
        "notion://research/1",
        "Users want faster setup.",
        "strong",
    )
    second_id = evidence.add_record(
        "metric",
        "amplitude://chart/2",
        "Activation improved.",
        "medium",
        links=["https://example.test/chart"],
    )

    assert first_id == "ev-1"
    assert second_id == "ev-2"

    first = evidence.get_record(first_id)
    assert first["id"] == first_id
    assert first["type"] == "interview"
    assert first["source_uri"] == "notion://research/1"
    assert first["claim"] == "Users want faster setup."
    assert first["strength"] == "strong"
    assert first["links"] == []
    assert first["captured_at"]

    second = evidence.get_record(second_id)
    assert second["links"] == ["https://example.test/chart"]


def test_get_record_returns_none_for_missing_id(tmp_path, monkeypatch):
    monkeypatch.setenv("AUTONOMOUS_PM_EVIDENCE_STORE", str(tmp_path / "records.jsonl"))

    assert evidence.get_record("ev-404") is None


def test_verify_citations_fails_on_fabricated_id(tmp_path, monkeypatch):
    monkeypatch.setenv("AUTONOMOUS_PM_EVIDENCE_STORE", str(tmp_path / "records.jsonl"))
    evidence.add_record("metric", "amplitude://chart/1", "Claim", "weak")

    result = evidence.verify_citations({"evidence_ids": ["ev-999"]})

    assert result == {"ok": False, "missing": ["ev-999"]}


def test_verify_citations_passes_on_real_ids(tmp_path, monkeypatch):
    monkeypatch.setenv("AUTONOMOUS_PM_EVIDENCE_STORE", str(tmp_path / "records.jsonl"))
    first_id = evidence.add_record("metric", "amplitude://chart/1", "Claim 1", "weak")
    second_id = evidence.add_record("interview", "notion://research/1", "Claim 2", "strong")

    result = evidence.verify_citations({"evidence_ids": [first_id, second_id]})

    assert result == {"ok": True, "missing": []}


def test_verify_citations_empty_or_absent_evidence_ids_fail(tmp_path, monkeypatch):
    monkeypatch.setenv("AUTONOMOUS_PM_EVIDENCE_STORE", str(tmp_path / "records.jsonl"))

    assert evidence.verify_citations({"evidence_ids": []}) == {"ok": False, "missing": []}
    assert evidence.verify_citations({}) == {"ok": False, "missing": []}


def test_cited_ids_extracts_evidence_ids(tmp_path, monkeypatch):
    monkeypatch.setenv("AUTONOMOUS_PM_EVIDENCE_STORE", str(tmp_path / "records.jsonl"))

    assert evidence.cited_ids({"evidence_ids": ["ev-1"]}) == ["ev-1"]
    assert evidence.cited_ids({}) == []
