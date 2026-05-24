"""Human escalation classifier.

Defaults are intentionally conservative:
- blast_threshold=0.5: actions at or above medium blast radius require review.
- confidence_floor=0.7: actions below 70% confidence require review.
"""


def classify(
    reversibility,
    blast_radius,
    confidence,
    agents_disagree,
    blast_threshold=0.5,
    confidence_floor=0.7,
):
    reasons = []

    if reversibility == "irreversible":
        reasons.append("irreversible")
    if blast_radius >= blast_threshold:
        reasons.append("blast_radius>=threshold")
    if confidence < confidence_floor:
        reasons.append("confidence<floor")
    if agents_disagree is True:
        reasons.append("agents_disagree")

    if reasons:
        return {"decision": "escalate", "reasons": reasons}
    return {"decision": "auto", "reasons": []}
