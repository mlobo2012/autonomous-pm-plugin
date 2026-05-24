---
name: closed-loop-launch
description: Run Pod 4 to pre-register launches, audit actual outcomes, and prevent victory-bias verdicts.
---

# Closed-Loop Launch

Use this skill at ship time and again on the launch decision date.

## Gate Sequence

1. Launch Tracker pre-registers `{feature, predicted_metric, target, decision_date}` through `lib/launch.py` `register`.
2. Adoption Auditor pulls the actual outcome at `decision_date`.
3. Outcome Adjudicator recommends iterate, hold, double-down, or kill using the actual-vs-target delta.
4. Victory-Bias Auditor calls `lib/launch.py` `adjudicate(launch_id, actual)`.
5. Success-style verdicts are blocked unless actual cleared the pre-registered target.
6. Cleared verdicts write follow-on tickets, retros, status transitions, and team-channel updates.

## Typed Hand-Off Contract

```text
payload: {
  decision: "validated" | "iterate" | "hold" | "double_down" | "kill" | "escalate",
  launch_id: launch_record_id,
  predicted_metric: string,
  target: number,
  actual: number,
  cleared_target: boolean,
  evidence_ids[]: evidence_record_id,
  dissent: string,
  confidence: number,
  blast_radius: number
}
```

Launch Tracker -> Adoption Auditor -> Outcome Adjudicator -> Victory-Bias Auditor -> write. Hand-offs pass record IDs and typed payloads, never prose summaries.

## Enforcement

- `lib/launch.py` `register` stores the pre-registered metric and target.
- `lib/launch.py` `adjudicate` enforces the victory-bias rule that "validated" is impossible unless actual >= target.
