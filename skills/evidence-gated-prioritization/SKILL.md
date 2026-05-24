---
name: evidence-gated-prioritization
description: Run Pod 1 to turn live evidence into citation-backed priority changes with adversarial review.
---

# Evidence-Gated Prioritization

Use this skill to score backlog items and write priority updates only after the evidence gate clears.

## Gate Sequence

1. Evidence Librarian resolves each backlog item to cited Evidence Store records.
2. Prioritization Analyst proposes RICE or ICE scores with component-level `evidence_ids[]`.
3. Evidence Adversary tries to break the top N items, surfaces disconfirming records, or certifies none found.
4. `lib/evidence.py` `verify_citations(payload)` validates the scored-item payload.
5. `hooks/evidence-gate.sh` blocks uncited priority writes.
6. Cleared items write priority fields, labels, and dissent-aware comments to ~~project tracker.

## Typed Hand-Off Contract

```text
payload: {
  item: project_tracker_item_id,
  decision: "Now" | "Next" | "Later" | "Needs evidence",
  score: number,
  evidence_ids[]: evidence_record_id,
  dissent: string,
  verdict: "certified" | "needs_evidence" | "escalate",
  confidence: number,
  blast_radius: number
}
```

Evidence Librarian -> Prioritization Analyst -> Evidence Adversary -> write. Hand-offs pass record IDs and typed payloads, never prose summaries.

## Enforcement

- `lib/evidence.py` `verify_citations` is the mechanical citation check.
- `hooks/evidence-gate.sh` prevents uncited priority score and verdict writes.
