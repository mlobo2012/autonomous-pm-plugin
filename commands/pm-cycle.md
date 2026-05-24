---
description: Run one full autonomous PM sense to decide to de-risk to learn to align cycle
argument-hint: "<cycle scope, product area, or portfolio>"
---

# /pm-cycle

Run one full loop across all five pods in order: sense -> decide -> de-risk -> learn -> align.

## Usage

```
/pm-cycle $ARGUMENTS
```

## Pod Sequence

1. Pod 2, Always-On Signal Ingestion + Drift Sentinel: Signal Ingestor -> Drift Sentinel -> Synthesis Editor.
2. Pod 1, Evidence-Gated Prioritization: Evidence Librarian -> Prioritization Analyst -> Evidence Adversary.
3. Pod 3, Pre-Mortem / Adversarial Ship-Gate: Spec Author -> Assumption Mapper -> Pre-Mortem Red Team -> Discovery Runner.
4. Pod 4, Closed-Loop Launch -> Metrics -> Next Bet: Launch Tracker -> Adoption Auditor -> Outcome Adjudicator -> Victory-Bias Auditor.
5. Pod 5, Stakeholder Alignment & Escalation: Consensus Checker -> Escalation Router when needed -> Alignment Broadcaster.

## Gates

- Pod 2: `lib/drift.py` `classify_drift` requires two-sided evidence for contradiction.
- Pod 1: `lib/evidence.py` `verify_citations` via `hooks/evidence-gate.sh`.
- Pod 3: `hooks/evidence-gate.sh` plus `lib/escalation.py` `classify` for the human commit gate.
- Pod 4: `lib/launch.py` `register` and `lib/launch.py` `adjudicate`.
- Pod 5: `lib/escalation.py` `classify` via `hooks/human-escalation.sh`.
