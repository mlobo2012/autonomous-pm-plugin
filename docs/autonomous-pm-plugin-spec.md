# Autonomous PM Plugin — Build Spec

**Repo:** `mlobo2012/autonomous-pm-plugin` (public)
**Built on:** Anthropic's `product-management` plugin (v1.2.0) — retained and extended, with attribution.
**Companion research:** [`docs/autonomous-pm-improvements.md`](./autonomous-pm-improvements.md) (the failure-mode research + the 5-pod architecture this spec implements).
**Author:** Klaus (acting PM) · Date: 2026-05-24 · Status: build spec, delegation-ready for Codex.

---

## 0. What "built" honestly means (read this first)

A Claude Code / Cowork plugin is **agents + skills + commands + hooks + an MCP connector map + deterministic helper scripts** — not a standalone server. So "build the autonomous multi-agent PM system" concretely means shipping a plugin that, once installed, gives Claude/Cowork:

1. **15 named agent roles** (5 pods) as real subagent definitions that coordinate via typed hand-offs.
2. **A deterministic enforcement spine** — real, unit-tested code (not prose) for the invariants that make autonomy safe: the no-claim-without-citation evidence gate, the human-escalation classifier, the launch victory-bias check, the drift two-sided-evidence rule.
3. **Driver commands + orchestration skills** to run each pod and a full cycle.
4. **The connector map** (inherited) wiring to the real systems.

**The honest claim on public pages:** the plugin *is* a working multi-agent PM system inside Claude/Cowork with a real enforcement spine you can run today. The *always-on, fully-unattended* operation (scheduled signal pulls, autonomous writes to your Linear/Notion/Amplitude) activates when the user authenticates their own connectors and opts into scheduled runs. We will not claim "fully autonomous out of the box with zero setup." The enforcement spine is what we test to "robustly works"; the live-connector autonomy is what the user switches on.

---

## 1. Product framing

- **Buyer / user:** a PM, founder, or product-leaning operator already living in Claude Code or Cowork, who has the connectors (Linear/Jira, Notion, Amplitude/Pendo, Intercom, Slack) and is drowning in the manual PM loop.
- **Pain:** Anthropic's `product-management` plugin advises but never acts, never runs unless summoned, is a single mind with no cross-check, and has no memory of its own bets. The PM is still the bottleneck and the only verifier.
- **Value-add over Anthropic's plugin (the wedge):** we add the three things that turn an advisor into an operator — **(a) the right to act** (WRITE/ACT, gated), **(b) a team of cross-checking roles with adversarial verifiers**, and **(c) a closed loop with an evidence substrate and a calibrated human-escalation boundary.** The human moves from doing the work to watching metrics and making the rare strategic call.
- **Why us / why now:** the research (Pendo 80% unused features, Kohavi ⅓ win rate, Cemri MAST 41–86% naive-multi-agent failure) says the *mechanism* of PM failure is specific and that naive autonomy is dangerous — so the value is in the **enforcement spine and adversarial design**, which is exactly what we build and test, not vibes.

---

## 2. Architecture & file tree

```
autonomous-pm-plugin/
├── .claude-plugin/
│   ├── plugin.json              # name: autonomous-pm; built-on attribution; version
│   └── marketplace.json         # installability
├── .mcp.json                    # connectors (inherited from base plugin)
├── agents/                      # 15 subagent role definitions (5 pods)
│   ├── evidence-librarian.md
│   ├── prioritization-analyst.md
│   ├── evidence-adversary.md            # ⚔ verifier
│   ├── signal-ingestor.md
│   ├── drift-sentinel.md
│   ├── synthesis-editor.md
│   ├── spec-author.md
│   ├── assumption-mapper.md
│   ├── premortem-red-team.md            # ⚔ verifier
│   ├── discovery-runner.md
│   ├── launch-tracker.md
│   ├── adoption-auditor.md
│   ├── outcome-adjudicator.md
│   ├── victory-bias-auditor.md          # ⚔ verifier
│   ├── alignment-broadcaster.md
│   ├── escalation-router.md
│   └── consensus-checker.md             # ⚔ verifier
├── skills/                      # existing 7 PM skills (kept) + 6 pod skills
│   ├── (write-spec, roadmap-update, metrics-review, synthesize-research,
│   │    competitive-brief, stakeholder-update, product-brainstorming)  # retained
│   ├── evidence-store/SKILL.md
│   ├── evidence-gated-prioritization/SKILL.md
│   ├── signal-drift-sentinel/SKILL.md
│   ├── premortem-ship-gate/SKILL.md
│   ├── closed-loop-launch/SKILL.md
│   └── alignment-escalation/SKILL.md
├── commands/                    # driver commands
│   ├── pm-prioritize.md         # run Pod 1
│   ├── pm-drift-scan.md         # run Pod 2
│   ├── pm-ship-gate.md          # run Pod 3
│   ├── pm-launch-loop.md        # run Pod 4
│   ├── pm-standup.md            # run Pod 5 (alignment broadcast)
│   ├── pm-cycle.md              # orchestrate one full sense→decide→de-risk→learn→align loop
│   └── (brainstorm.md retained)
├── hooks/
│   ├── hooks.json
│   ├── evidence-gate.sh         # blocks uncited priority scores / verdicts
│   └── human-escalation.sh      # blocks irreversible/high-blast-radius auto-actions
├── lib/                         # deterministic, unit-tested core (Python, stdlib only)
│   ├── evidence.py              # the Evidence Store
│   ├── escalation.py            # reversibility×blast-radius×confidence classifier
│   ├── launch.py                # pre-register + victory-bias-checked adjudication
│   └── drift.py                 # two-sided-evidence drift classifier
├── evidence-store/              # local append-only store (JSONL) + .gitignore for instance data
│   └── schema.md
├── tests/                       # unit + hook + integration; the "robustly works" gate
│   ├── unit/                    # pytest: evidence, escalation, launch, drift
│   ├── hooks/                   # bash: evidence-gate blocks/allows correctly
│   └── integration/             # full mock cycle end-to-end smoke
├── docs/
│   ├── autonomous-pm-improvements.md   # the research/architecture (moved in)
│   ├── autonomous-pm-plugin-spec.md    # this file
│   └── sources.md                      # the comprehensive citation list
├── README.md                    # elaborate, non-technical, value story (Schmidt's source)
└── LICENSE
```

---

## 3. The deterministic enforcement spine (the testable spine — build this FIRST)

This is the part that makes the plugin *robust* rather than vibes. All stdlib-only Python so it runs anywhere with no install; each function has unit tests. These encode the adversarial verifiers as **mechanical gates**, not LLM goodwill.

### 3.1 `lib/evidence.py` — the Evidence Store
Append-only JSONL store. Record: `{id, type, source_uri, captured_at, claim, strength, links[]}`.
- `add_record(type, source_uri, claim, strength, links=[]) -> id`
- `get_record(id) -> record | None`
- `cited_ids(payload) -> [id]` (extracts `evidence_ids` from a decision payload)
- `verify_citations(payload) -> {ok: bool, missing: [id]}` — **true only if every cited id exists in the store.**
**Tests:** add/get round-trip; `verify_citations` fails on a fabricated id; passes on real ids; empty citations → `ok:false`.

### 3.2 `hooks/evidence-gate.sh` — no-claim-without-citation (the core invariant)
PreToolUse hook on Write/Edit of any decision artifact (priority score, ship verdict, launch verdict). Parses the artifact's `evidence_ids`, calls `verify_citations`, **blocks** the write if any cited id is missing or none are cited. Directly modeled on this harness's own `verify-gate.sh`.
**Tests (bash, mirroring harness verify-gate tests):** uncited verdict → blocked; verdict citing a missing id → blocked; verdict citing real ids → allowed.

### 3.3 `lib/escalation.py` — human-in-loop classifier
- `classify(reversibility, blast_radius, confidence, agents_disagree) -> {decision: "auto"|"escalate", reasons:[...]}`
- Rule: escalate if irreversible OR blast_radius ≥ threshold OR confidence < floor OR agents_disagree. Otherwise auto.
**Tests:** irreversible always escalates; reversible+confident+aligned auto-flows; disagreement forces escalate; boundary values.

### 3.4 `lib/launch.py` — pre-register + Victory-Bias-checked adjudication
- `register(feature, predicted_metric, target, decision_date) -> launch_id`
- `adjudicate(launch_id, actual) -> {verdict: "validated"|"iterate"|"kill", cleared_target: bool}`
- **Victory-Bias rule (mechanical):** `verdict == "validated"` is impossible unless `actual >= pre-registered target`. No goalpost-moving in code.
**Tests:** actual<target cannot return "validated"; actual≥target can; missing pre-registration → error (can't adjudicate an unregistered bet).

### 3.5 `lib/drift.py` — two-sided-evidence drift classifier
- `classify_drift(doc_claim, doc_evidence_id, signal_record_id) -> "confirmed"|"contradicted"|"ambiguous"`
- **Rule:** a `contradicted` flag requires BOTH a doc-claim id and a contradicting signal id present (no one-sided hallucinated drift).
**Tests:** missing signal id → cannot return "contradicted"; opposing strengths → "contradicted"; aligned → "confirmed".

> The harness Default-FAIL contract treats §3 as the spine: **every unit test + every hook test must pass** before any agent/skill row is allowed to go green.

---

## 4. Agent roster (15 roles, 5 pods) — each a real subagent

Each `agents/*.md` has frontmatter (`name`, `description`, `tools`) and a body specifying: **mandate**, **typed input payload**, **typed output payload** (carrying `evidence_ids[]`), **the systems it may READ / WRITE / ACT on**, and for ⚔ verifiers, **the block/escalate power**. Hand-offs pass record IDs, never prose summaries (anti-context-collapse). Roster, mandates, and READ→WRITE/ACT ops are specified verbatim in `autonomous-pm-improvements.md` Parts 3–4 and are the source of truth for the agent bodies.

- **Pod 1 — Evidence-Gated Prioritization:** Evidence Librarian · Prioritization Analyst · ⚔ Evidence Adversary
- **Pod 2 — Signal + Drift:** Signal Ingestor · Drift Sentinel · Synthesis Editor
- **Pod 3 — Pre-Mortem Ship-Gate:** Spec Author · Assumption Mapper · ⚔ Pre-Mortem Red Team · Discovery Runner
- **Pod 4 — Closed-Loop:** Launch Tracker · Adoption Auditor · Outcome Adjudicator · ⚔ Victory-Bias Auditor
- **Pod 5 — Alignment & Escalation:** Alignment Broadcaster · Escalation Router · ⚔ Consensus Checker

---

## 5. Skills & commands

- **Retained (from Anthropic's plugin):** the 7 PM skills, now invoked *by* agents inside pods rather than only by a human `/command`. Migration map in `autonomous-pm-improvements.md` §"How the plugin's existing 7 skills are absorbed."
- **New pod skills (6):** one per pod + `evidence-store`. Each SKILL.md encodes the pod's gate sequence, the typed hand-off contract, and which `lib/` functions enforce it.
- **Driver commands (6):** `/pm-prioritize`, `/pm-drift-scan`, `/pm-ship-gate`, `/pm-launch-loop`, `/pm-standup`, `/pm-cycle`. `/pm-cycle` runs one full sense→decide→de-risk→learn→align loop and is the headline demo.

---

## 6. Connectors & READ→WRITE/ACT

`.mcp.json` inherited (Slack, Linear/Asana/Jira/monday/ClickUp, Notion, Figma, Amplitude/Pendo, Intercom, Fireflies, Gmail, Calendar, Similarweb). Per-pod concrete ops (WRITE priority field, WRITE stale-assumption ticket, ACT stand up A/B, WRITE sunset ticket, ACT schedule meeting) are specified in `autonomous-pm-improvements.md` Part 4 and become each agent's tool contract. Default posture is **propose-only**; WRITE/ACT activate per the crawl→walk→run rollout (§8) and the escalation gate (§3.3).

---

## 7. Safety & human-in-loop (enforced, not advised)

- `hooks/human-escalation.sh` blocks any agent WRITE/ACT classified `escalate` by `lib/escalation.py` until a human approves.
- Irreversible/customer-facing actions (pricing, billing, data deletion, security, killing a live feature) are **hard-stopped** in code regardless of confidence.
- Every autonomous decision is logged with provenance (evidence ids + dissent) for audit.

---

## 8. Build sequence (crawl → walk → run) → Codex lanes

1. **Spine (crawl):** `lib/*` + `hooks/*` + all `tests/` green. *This is the robustness foundation; nothing else goes green until this is.*
2. **Roles (walk):** the 15 `agents/*.md` + 6 pod skills + 6 commands, in propose-only mode.
3. **Loop (run):** `/pm-cycle` integration smoke runs a full mock cycle against fixture data and the verdict matches expectation.
4. **Package:** `plugin.json` + `marketplace.json` validate; README; docs/sources.
5. **Distribute:** create `mlobo2012/autonomous-pm-plugin`, push.
6. **Landing page:** hand README → Schmidt for the GEO page (gated + footer-linked + sources).
7. **QA + design:** live browser QA of every button/link; gstack `design-review`; `release-readiness`; `ship-visible`.

Execution per the default model: **Codex GPT-5.5 xhigh builds; Klaus owns spec, plan reviews, evals, and the quality gates.** Parallel Codex lanes only where files don't overlap (spine vs. agents vs. docs).

---

## 9. Acceptance contract — what "robustly works" means (Default-FAIL items)

The harness `test-results.json` will hold (each starts false, flips only on real evidence):
1. `lib/` unit tests pass (evidence, escalation, launch victory-bias, drift two-sided). 
2. `hooks/evidence-gate.sh` blocks uncited verdicts and allows cited ones (bash test).
3. `hooks/human-escalation.sh` blocks irreversible auto-actions (bash test).
4. 15 agent definitions present with valid frontmatter + typed payload contracts.
5. 6 pod skills + 6 commands present and reference the enforcing `lib/` functions.
6. `/pm-cycle` integration smoke produces the expected verdict on fixtures.
7. `plugin.json` + `marketplace.json` schema-valid; plugin installs clean.
8. README complete (non-technical value story, built-on-Anthropic, use cases, install).
9. GitHub repo `mlobo2012/autonomous-pm-plugin` created + pushed + README renders.
10. Landing page live on AI Heroes (GEO copy, sign-up gate before GitHub link, sources, footer-linked).
11. Live browser QA: every button/link works (evidence: screenshots).
12. gstack `design-review` + `release-readiness` READY; `ship-visible` passes.

## 10. Repo hygiene

The published plugin repo excludes harness internals (`.claude/goal-state`, `test-results.json`, `evidence/`, `PROGRESS.md`). The plugin source is the clean subset above.

## 11. Non-goals

- Not a standalone hosted SaaS/daemon; it runs inside Claude/Cowork.
- Not shipping pre-authenticated connectors; users connect their own.
- Not claiming zero-setup full autonomy; the spine works today, live autonomy is opt-in.
- Not reimplementing the connectors' own APIs; we use their MCP servers.

## 12. Risks

- **Connector variance** (every user's Linear/Notion differs) → agents target the `~~category` abstraction + degrade to propose-only when a tool is absent.
- **LLM agent flakiness** (MAST 41–86%) → mitigated by the deterministic spine + adversarial verifiers + the escalation gate; the spine is what we test, agents are orchestration.
- **Over-claiming on public pages** → §0 honesty boundary is binding on README + landing copy; `ship-visible` enforces it.
