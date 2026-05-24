from lib.drift import classify_drift


def test_contradiction_needs_signal_record_id():
    assert (
        classify_drift(
            "Setup takes five minutes.",
            doc_evidence_id="ev-1",
            signal_record_id=None,
            signals_oppose=True,
        )
        == "ambiguous"
    )


def test_contradiction_needs_doc_evidence_id():
    assert (
        classify_drift(
            "Setup takes five minutes.",
            doc_evidence_id=None,
            signal_record_id="ev-2",
            signals_oppose=True,
        )
        == "ambiguous"
    )


def test_both_ids_present_and_opposing_contradicts():
    assert (
        classify_drift(
            "Setup takes five minutes.",
            doc_evidence_id="ev-1",
            signal_record_id="ev-2",
            signals_oppose=True,
        )
        == "contradicted"
    )


def test_both_ids_present_and_aligned_confirms():
    assert (
        classify_drift(
            "Setup takes five minutes.",
            doc_evidence_id="ev-1",
            signal_record_id="ev-2",
            signals_oppose=False,
        )
        == "confirmed"
    )


def test_both_ids_present_without_alignment_signal_is_ambiguous():
    assert (
        classify_drift(
            "Setup takes five minutes.",
            doc_evidence_id="ev-1",
            signal_record_id="ev-2",
        )
        == "ambiguous"
    )
