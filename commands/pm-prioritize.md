---
description: Run the Evidence-Gated Prioritization pod against backlog items
argument-hint: "<backlog scope, project, or priority question>"
---

# /pm-prioritize

Run Pod 1 to produce citation-backed priority updates.

## Usage

```
/pm-prioritize $ARGUMENTS
```

## Pod

Evidence-Gated Prioritization.

## Agent Sequence

1. Evidence Librarian resolves backlog claims to Evidence Store records.
2. Prioritization Analyst proposes RICE or ICE scores with `evidence_ids[]`.
3. Evidence Adversary verifies citations, searches for disconfirming evidence, and blocks or certifies.
4. Cleared writes update ~~project tracker priority fields, labels, and comments.

## Gates

- `lib/evidence.py` `verify_citations` via `hooks/evidence-gate.sh`.
- Evidence Adversary blocks Needs evidence when citations fail or disconfirming evidence exists.
