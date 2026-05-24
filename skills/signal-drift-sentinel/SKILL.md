---
name: signal-drift-sentinel
description: Run Pod 2 to ingest live signal, classify drift, and publish digest and stale-assumption alerts.
---

# Signal Drift Sentinel

Use this skill to keep the Evidence Store fresh and detect when reality has diverged from standing strategy docs.

## Gate Sequence

1. Signal Ingestor pulls scheduled signal from ~~product analytics, ~~user feedback, ~~meeting transcription, and ~~competitive intelligence.
2. Signal Ingestor clusters raw signal and writes cited Evidence Store records.
3. Drift Sentinel compares standing doc claims in ~~knowledge base against current signal records.
4. Drift Sentinel calls `lib/drift.py` `classify_drift(doc_claim, doc_evidence_id, signal_record_id, signals_oppose=...)`.
5. Synthesis Editor writes the Signal Digest, drift log, and proposed doc edits.
6. Persistent `contradicted` flags open stale-assumption tickets and high-severity alerts.

## Typed Hand-Off Contract

```text
payload: {
  decision: "confirmed" | "contradicted" | "ambiguous",
  doc_claim: string,
  doc_evidence_id: evidence_record_id,
  signal_record_id: evidence_record_id,
  evidence_ids[]: evidence_record_id,
  dissent: string,
  confidence: number,
  blast_radius: number
}
```

Signal Ingestor -> Drift Sentinel -> Synthesis Editor. Hand-offs pass record IDs and typed payloads, never prose summaries.

## Enforcement

- `lib/drift.py` `classify_drift` enforces the two-sided-evidence rule.
- A `contradicted` flag requires both a doc evidence ID and a signal evidence ID.
