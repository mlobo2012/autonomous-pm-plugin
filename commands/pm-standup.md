---
description: Run the Alignment and Escalation pod to broadcast cleared decisions or route conflicts
argument-hint: "<decision payload, pod output, or date window>"
---

# /pm-standup

Run Pod 5 to check consensus, route escalations, and broadcast decisions.

## Usage

```
/pm-standup $ARGUMENTS
```

## Pod

Stakeholder Alignment & Escalation.

## Agent Sequence

1. Consensus Checker scans pod decisions for conflicts with agents or standing commitments.
2. Escalation Router classifies conflicted, irreversible, high-blast-radius, or low-confidence decisions.
3. Alignment Broadcaster sends audience-tailored updates after the gates clear.

## Gates

- `lib/escalation.py` `classify` via `hooks/human-escalation.sh`.
- Consensus Checker blocks announced decisions while conflicts remain open.
