---
description: Run the Signal Ingestion and Drift Sentinel pod for a source window
argument-hint: "<source window or strategy area>"
---

# /pm-drift-scan

Run Pod 2 to ingest live signal and classify strategy drift.

## Usage

```
/pm-drift-scan $ARGUMENTS
```

## Pod

Always-On Signal Ingestion + Drift Sentinel.

## Agent Sequence

1. Signal Ingestor pulls scheduled signal and clusters records.
2. Drift Sentinel compares live signal against standing docs.
3. Synthesis Editor writes the digest, drift log, and proposed doc edits.

## Gates

- `lib/drift.py` `classify_drift` enforces the two-sided-evidence drift rule.
- Contradicted flags require both doc evidence and signal evidence IDs.
