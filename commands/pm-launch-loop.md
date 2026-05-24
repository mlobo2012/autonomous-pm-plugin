---
description: Run the Closed-Loop Launch pod for shipped bets and launch decision dates
argument-hint: "<launch, feature, or decision-date window>"
---

# /pm-launch-loop

Run Pod 4 to register launch targets, audit outcomes, and write next bets.

## Usage

```
/pm-launch-loop $ARGUMENTS
```

## Pod

Closed-Loop Launch -> Metrics -> Next Bet.

## Agent Sequence

1. Launch Tracker pre-registers the predicted metric, target, and decision date.
2. Adoption Auditor pulls the actual outcome at decision date.
3. Outcome Adjudicator recommends iterate, hold, double-down, or kill.
4. Victory-Bias Auditor blocks success-style verdicts that missed the pre-registered target.
5. Cleared writes update roadmap status, retros, follow-on tickets, and team-channel verdicts.

## Gates

- `lib/launch.py` `register`.
- `lib/launch.py` `adjudicate` enforces that validated verdicts require `actual >= target`.
