---
name: evidence-store
description: Maintain the append-only Evidence Store and enforce no-claim-without-citation for PM decisions.
---

# Evidence Store

Use this skill whenever a pod needs to create, resolve, or verify cited records before making a claim.

## Gate Sequence

1. Resolve every claim to a source URI and strength.
2. Write each record through `lib/evidence.py` `add_record(type, source_uri, claim, strength, links=None)`.
3. Pass only record IDs in downstream payloads.
4. Before writing a decision artifact, run `lib/evidence.py` `verify_citations(payload)`.
5. `hooks/evidence-gate.sh` blocks uncited artifacts, empty `evidence_ids[]`, or fabricated IDs.

## Typed Hand-Off Contract

```text
payload: {
  decision: string,
  claim: string,
  source_uri: uri,
  strength: "weak" | "medium" | "strong",
  evidence_ids[]: evidence_record_id,
  dissent: string,
  confidence: number,
  blast_radius: number
}
```

Carry record IDs, not prose summaries. Receiving roles re-read records from the Evidence Store.

## Enforcement

- `lib/evidence.py` `add_record` creates cited records.
- `lib/evidence.py` `verify_citations` rejects missing or empty citations.
- `hooks/evidence-gate.sh` enforces the citation gate on decision writes.
