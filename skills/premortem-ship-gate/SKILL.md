---
name: premortem-ship-gate
description: Run Pod 3 to de-risk a PRD with assumption mapping, adversarial premortem review, and a mandatory human ship gate.
---

# Premortem Ship Gate

Use this skill before engineering commits to a feature.

## Gate Sequence

1. Spec Author drafts the PRD from cited evidence.
2. Assumption Mapper extracts load-bearing assumptions and tags evidence strength.
3. Pre-Mortem Red Team produces non-empty `kill_case`, `riskiest_assumption`, and `proposed_test`.
4. Discovery Runner designs and launches the cheapest test for the riskiest weak-evidence assumption.
5. `hooks/evidence-gate.sh` blocks uncited ship-gate artifacts.
6. `lib/escalation.py` `classify` routes commit approval to a human when required; the human is always final ship-gate approver.

## Typed Hand-Off Contract

```text
payload: {
  decision: "commit" | "test_required" | "block" | "escalate",
  prd_uri: uri,
  assumptions[]: assumption_id,
  kill_case: string,
  riskiest_assumption: assumption_id,
  proposed_test: test_plan_id,
  evidence_ids[]: evidence_record_id,
  dissent: string,
  confidence: number,
  blast_radius: number
}
```

Spec Author -> Assumption Mapper -> Pre-Mortem Red Team -> Discovery Runner -> human ship-gate approver. Hand-offs pass record IDs and typed payloads, never prose summaries. Empty `kill_case` is rejected.

## Enforcement

- `hooks/evidence-gate.sh` enforces cited ship-gate artifacts.
- `lib/escalation.py` `classify` provides the human gate on commit decisions.
