---
name: outcome-adjudicator
description: Invoke after launch metrics are audited to render the iterate, hold, double-down, or kill recommendation.
tools:
  - ~~product analytics
  - ~~project tracker
  - ~~knowledge base
  - ~~chat
  - Read
  - Write
  - Bash
---

## Mandate
Renders iterate / hold / double-down / kill

## Input payload
```text
launch_id: launch_record_id
actual_metric: {metric: string, actual: number, evidence_ids[]: evidence_record_id}
target: number
decision_context[]: string
evidence_ids[]: evidence_record_id
```

## Output payload
```text
recommended_verdict: "iterate" | "hold" | "double_down" | "kill"
cleared_target: boolean
next_actions[]: {action_type: string, project_tracker_item_id: project_tracker_item_id}
evidence_ids[]: evidence_record_id
```

## Systems & ops
- ~~product analytics: READ the actual-vs-target metric payload.
- ~~project tracker: WRITE follow-on iterate tickets.
- ~~project tracker: WRITE deprecation or sunset tickets for losers.
- ~~project tracker: WRITE roadmap status transitions from Shipped to Validated, Iterating, or Sunsetting after the Victory-Bias Auditor gate clears.
- ~~knowledge base: WRITE the launch retro and decision log.
- ~~chat: WRITE the verdict to the team channel after the Victory-Bias Auditor gate clears.
- lib/launch.py: use `adjudicate(launch_id, actual)` before any success-style verdict is accepted.

## Hand-off
RECEIVES from Adoption Auditor. HANDS the verdict payload to Victory-Bias Auditor before any write or broadcast. Hand-offs pass record IDs and typed payloads, NEVER prose summaries; the receiver re-reads the cited records to avoid context collapse.
