"""Append-only JSONL evidence store for autonomous PM decisions."""

import json
import os
from datetime import datetime, timezone
from pathlib import Path


DEFAULT_STORE_PATH = "evidence-store/records.jsonl"


def _store_path():
    return Path(os.environ.get("AUTONOMOUS_PM_EVIDENCE_STORE", DEFAULT_STORE_PATH))


def _read_records():
    path = _store_path()
    if not path.exists():
        return []

    records = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def _utc_now_iso():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def add_record(type, source_uri, claim, strength, links=None):
    """Append an evidence record and return its deterministic sequential id."""
    path = _store_path()
    path.parent.mkdir(parents=True, exist_ok=True)

    record_id = "ev-%d" % (len(_read_records()) + 1)
    record = {
        "id": record_id,
        "type": type,
        "source_uri": source_uri,
        "captured_at": _utc_now_iso(),
        "claim": claim,
        "strength": strength,
        "links": [] if links is None else list(links),
    }

    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n")

    return record_id


def get_record(id):
    """Return the evidence record with the given id, or None."""
    for record in _read_records():
        if record.get("id") == id:
            return record
    return None


def cited_ids(payload):
    """Extract cited evidence ids from a decision payload."""
    return payload.get("evidence_ids", []) or []


def verify_citations(payload):
    """Verify that a payload cites at least one existing evidence record."""
    ids = cited_ids(payload)
    if not ids:
        return {"ok": False, "missing": []}

    existing = set()
    for record in _read_records():
        record_id = record.get("id")
        if record_id is not None:
            existing.add(record_id)

    missing = [record_id for record_id in ids if record_id not in existing]
    return {"ok": not missing, "missing": missing}
