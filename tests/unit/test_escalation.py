from lib.escalation import classify


def test_irreversible_always_escalates_even_when_otherwise_auto():
    result = classify(
        reversibility="irreversible",
        blast_radius=0.1,
        confidence=0.95,
        agents_disagree=False,
    )

    assert result == {"decision": "escalate", "reasons": ["irreversible"]}


def test_reversible_high_confidence_aligned_low_blast_auto():
    result = classify(
        reversibility="reversible",
        blast_radius=0.1,
        confidence=0.95,
        agents_disagree=False,
    )

    assert result == {"decision": "auto", "reasons": []}


def test_agents_disagree_forces_escalation():
    result = classify(
        reversibility="reversible",
        blast_radius=0.1,
        confidence=0.95,
        agents_disagree=True,
    )

    assert result == {"decision": "escalate", "reasons": ["agents_disagree"]}


def test_blast_radius_equal_to_threshold_escalates():
    result = classify(
        reversibility="reversible",
        blast_radius=0.5,
        confidence=0.95,
        agents_disagree=False,
    )

    assert result == {"decision": "escalate", "reasons": ["blast_radius>=threshold"]}


def test_confidence_equal_to_floor_is_auto():
    result = classify(
        reversibility="reversible",
        blast_radius=0.1,
        confidence=0.7,
        agents_disagree=False,
    )

    assert result == {"decision": "auto", "reasons": []}


def test_confidence_just_below_floor_escalates():
    result = classify(
        reversibility="reversible",
        blast_radius=0.1,
        confidence=0.699,
        agents_disagree=False,
    )

    assert result == {"decision": "escalate", "reasons": ["confidence<floor"]}


def test_reasons_include_each_trigger_that_fired():
    result = classify(
        reversibility="irreversible",
        blast_radius=0.5,
        confidence=0.69,
        agents_disagree=True,
    )

    assert result == {
        "decision": "escalate",
        "reasons": [
            "irreversible",
            "blast_radius>=threshold",
            "confidence<floor",
            "agents_disagree",
        ],
    }
