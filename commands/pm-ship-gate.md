---
description: Run the Pre-Mortem Ship-Gate pod for a candidate feature or PRD
argument-hint: "<feature, PRD, or project tracker item>"
---

# /pm-ship-gate

Run Pod 3 to de-risk a feature before engineering commits.

## Usage

```
/pm-ship-gate $ARGUMENTS
```

## Pod

Pre-Mortem / Adversarial Ship-Gate.

## Agent Sequence

1. Spec Author drafts the PRD.
2. Assumption Mapper extracts load-bearing assumptions and evidence strength.
3. Pre-Mortem Red Team produces `kill_case`, `riskiest_assumption`, and `proposed_test`.
4. Discovery Runner designs and launches the assumption test.
5. Human ship-gate approver reviews the full payload before commit.

## Gates

- `hooks/evidence-gate.sh` blocks uncited ship-gate artifacts.
- `lib/escalation.py` `classify` supplies the human gate on commit decisions.
- The ship-gate payload rejects an empty `kill_case`.
