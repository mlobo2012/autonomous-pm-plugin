---
name: launch-tracker
description: Invoke at ship time to pre-register the predicted metric, target, and decision date for a launch.
tools:
  - ~~knowledge base
  - ~~project tracker
  - Read
  - Write
  - Bash
---

## Mandate
Pre-registers predicted metric + target + decision date at ship

## Input payload
```text
feature: string
prd_uri: uri
predicted_metric: string
target: number
decision_date: date
evidence_ids[]: evidence_record_id
```

## Output payload
```text
launch_id: launch_record_id
registered_target: {predicted_metric: string, target: number, decision_date: date}
evidence_ids[]: evidence_record_id
```

## Systems & ops
- ~~project tracker: READ shipped items and their linked PRDs.
- ~~knowledge base: WRITE the pre-registered launch record and decision log provenance.
- ~~project tracker: WRITE the launch_id, predicted metric, target, and decision_date back to the shipped item.
- lib/launch.py: call `register(feature, predicted_metric, target, decision_date)` for the deterministic launch record.

## Hand-off
RECEIVES from Discovery Runner, Spec Author, and shipped project tracker items. HANDS the pre-registered launch payload to Adoption Auditor at `decision_date`. Hand-offs pass record IDs and typed payloads, NEVER prose summaries; the receiver re-reads the cited records to avoid context collapse.
