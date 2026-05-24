"""Two-sided-evidence drift classifier."""


def classify_drift(doc_claim: str, doc_evidence_id, signal_record_id, *, signals_oppose=None):
    """Classify drift between a documented claim and a signal record.

    A contradiction requires both evidence ids and an explicit opposition signal.
    If either id is missing, the result is always "ambiguous". When both ids are
    present, signals_oppose=True means "contradicted", signals_oppose=False means
    "confirmed", and the default None remains "ambiguous".
    """
    if not doc_evidence_id or not signal_record_id:
        return "ambiguous"

    if signals_oppose is True:
        return "contradicted"
    if signals_oppose is False:
        return "confirmed"
    return "ambiguous"
