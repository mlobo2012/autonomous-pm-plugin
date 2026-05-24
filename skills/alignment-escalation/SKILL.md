---
name: alignment-escalation
description: Run Pod 5 to check consensus, broadcast cleared decisions, and route strategic calls to humans.
---

# Alignment Escalation

Use this skill before any autonomous PM decision is announced as settled.

## Gate Sequence

1. Consensus Checker receives every pod decision and scans for agent or commitment conflicts.
2. Conflicts block the decision and short-circuit to Escalation Router.
3. Escalation Router calls `lib/escalation.py` `classify(reversibility, blast_radius, confidence, agents_disagree)`.
4. `hooks/human-escalation.sh` blocks irreversible, high-blast-radius, low-confidence, or disagreed WRITE/ACT until human approval.
5. Alignment Broadcaster emits audience-tailored updates only after consensus and escalation gates clear.
6. The decision log or ADR is written with evidence, confidence, dissent, and final route.

## Typed Hand-Off Contract

```text
payload: {
  decision: string,
  source_pod: string,
  reversibility: "reversible" | "irreversible",
  evidence_ids[]: evidence_record_id,
  dissent: string,
  confidence: number,
  blast_radius: number,
  agents_disagree: boolean,
  route_decision: "auto" | "escalate"
}
```

Every pod decision -> Consensus Checker -> Alignment Broadcaster. Conflicts short-circuit to Escalation Router. Hand-offs pass record IDs and typed payloads, never prose summaries.

## Enforcement

- `lib/escalation.py` `classify` decides auto versus escalate.
- `hooks/human-escalation.sh` blocks gated WRITE/ACT until human approval.
- Note: `hooks/human-escalation.sh` is invoked by the escalation pod (escalation-router agent, pm-standup and pm-launch-loop commands), not wired as a global Claude Code hook.
