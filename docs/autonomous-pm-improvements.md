# From PM Assistant to Autonomous PM System

**Five deeply-researched, high-impact improvements that turn the `product-management` plugin from an assistant-style helper into a continuously-running, multi-agent product-management system — one where a human mostly watches metrics and makes only the rare strategic call.**

Author: Klaus (acting PM for this plugin)
Date: 2026-05-24
Scope: `product-management` plugin v1.2.0 (Anthropic), as imported into this worktree.

---

## TL;DR

The plugin today is a very good **PM advisor**. You invoke a `/command`, it asks you questions, reads context from connected tools, and hands you a polished document. It never acts on a system, never runs unless you summon it, and never remembers what it predicted. **It advises; a human does all the work; no loop ever closes.**

This document does three things:

1. **Baseline audit** — names *exactly* where the plugin stops being autonomous, grounded in the actual files in this worktree (7 human-triggered skills, **zero** write/act operations, 34 human-in-loop gates, request-driven, no agent roles, no cross-check, no memory of predictions).
2. **Research** — where AI product management *actually* breaks, with cited evidence, because the standing-on-its-own bar is that generic PM advice fails here.
3. **Five improvements** — each closes a named failure mode, introduces named multi-agent roles with explicit hand-offs and an adversarial verifier where it prevents a confident-wrong call, connects to real systems with concrete READ→WRITE/ACT operations, defines exactly when a human is pulled in, and lists the metrics + alert thresholds a human watches.

The throughline: **autonomy is not "the assistant runs more often." Autonomy is a closed loop with an evidence substrate, adversarial cross-checks, and a calibrated escalation boundary.** Without those three, "more autonomous" just means *shipping the wrong thing faster and more confidently* — which the research below shows is the default failure of both PM orgs and naive multi-agent systems.

---

## Part 1 — Baseline audit: where this plugin stops being autonomous

This is grounded in the files in this worktree, not in a generic critique of "AI PM tools."

### What the plugin is

`README.md` + `.claude-plugin/plugin.json` describe a v1.2.0 plugin with **7 surfaces**, all human-triggered:

| Surface | Trigger | What it produces |
|---|---|---|
| `/write-spec` | human types it | a PRD in chat |
| `/roadmap-update` | human types it | a roadmap summary in chat |
| `/stakeholder-update` | human types it | an update draft in chat |
| `/synthesize-research` | human types it | a synthesis doc in chat |
| `/competitive-brief` | human types it | a competitor brief in chat |
| `/metrics-review` | human types it | a metrics scorecard in chat |
| `/brainstorm` | human types it | a thinking-partner session |

(Plus a `sprint-planning` skill.) The connector surface in `.mcp.json` / `CONNECTORS.md` is genuinely broad — Slack/`~~chat`, Linear/Asana/Jira/`~~project tracker`, Notion/`~~knowledge base`, Figma/`~~design`, Amplitude/Pendo/`~~product analytics`, Intercom/`~~user feedback`, Fireflies/`~~meeting transcription`, Gmail/`~~email`, Google Calendar/`~~calendar`, Similarweb/`~~competitive intelligence`. **The wiring to the real systems is already there. The plugin just never writes to any of them.**

### The four hard stops (each verifiable in the repo)

**Stop 1 — It is read-only. It never acts.**
A probe across every skill and command for any write/act instruction —
`create (ticket|issue|task|page|event|draft)`, `post to`, `push to (linear|jira|notion|slack)`, `update the (roadmap|ticket|issue) in`, `send (message|update|email)` —
returns **zero matches**. Every connected-tool instruction is a *pull*: "If `~~product analytics` is connected, **pull** key metrics"; "**Search** for existing competitive analysis documents." The output is always prose for a human to read and then go act on. The system has hands tied behind its back by design: it can see Linear, but it cannot move a card.

**Stop 2 — It only runs when summoned.**
Every skill begins with a `/command` and "Ask the user." There is no scheduler, no trigger, no watcher. Between invocations the product world keeps moving — metrics drift, tickets pile up, support sentiment turns — and the plugin is asleep. There is no `metrics → roadmap` link: `/metrics-review` and `/roadmap-update` are separate human-initiated rituals that never call each other.

**Stop 3 — It is one mind, not a team.**
There is exactly one actor: the model, in one conversation, doing one task. There are **no agent roles**, no division of labour, and critically **no cross-check** — nothing argues against the PRD it just wrote. Across the skills there are **34 human-in-the-loop gates** ("Ask the user…", "Offer to…", "Follow up…", "Confirm with…"). Each gate is a place where the *human* is the only verifier. Remove the human and nothing checks the work.

**Stop 4 — It has no memory of its own bets.**
`write-spec` defines success metrics; `metrics-review` reads metrics; nothing connects a shipped spec's *predicted* success metric to its *actual* outcome. The plugin cannot answer "did the thing we shipped last quarter do what the PRD claimed it would?" because it never recorded the prediction. There is no launch ledger, no decision log with provenance, no calibration. **Shipped ≠ adopted is structurally invisible to it.**

### The one-line diagnosis

> The plugin is a **stateless, read-only, human-triggered single agent**. To become autonomous it needs four things it completely lacks: **(a) the right to act (WRITE/ACT), (b) the ability to run without being summoned (continuous triggers), (c) a team of cross-checking roles incl. an adversary (multi-agent + verification), and (d) a memory of what it predicted vs. what happened (closed loop).** The five improvements below add exactly these, in priority order.

---

## Part 2 — Where AI product management actually breaks (research)

Generic PM advice ("talk to customers," "focus on outcomes") fails here because the *mechanism* of failure is specific. Each improvement is anchored to one of these documented failure modes.

### F1 — Prioritization without evidence / the HiPPO problem
"HiPPO" — the **Hi**ghest **P**aid **P**erson's **O**pinion — was named by Avinash Kaushik and popularized by Ronny Kohavi's experimentation team at Microsoft. It is described as *"one of the most significant impediments to greater evidence-based and data-driven decision-making."* Opinions get presented as fact; roadmaps get derailed to chase them with no data behind them. ([ExP Platform — HiPPO](https://exp-platform.com/hippo/), [Kaushik — data-driven decisions](https://www.kaushik.net/avinash/seven-steps-to-creating-a-data-driven-decision-making-culture/))

### F2 — Opinion is a terrible predictor of outcome
Kohavi's Microsoft data is the sobering anchor: of **well-designed, well-executed experiments built to move a key metric, only about one-third actually improved it** — roughly one-third did nothing, and one-third made things *worse*. If expert-designed bets are coin-flips-with-a-tax, a *confidently-written* PRD with no test is more likely wrong than right. ([Online Experimentation at Microsoft (Kohavi et al.)](https://exp-platform.com/Documents/ExP_DMCaseStudies.pdf), [O'Reilly — The Sobering Truth](https://www.oreilly.com/radar/the-sobering-truth-about-the-impact-of-your-business-ideas/))

### F3 — Shipped ≠ adopted (the feature factory / build trap)
Pendo's 2019 Feature Adoption Report, aggregating anonymized usage across hundreds of products, found **80% of features are rarely or never used**, and that ~**12% of features drive 80% of daily usage**. The older Standish CHAOS data put it at **64% rarely-to-never used (45% never, 19% rarely)**. Melissa Perri's *Escaping the Build Trap* and the "feature factory" pattern name the cause: teams measured on **output** (features shipped, dates hit) instead of **outcomes** (did it create value). ([Pendo 2019 report](https://www.pendo.io/resources/the-2019-feature-adoption-report/), [WRAL — Pendo 80%](https://wraltechwire.com/2020/01/28/pendo-study-with-80-of-features-not-used-software-execs-re-evaluating-success-metrics/), [Perri — Build Trap](https://www.befreed.ai/book/escaping-the-build-trap-by-melissa-perri))

### F4 — Stale signal & assumption drift
Teresa Torres' *Continuous Discovery Habits* prescribes the antidote and names the disease: weekly customer contact and **testing the riskiest assumptions with the weakest evidence**, because it *"prevents outdated assumptions from lingering and ensures the roadmap is shaped by evidence, not guesswork."* A request-driven tool that only synthesizes research when summoned guarantees the lingering it warns against. ([Torres — Opportunity Solution Trees](https://www.producttalk.org/opportunity-solution-trees/))

### F5 — Confidently shipping the wrong thing (no disconfirmation)
LLMs are fluent and confident by default; a single-agent system that *writes* the PRD has no incentive and no mechanism to argue against it. Combined with F2 (most bets fail) this is the most expensive PM mistake — building the wrong thing *with conviction*.

### F6 — Naive autonomy fails, and it fails at coordination and verification
This is the load-bearing finding for *how* to build the multi-agent system safely. Cemri et al. ("**Why Do Multi-Agent LLM Systems Fail?**", arXiv 2503.13657 — 1600+ annotated traces across 7 frameworks) report state-of-the-art multi-agent systems **failing 41%–86.7%** of the time, and classify failures into the **MAST** taxonomy of 14 modes in three buckets: **specification/design issues (41.8%)**, **inter-agent misalignment (36.9%)**, and **verification failures (21.3%)**. The worst offenders: *task misinterpretation, context collapse (stale context), incorrect verification, and agents terminating before the job is finished.* Errors compound: "each step's output becomes input for the next… early failures terminate entire task sequences." ([Cemri et al. arXiv:2503.13657](https://arxiv.org/abs/2503.13657), [ReliabilityBench framing](https://simmering.dev/blog/agent-benchmarks/))

**The design consequence is direct:** you cannot just spawn a swarm of PM agents. You must engineer against the three MAST buckets — tight specs (gate sequence), explicit hand-off contracts (anti-misalignment), and a dedicated adversarial verifier (anti-verification-failure) — and you must keep a human on the irreversible decisions, because a 41–86% naive failure rate acting silently on a real roadmap is a fireable event.

These six map onto the brief's eight named failure modes as follows (full coverage matrix in Part 5):

| Brief failure mode | Anchored in |
|---|---|
| prioritization without evidence / HiPPO | F1, F2 |
| roadmap & context drift | F4 |
| confidently shipping the wrong thing | F2, F5 |
| missing / stale customer + analytics signal | F4 |
| no closed loop launch→metrics→next bet | F3 |
| hallucinated user needs | F1, F5 |
| stakeholder misalignment | F6 (inter-agent + human) |
| shipped ≠ adopted | F3 |

---

## Part 3 — Target system: the coordination architecture

Before the five improvements, the shape of the whole. Five improvements = five **pods**, but they are not independent — they share one substrate and chain into one loop.

### The shared substrate: the Evidence Store

Every pod reads from and writes to one **append-only Evidence Store** (implemented in `~~knowledge base`, e.g. a Notion database, with a stable ID per record). A record is `{id, type, source_uri, captured_at, claim, strength, links[]}`. The rule that defeats hallucination (F1/F5) is simple and enforced mechanically:

> **No claim without a citation.** Any agent assertion — a priority score, a user need, a launch verdict — must reference one or more Evidence Store IDs that actually exist, or it is rejected at the gate. This is the single most important invariant in the system.

This directly counters MAST "context collapse": agents do not pass prose context to each other; they pass **record IDs**, and the receiving agent re-reads the source. Hand-offs are typed payloads (`{decision, evidence_ids[], dissent, confidence, blast_radius}`), not free text — the anti-inter-agent-misalignment measure.

### The closed loop (gate sequence)

```
        ┌─────────────────────────────────────────────────────────────────┐
        │                       EVIDENCE STORE                              │
        │  (append-only, every record has source_uri + strength + links)    │
        └───▲───────────▲───────────▲───────────▲───────────▲──────────────┘
            │           │           │           │           │
   ┌────────┴───┐ ┌─────┴──────┐ ┌──┴────────┐ ┌┴──────────┐ ┌┴───────────┐
   │ IMPROVEMENT│ │ IMPROVEMENT│ │IMPROVEMENT│ │IMPROVEMENT│ │ IMPROVEMENT │
   │     2      │ │     1      │ │     3     │ │     4     │ │      5      │
   │  Signal &  │→│ Evidence-  │→│ Pre-Mortem│→│ Closed-   │→│ Alignment & │
   │  Drift     │ │ Gated      │ │ Ship-Gate │ │ Loop      │ │ Escalation  │
   │  Sentinel  │ │ Prioritizn │ │ (build?)  │ │ (worked?) │ │ (who knows?)│
   └────────────┘ └────────────┘ └───────────┘ └───────────┘ └─────────────┘
        sense   →    decide    →   de-risk   →    learn    →    align
```

- **Improvement 2 (sense)** keeps the substrate fresh and flags when reality diverges from the docs.
- **Improvement 1 (decide)** turns fresh evidence into an evidence-gated priority order.
- **Improvement 3 (de-risk)** stops a confident-but-wrong bet before engineering builds it.
- **Improvement 4 (learn)** checks whether what shipped actually worked and writes the next bet.
- **Improvement 5 (align)** broadcasts every decision with its provenance and routes the rare strategic call to the human.

Improvement 4's output ("this bet failed / this assumption was wrong") is itself an Evidence Store write that feeds Improvement 2's drift detection and Improvement 1's next prioritization — **the loop closes.**

### Anti-MAST design rules (applied to every pod)

| MAST bucket (% of failures) | Countermeasure baked into this architecture |
|---|---|
| Specification/design (41.8%) | The gate sequence above; each pod has a typed input contract and a single explicit "definition of done." Agents may not terminate a stage until its DoD object validates. |
| Inter-agent misalignment (36.9%) | Hand-offs are typed payloads carrying `evidence_ids[]`, not prose. No agent trusts another's summary; it re-reads the cited source. |
| Verification failures (21.3%) | Every pod where a confident-wrong call is expensive has a **named adversarial verifier** with the power to block or force-escalate (Improvements 1, 3, 4, 5). |

---

### The full agent roster

Seventeen named roles across the five pods (four of them adversarial verifiers). A human reads this as the org chart of the team they are supervising. Adversarial verifiers are marked ⚔.

| Role | Pod | One-line mandate | Primary systems it touches |
|---|---|---|---|
| Evidence Librarian | 1 | Owns the Evidence Store; resolves every claim to cited records | `~~knowledge base`, all sense-sources |
| Prioritization Analyst | 1 | Proposes RICE/ICE scores, each component citation-backed | `~~product analytics`, `~~user feedback`, `~~project tracker` |
| ⚔ Evidence Adversary | 1 | Must break the top N items or certify no disconfirming evidence | Evidence Store (read), `~~project tracker` (block) |
| Signal Ingestor | 2 | Scheduled pulls; clusters raw signal into cited themes | `~~product analytics`, `~~user feedback`, `~~meeting transcription` |
| Drift Sentinel | 2 | Diffs live signal vs. standing strategy docs; flags divergence | `~~knowledge base`, `~~project tracker`, `~~chat` |
| Synthesis Editor | 2 | Writes the digest + drift log; proposes (never commits) doc edits | `~~knowledge base` |
| Spec Author | 3 | Drafts the PRD (the plugin's existing `write-spec`) | `~~knowledge base` |
| Assumption Mapper | 3 | Extracts load-bearing assumptions; tags evidence strength | Evidence Store, `~~knowledge base` |
| ⚔ Pre-Mortem Red Team | 3 | Argues the feature already failed; names cheapest killer test | Evidence Store, ship-gate payload |
| Discovery Runner | 3 | Designs + launches the assumption test | experimentation tool, `~~product analytics` |
| Launch Tracker | 4 | Pre-registers predicted metric + target + decision date at ship | Evidence Store, `~~project tracker` |
| Adoption Auditor | 4 | Pulls actual outcome at decision_date; compares to target | `~~product analytics` |
| Outcome Adjudicator | 4 | Renders iterate / hold / double-down / kill | `~~project tracker`, `~~knowledge base` |
| ⚔ Victory-Bias Auditor | 4 | Blocks "success" verdicts that didn't clear the pre-registered target | Evidence Store, `~~chat` |
| Alignment Broadcaster | 5 | Emits audience-tailored decision updates with evidence + dissent | `~~chat`, `~~email`, `~~knowledge base` |
| Escalation Router | 5 | Routes the rare strategic call to the right human with a brief | `~~chat`, `~~email`, `~~calendar` |
| ⚔ Consensus Checker | 5 | Detects agent/commitment conflicts; blocks until reconciled | `~~project tracker`, all pods |

### How the plugin's existing 7 skills are absorbed (not discarded)

The current skills are good *capabilities* trapped in a request-driven, read-only shell. Each becomes a role inside a pod — same expertise, now continuous, cross-checked, and able to act.

| Today (assistant skill) | Becomes (autonomous role/pod) | The upgrade |
|---|---|---|
| `/write-spec` | Spec Author + Assumption Mapper (Imp. 3) | A Red Team now argues against it; riskiest assumption must be tested before commit |
| `/roadmap-update` | Prioritization Analyst (Imp. 1) | Scores must cite Evidence Store records; an Adversary can block; writes the tracker field |
| `/metrics-review` | Adoption Auditor + Signal Ingestor (Imp. 2, 4) | Runs continuously, not on demand; feeds the closed loop instead of a one-shot scorecard |
| `/synthesize-research` | Signal Ingestor + Synthesis Editor (Imp. 2) | Continuous ingestion + drift detection vs. on-demand synthesis |
| `/competitive-brief` | Signal Ingestor (competitive lane) (Imp. 2) | Becomes a standing monitor that writes competitive evidence records |
| `/stakeholder-update` | Alignment Broadcaster (Imp. 5) | Fired automatically on every decision, with provenance + dissent attached |
| `/brainstorm` | Pre-Mortem Red Team's generative half (Imp. 3) | Divergent thinking is retained, but now paired with adversarial convergence and a test |

This is the migration story: **no capability is thrown away; each is promoted from "advice on request" to "a cross-checked role in a continuous loop."**

## Part 4 — The five improvements

Each follows the same five-part structure the brief requires:
**(1)** failure mode + evidence · **(2)** the multi-agent change (roles, coordination/hand-off/cross-check, systems with READ→WRITE/ACT) · **(3)** safety + when a human is pulled in · **(4)** metrics watched + alert thresholds · **(5)** why high-impact.

---

### Improvement 1 — Evidence-Gated Prioritization Pod

> Replaces the plugin's conversational, opinion-fed `RICE`/`MoSCoW` scoring (you give it the numbers, it formats them) with a pod that *derives* priority from real signal, refuses any score it cannot cite, and runs a standing adversary against the top of the backlog.

**(1) Failure mode it closes + evidence.**
Closes **F1 (HiPPO / prioritization without evidence)** and **F5/hallucinated needs**. Today `roadmap-update` and `write-spec` will happily produce a RICE table from numbers a stakeholder asserts — the tool launders an opinion into a quantitative-looking artifact. HiPPO is named as *"one of the most significant impediments to evidence-based decision-making"* (Kaushik/Kohavi). And because opinion is a poor predictor — only **~1/3 of expert-designed bets improve the metric** (Kohavi/Microsoft) — an un-grounded priority order is close to a coin flip dressed as rigor.

**(2) The multi-agent change.**
Named roles and how they coordinate:

- **Evidence Librarian** — owns the Evidence Store. Continuously indexes signal (fed by Improvement 2) and resolves each backlog item to the records that bear on its Reach, Impact, and Confidence.
- **Prioritization Analyst** — proposes RICE/ICE scores, but every component of every score must carry `evidence_ids[]`. A Confidence score with no linked evidence is auto-clamped to the floor.
- **Evidence Adversary** *(adversarial verifier)* — its only job is to **break the top N items**. For each, it must either surface a disconfirming Evidence Store record (a contradicting metric, a support trend that says the pain is elsewhere) or certify "no disconfirming evidence found." It can **block** an item from entering "Now" and force it to "Needs evidence." This is the cross-check that prevents a confident-wrong reprioritization.

Hand-off: Librarian → Analyst (typed `{item, evidence_ids[]}`) → Adversary (returns `{verdict, dissent, evidence_ids[]}`) → write. No prose summaries pass between them; every stage re-reads cited records (anti-context-collapse).

Systems & **READ→WRITE/ACT** operations:
- `~~product analytics` (Amplitude/Pendo): **READ** feature usage, funnel drop-off, segment retention → ground "Impact"/"Reach."
- `~~user feedback` (Intercom) + `~~competitive intelligence` (Similarweb): **READ** request volume, churn reasons, competitive gaps.
- `~~project tracker` (Linear/Jira): **READ** the current backlog; **WRITE** the priority/`RICE` field and `Now/Next/Later` label on each item; **WRITE** a comment with the evidence-linked rationale + the Adversary's dissent.
- `~~knowledge base` (Notion): **WRITE** the Evidence Store records and the prioritization decision log.

**(3) Safety + when a human is pulled in.**
Auto-allowed: reordering **Next/Later** items, attaching evidence, demoting an item to "Needs evidence." **Human required** when a reprioritization (a) moves an item into or out of committed **Now**, (b) touches an item above a size threshold (e.g. > 1 eng-sprint), (c) overrides a stakeholder's explicit prior commitment, or (d) the Adversary's dissent is non-empty. In every escalation the human sees the score, the citations, *and* the dissent — so a HiPPO override is now an explicit, logged act against visible evidence, not a silent default.

**(4) Metrics watched + alert thresholds.**
- **Evidence coverage of the backlog** = % of `Now`+`Next` items with ≥1 linked Evidence Store record. **Alert if < 80%.**
- **HiPPO-override rate** = % of human reprioritizations that contradict the evidence-derived order. **Alert if > 20% in a rolling month** (the org is reverting to opinion).
- **Confidence-clamp rate** = % of proposed scores clamped for missing evidence. **Alert if > 40%** (signal pipeline is starving).
- **Forecast error** = predicted vs. actual on the Reach/Impact of shipped Now-items (fed back by Improvement 4). **Alert if median error > 2×.**

**(5) Why high-impact.**
Prioritization is the **highest-leverage decision in product** — it multiplies or wastes every downstream engineering hour. Fixing the *input* to the entire delivery system (what we build next, and why) dominates fixing any single artifact. It also converts the plugin's existing RICE/MoSCoW knowledge from "format my opinion" into "earn your slot with evidence," which is the difference between a calculator and a PM.

---

### Improvement 2 — Always-On Signal Ingestion + Drift Sentinel

> The plugin only senses the world when you run `/metrics-review` or `/synthesize-research`. This pod runs continuously, keeps the Evidence Store fresh, and — crucially — *diffs live reality against the strategy docs* and raises a flag when they diverge.

**(1) Failure mode it closes + evidence.**
Closes **F4 (stale signal / roadmap & context drift)** and the *missing/stale customer + analytics signal* mode. Torres' continuous discovery exists precisely because on-demand synthesis lets *"outdated assumptions linger"*; her prescription is *weekly* contact and continuous mapping. Separately, MAST names **"context collapse / agents retain stale context"** as a top failure mode — a stale Evidence Store poisons every other pod, so freshness is a system-wide safety property, not a nicety.

**(2) The multi-agent change.**

- **Signal Ingestor** — scheduled (e.g. daily) pulls from every sense-source, dedupes and clusters raw signal into themes, and writes them to the Evidence Store with `captured_at` + `strength`.
- **Drift Sentinel** — diffs the *current* signal against the *standing* strategy artifacts (roadmap bets, PRD assumptions, personas) and classifies each divergence as **confirmed / contradicted / ambiguous**. Example: a persona claims "users abandon at billing"; analytics now shows abandonment moved to onboarding → `contradicted`.
- **Synthesis Editor** — writes the digest and the drift log. It is **deliberately not allowed** to edit canonical strategy docs; it writes to a "Signal Digest" page and *proposes* doc edits as suggestions. (This boundary is itself the anti-misalignment / anti-overreach control.)

Cross-check: the Sentinel cannot raise a `contradicted` flag without citing both the doc claim and the contradicting Evidence Store record — no flag without two-sided evidence. This stops the Sentinel from hallucinating drift.

Systems & **READ→WRITE/ACT** operations:
- `~~product analytics`: **READ** metric time-series + cohort/retention curves on a schedule.
- `~~user feedback` (Intercom): **READ** new tickets/requests; tag-cluster them.
- `~~meeting transcription` (Fireflies): **READ** new customer-call transcripts; extract verbatim needs.
- `~~knowledge base` (Notion): **READ** current personas/PRDs/roadmap; **WRITE** the Signal Digest + drift log + freshness annotations (`last-validated: <date>`).
- `~~project tracker`: **WRITE** a "stale assumption" investigation ticket when a `contradicted` flag persists.
- `~~chat` (Slack): **WRITE** a digest + high-severity drift alerts to the product channel.

**(3) Safety + when a human is pulled in.**
Auto-allowed: writing the digest, annotating freshness, opening investigation tickets. **Human required** to ratify any *edit to a canonical strategy artifact* (persona, strategy doc, committed roadmap bet) — the Sentinel proposes, the human/strategy-owner ratifies. **Human pulled in** when a `contradicted` flag lands on a *committed Now bet* (it may mean the in-flight work is now wrong) or when drift flags age past SLA.

**(4) Metrics watched + alert thresholds.**
- **Signal freshness** = age of the newest ingested record per source. **Alert if any source > 7 days stale** (the pipe is broken).
- **Open unresolved drift flags. Alert if count > 10, or any single flag ages > 14 days.**
- **Contradicted-assumption count on committed bets. Alert if ≥ 1** (you may be building on a falsified premise — page the owner).
- **% of personas/PRDs with `last-validated` older than 90 days. Alert if > 30%.**

**(5) Why high-impact.**
This is the **sense organ** of the whole system and the upstream supplier to every other pod. It directly closes the gap between *what the org believes* and *what is actually true* — the root cause of shipping the wrong thing. A prioritization pod (Imp. 1) is only as good as the freshness of its evidence; this pod guarantees that freshness continuously instead of whenever someone remembers to ask.

---

### Improvement 3 — Pre-Mortem / Adversarial Ship-Gate

> The plugin's `write-spec` produces a confident, well-structured PRD — and nothing ever argues it will fail. This pod makes "build it" a *gate*, not a default: every load-bearing assumption is extracted, a red team argues the feature flops, and the riskiest weakest-evidence assumption must be tested before engineering commits.

**(1) Failure mode it closes + evidence.**
Closes **F5 (confidently shipping the wrong thing)**, reinforced by **F2** and **hallucinated needs**. The math is brutal: only **~1/3 of expert bets move the metric** (Kohavi), so a confidently-written PRD is *more likely wrong than right*. And the multi-agent literature is explicit that **verification failures are 21.3% of all MAST failures** and that systems routinely "terminate before the job is actually finished" — i.e. *you must staff a dedicated verifier; a self-graded agent will rubber-stamp itself.* Torres supplies the constructive form: test the **riskiest assumption with the weakest evidence** before building.

**(2) The multi-agent change.**

- **Spec Author** — drafts the PRD (this is the plugin's existing `write-spec` capability, retained).
- **Assumption Mapper** — extracts every load-bearing assumption ("enterprises will pay for SSO," "users want this in the editor not settings"), tags each with evidence strength from the Evidence Store, and plots them on Torres' riskiness × evidence map.
- **Pre-Mortem Red Team** *(adversarial verifier)* — assumes the feature *already shipped and failed* and must produce the **strongest disconfirming case** plus the **cheapest experiment to kill the single riskiest, weakest-evidence assumption.** It is structurally opposed to the Author. The spec **cannot advance to "Committed"** until the top-risk assumption has either (a) a passing test result or (b) strong existing evidence on record.
- **Discovery Runner** — designs and launches that cheapest test (fake-door, prototype test, targeted survey, A/B).

Hand-off & cross-check: Author → Mapper (`{assumptions[], strength}`) → Red Team (`{kill_case, riskiest_assumption, proposed_test}`) → Runner. The Red Team's verdict object is mandatory in the ship-gate payload; an empty kill-case is itself rejected (the Red Team must do real work, not pass).

Systems & **READ→WRITE/ACT** operations:
- `~~knowledge base`: **READ** prior research/specs; **WRITE** the PRD + the assumption ledger + the Red Team verdict.
- `~~product analytics`: **READ** baselines for the success metric; **ACT/WRITE** define the experiment's target cohort + guardrail metrics (or, if no experimentation tool is connected, **WRITE** the experiment spec and flag it for human setup).
- experimentation / feature-flag tool (when connected): **ACT** stand up the A/B test or fake-door for the riskiest assumption.
- `~~project tracker`: **WRITE** discovery/spike tickets for the test; **gate** the build epic on `assumption-status = tested|evidenced` (the build ticket literally cannot start until the gate clears).

**(3) Safety + when a human is pulled in.**
**Human is the final ship-gate approver** — always. The approval payload *must* include the Red Team's kill-case and any untested top-risk assumptions, so the human approves with the strongest counter-argument in front of them. **Hard human stop** (no auto-progression ever) for features touching pricing, billing, data deletion, security, or anything irreversible/customer-trust-bearing. The pod can de-risk and recommend; it cannot commit an irreversible bet.

**(4) Metrics watched + alert thresholds.**
- **Assumption coverage** = % of load-bearing assumptions with a test or strong evidence before commit. **Alert if < 70%.**
- **Pre-ship kill/redirect rate** = % of specs the gate sends back. A *healthy* system kills some bets (F2 says ~⅔ shouldn't ship as-is). **Alert if = 0% over a quarter** — the gate is rubber-stamping (verification failure).
- **Predicted-vs-actual hit rate** on specs that passed the gate (fed by Imp. 4). **Alert if < 50%** (the gate is letting losers through).
- **Red Team override rate** = % of gate blocks a human overrides. **Alert if > 30%** (either the Red Team is miscalibrated, or HiPPO is back).

**(5) Why high-impact.**
This attacks the single most expensive mistake in product — **building the wrong thing with conviction**. One avoided quarter-long build of a feature that lands in the "80% never used" bucket pays for the entire system. It is also the highest-stakes place to put an adversary, because confident prose is exactly where LLMs are most dangerous.

---

### Improvement 4 — Closed-Loop Launch → Metrics → Next Bet

> The plugin ends at "here's your deliverable, want me to follow up?" There is no loop. This pod registers every shipped bet with its *predicted* success metric, checks the *actual* outcome after the decision window, renders an iterate/hold/kill verdict, and writes the next bet (or the sunset ticket) back to the roadmap.

**(1) Failure mode it closes + evidence.**
Closes **F3 (shipped ≠ adopted / feature factory)** and the *no closed loop launch→metrics→next bet* mode head-on. Pendo: **80% of features rarely or never used**; Standish: **64%**; Perri's build trap: teams measured on output, blind to outcome. The plugin *cannot even see* this problem because it never records what a launch was supposed to achieve. A closed loop is the only structural cure for a feature factory.

**(2) The multi-agent change.**

- **Launch Tracker** — at ship time, registers `{feature, predicted_metric, target, decision_date}` pulled from the PRD's success-metrics section into the Evidence Store. Pre-registration is the anti-goalpost-moving control.
- **Adoption Auditor** — after `decision_date`, pulls the *actual* metric (adoption, retention lift, feature usage, funnel impact) and compares to the pre-registered target.
- **Outcome Adjudicator** — renders **iterate / hold / double-down / kill** with the actual-vs-target delta cited.
- **Victory-Bias Auditor** *(adversarial verifier)* — checks the Adjudicator against the *pre-registered* target, not a post-hoc redefinition. It **blocks** any "double-down / success" verdict whose metric did not clear the *original* target, and flags "declared victory on a moved goalpost." This is the cross-check that prevents the most seductive confident-wrong call: convincing yourself a flop succeeded.

Hand-off: Tracker (at ship) → Auditor (at decision_date) → Adjudicator → Victory-Bias Auditor → write. The pre-registered target is the shared contract that keeps all four honest.

Systems & **READ→WRITE/ACT** operations:
- `~~product analytics`: **READ** post-launch adoption/retention/feature-usage for the registered metric.
- `~~project tracker`: **READ** shipped items + their linked PRDs; **WRITE** follow-on iterate tickets, **WRITE** deprecation/sunset tickets for losers, **WRITE** roadmap status transitions (`Shipped → Validated | Iterating | Sunsetting`).
- `~~knowledge base`: **WRITE** the launch retro + decision log (provenance for every verdict).
- `~~chat`: **WRITE** the verdict to the team channel ("Feature X hit 23% of its 60% adoption target by day 30 → recommend sunset").

**(3) Safety + when a human is pulled in.**
Auto-allowed: pulling metrics, writing retros, opening iterate tickets, posting findings. **Human required** to approve any **kill/sunset of a live, customer-facing feature** (irreversible, affects real users) and any **double-down that reallocates significant capacity.** The pod's job is to make the verdict *undeniable and pre-registered* so the human's rare call is a 30-second confirmation, not an investigation.

**(4) Metrics watched + alert thresholds.**
- **Adoption vs. target** per launch. **Alert if < 40% of target by decision_date.**
- **% of launches with a pre-registered success metric. Alert if < 90%** (bets are shipping blind — the feature factory is reasserting itself).
- **Prediction calibration** (Brier-style: how close predicted outcomes track actuals). **Alert if calibration degrades 2 periods running.**
- **Kill/sunset rate.** Given F3, a healthy portfolio retires losers. **Alert if kill rate ≈ 0 over two quarters** — nothing is ever being cut, which *is* the feature-factory signature.

**(5) Why high-impact.**
This is the loop that **turns a faster feature factory into a learning system.** Without it, every other improvement just helps the org ship the wrong things more efficiently. It also retro-feeds Improvements 1 and 2 (failed bets become evidence; falsified assumptions become drift flags), which is what makes the whole system *compound* over time instead of repeating mistakes.

---

### Improvement 5 — Stakeholder Alignment & Escalation Router

> The plugin's `/stakeholder-update` is a one-shot draft a human runs and sends. In an autonomous system the real risk is the opposite: agents making moves nobody saw, eroding trust until leadership pulls the plug. This pod is the **trust and control plane** — it broadcasts every autonomous decision with its evidence and dissent, detects conflicts between agents or commitments, and routes the rare strategic call to the right human with a decision-ready brief.

**(1) Failure mode it closes + evidence.**
Closes **F6 stakeholder misalignment** — and it is the system's primary safety layer. MAST puts **inter-agent misalignment at 36.9% of all multi-agent failures** (the #2 category), and the broader autonomy data (41–86% naive failure) means *an autonomous PM that acts silently will sometimes be confidently wrong.* Therefore transparent decision provenance + a calibrated human escalation boundary are **requirements, not polish** — they are what make "human mostly watches metrics, makes the rare strategic call" actually safe.

**(2) The multi-agent change.**

- **Alignment Broadcaster** — every autonomous decision (a reprioritization, a ship-gate block, a kill verdict) emits a structured, *audience-tailored* update (exec / eng / customer-facing) carrying the decision, the evidence IDs, the confidence, **and the dissenting adversary view.** Reusing the plugin's strong `stakeholder-comms` templates — but now fired automatically with provenance attached.
- **Escalation Router** — classifies every decision by **reversibility × blast-radius × confidence** and routes only the rare strategic call to the named human, packaged as a decision-ready brief: situation, options, recommendation, the dissent, and a deadline. Everything reversible-and-confident flows without interrupting anyone.
- **Consensus Checker** *(adversarial verifier)* — continuously scans for **conflicts**: two pods producing contradictory recommendations, or an autonomous decision that violates a standing human/stakeholder commitment. On conflict it **blocks the action** and forces reconciliation or escalation. This is the anti-inter-agent-misalignment control made explicit (directly targeting MAST's 36.9% bucket).

Hand-off & cross-check: every pod's decision passes through the Consensus Checker before the Broadcaster announces it; conflicts short-circuit to the Router. No decision is announced as settled while a conflict is open.

Systems & **READ→WRITE/ACT** operations:
- `~~chat` (Slack): **WRITE** decision broadcasts to the right channels; **WRITE** threaded escalations that @-mention the owner.
- `~~email` (Gmail): **WRITE/draft** the exec digest and the decision-ready brief for the rare strategic call.
- `~~calendar` (Google Calendar): **READ** availability; **ACT** schedule the rare decision meeting when an escalation needs synchronous resolution.
- `~~knowledge base`: **WRITE** the decision log / ADR with full provenance (so "why did the system do that?" is always answerable).
- `~~project tracker`: **READ** standing commitments/assignments to detect conflicts.

**(3) Safety + when a human is pulled in.**
This pod *is* the human-in-the-loop definition for the whole system. A human is pulled in when **any** of: (a) the action is **irreversible** (kill a feature, change pricing, delete data); (b) blast-radius exceeds threshold (touches a committed quarter, >N customers, revenue); (c) **agents disagree** (Consensus Checker conflict); (d) **confidence is low** or the situation is novel/out-of-distribution; (e) a metric breaches a redline. Everything else the human simply *watches*. The Router is tuned so the human's inbox is the rare strategic call, not a firehose.

**(4) Metrics watched + alert thresholds.**
- **Escalation precision** = % of escalated decisions the human actually changes. **Alert if < 20%** (over-escalating — flooding the human) **or if human-reverses-auto-decisions > 10%** (under-escalating — the boundary is too loose and the system is acting wrongly).
- **Decision-acknowledgment latency** on escalations. **Alert if a routed strategic call is unacknowledged > 48h.**
- **Open unresolved conflicts (Consensus Checker). Alert if any conflict open > 24h.**
- **Stakeholder trust pulse** (lightweight periodic survey / reaction). **Alert if it drops 2 periods running** — the early-warning signal before leadership loses faith in autonomy.

**(5) Why high-impact.**
It is the difference between a system leadership *trusts to run* and one they shut off after the first silent wrong move. Calibrated escalation is precisely what lets the human step back to "watch metrics, make the rare call" — the entire premise of the goal. And targeting MAST's #2 failure category (inter-agent misalignment, 36.9%) is one of the highest-leverage reliability investments available.

---

## Part 5 — The human watch surface

The point of all five pods is that a human can **mostly watch metrics**. This is the single dashboard that makes that real — the headline metric per pod, its alert threshold, and the action the alert triggers. If none of these are firing, the system is running itself.

| # | Metric | Healthy | **Alert threshold** | Owner pod | Action when it fires |
|---|---|---|---|---|---|
| 1 | Backlog evidence coverage | ≥ 80% | **< 80%** | Evidence-Gated Prioritization | Starve-check Imp. 2 signal pipeline |
| 1 | HiPPO-override rate | < 20% | **> 20% / month** | Evidence-Gated Prioritization | Strategy review — org reverting to opinion |
| 2 | Signal freshness (per source) | < 7d | **any source > 7d** | Drift Sentinel | Fix the broken connector/pull |
| 2 | Contradicted assumption on a committed bet | 0 | **≥ 1** | Drift Sentinel | Page bet owner — premise may be falsified |
| 3 | Assumption coverage pre-commit | ≥ 70% | **< 70%** | Pre-Mortem Ship-Gate | Block commits until tested |
| 3 | Pre-ship kill/redirect rate | > 0% | **= 0% / quarter** | Pre-Mortem Ship-Gate | Gate is rubber-stamping — audit Red Team |
| 4 | Adoption vs. target per launch | ≥ target | **< 40% of target by decision_date** | Closed-Loop | Trigger iterate/kill verdict |
| 4 | Kill/sunset rate | > 0 | **≈ 0 over 2 quarters** | Closed-Loop | Feature-factory alarm — portfolio review |
| 4 | % launches with pre-registered metric | ≥ 90% | **< 90%** | Closed-Loop | Shipping blind — enforce registration |
| 5 | Escalation precision | ≥ 20% | **< 20% (flood) / reversals > 10% (loose)** | Alignment & Escalation | Re-tune the escalation boundary |
| 5 | Open Consensus-Checker conflicts | 0 | **any open > 24h** | Alignment & Escalation | Reconcile or escalate the conflict |
| 5 | Stakeholder trust pulse | stable/up | **down 2 periods running** | Alignment & Escalation | Trust eroding — review autonomy scope |

**The rare strategic call** (the only thing that *requires* the human, per Improvement 5's safety rules): an irreversible/high-blast-radius decision, an agent disagreement the Consensus Checker couldn't reconcile, a low-confidence/novel situation, or a redline breach. Everything else is watch-only.

---

## Part 6 — Failure-mode coverage matrix

Every failure mode named in the brief is closed by at least one improvement; the adversarial verifier column shows where a named adversary prevents a confident-wrong call.

| Brief failure mode | Closed by | Named adversarial verifier in play |
|---|---|---|
| Prioritization without evidence / HiPPO bias | **Imp. 1** | Evidence Adversary |
| Roadmap & context drift | **Imp. 2** | (Drift Sentinel two-sided-evidence rule) |
| Confidently shipping the wrong thing | **Imp. 3** (+ Imp. 1) | Pre-Mortem Red Team |
| Missing / stale customer + analytics signal | **Imp. 2** | — |
| No closed loop launch→metrics→next bet | **Imp. 4** | Victory-Bias Auditor |
| Hallucinated user needs | **Imp. 1 + Imp. 3** (no-claim-without-citation) | Evidence Adversary, Pre-Mortem Red Team |
| Stakeholder misalignment | **Imp. 5** | Consensus Checker |
| Shipped ≠ adopted | **Imp. 4** | Victory-Bias Auditor |

Four named adversarial verifiers across the system — Evidence Adversary (1), Pre-Mortem Red Team (3), Victory-Bias Auditor (4), Consensus Checker (5) — each placed exactly where a confident-wrong call is most expensive, which is the design lesson MAST's verification-failure category teaches.

---

## Part 7 — A single bet through the loop (worked trace)

Abstract architecture is cheap. Here is one real bet threading all five pods, to show where each hand-off, citation, and adversary actually bites. Setting: a B2B SaaS product; the proposed bet is **"Add SSO for enterprise."**

**T0 — Signal surfaces (Imp. 2, Drift Sentinel).**
The Signal Ingestor's scheduled pull notices three things in the last 7 days: 11 Intercom tickets mentioning "SAML / SSO," two Fireflies sales-call transcripts where SSO was a blocker, and a Similarweb note that a competitor just shipped SSO. It writes 14 Evidence Store records (`ev-1041 … ev-1054`), each with `source_uri`, `captured_at`, `strength`. The Drift Sentinel diffs this against the current roadmap, sees SSO is *not* a Now/Next bet, and raises an `ambiguous` drift flag: "rising enterprise auth demand not represented on roadmap."

**T1 — Prioritization (Imp. 1).**
The Evidence Librarian resolves the new SSO candidate to `ev-1041…1054`. The Prioritization Analyst proposes RICE: Reach (cites `ev-1041` ticket volume + `ev-1049` segment size), Impact (cites `ev-1052` two stalled enterprise deals), Confidence (cites the competitor signal). Score lands it in "Next." The **Evidence Adversary** runs: it surfaces `ev-1050` — a support cluster showing the *larger* churn driver this quarter is onboarding time-to-value, not auth. Verdict: SSO is real but **not the top bet**; the Adversary blocks an attempt to jump it straight into "Now." Because moving an enterprise commitment is above threshold, this escalates (Imp. 5) — the human glances, agrees SSO is "Next," done in 20 seconds with the dissent in front of them.

**T2 — De-risk before build (Imp. 3, Ship-Gate).**
SSO matures to a spec. The Spec Author drafts the PRD; the Assumption Mapper extracts load-bearing assumptions and tags evidence strength. The riskiest, weakest-evidence one: *"enterprises will adopt within 30 days of availability, not just ask for it in deals."* The **Pre-Mortem Red Team** writes the failure case: "SSO ships, sits unused, because the real blocker was procurement not auth — we built a checkbox, not adoption." It proposes the cheapest test: a fake-door + outreach to the 11 ticket-openers and 2 stalled deals to confirm *intent to enable*, not just *desire to see it listed*. The build epic in the tracker is gated on `assumption-status`. The Discovery Runner launches the test.

**T3 — Commit (human gate).**
The test comes back: 9 of 13 contacted accounts confirm they would enable within 30 days; the procurement worry was real for 4. The Ship-Gate's approval payload — PRD + Red Team kill-case + test result — goes to the human, who approves the build with a scoped first version. (Had the test failed, the gate would have sent it back, saving a multi-sprint build of an unused feature — the F2/F3 save.) The PRD's success metric ("≥ 60% of eligible enterprise accounts enable SSO within 30 days of launch") is recorded.

**T4 — Ship + register (Imp. 4, Launch Tracker).**
On ship, the Launch Tracker pre-registers `{feature: SSO, predicted_metric: enterprise SSO-enable rate, target: 60% @ 30d, decision_date: T+30d}` to the Evidence Store. The Alignment Broadcaster (Imp. 5) posts a launch note to `#product` and a tailored line in the exec digest, each citing the evidence trail.

**T5 — Learn (Imp. 4, decision_date).**
At T+30d the Adoption Auditor pulls actual enable-rate from analytics: **38%**. The Outcome Adjudicator drafts "iterate." The **Victory-Bias Auditor** checks against the *pre-registered 60%*, blocks any "success/double-down" framing, and confirms "iterate, not validated — 38% < 60% target." It writes an iterate ticket ("reduce enable friction; investigate procurement step") and posts the verdict. That 38%-vs-60% gap is itself written back as Evidence Store records — which the Drift Sentinel (Imp. 2) now treats as a contradicted assumption on a shipped bet, and which the Prioritization Analyst (Imp. 1) uses to rank the *iterate* work. **The loop has closed and fed itself.**

**Where the human actually touched it:** twice — a 20-second priority confirmation (T1) and a 2-minute scoped build approval (T3). Everything else ran. That is the target operating ratio.

---

## Part 8 — Implementation sequencing (crawl → walk → run)

Do not build all five pods at once — that is the naive-swarm mistake MAST punishes (41–86% failure). Build the substrate, then add autonomy one pod at a time, gating each on the previous one's reliability.

**Crawl — substrate + read-only autonomy (lowest risk, highest dependency).**
1. **Evidence Store** first (Imp. 0, the substrate). Nothing else is trustworthy without it.
2. **Improvement 2 (Signal + Drift Sentinel)** next, in **read-and-suggest-only** mode. It writes only the Signal Digest + drift flags; it touches no canonical doc and no ticket. This is safe to run continuously on day one and immediately delivers value (fresh signal), while you build trust in its precision. Its `contradicted`-flag false-positive rate is the gate to the next phase.

**Walk — decision support with adversaries, human still acts.**
3. **Improvement 1 (Evidence-Gated Prioritization)** in **propose-only** mode: it writes scores + the Evidence Adversary's dissent as tracker *comments*, but a human still sets the priority field. You are now grading the Adversary's catch rate.
4. **Improvement 3 (Ship-Gate)** in **advisory** mode: the Red Team's kill-case is attached to specs, the assumption test runs, but the build-gate is enforced by a human reading the payload, not by automation.

**Run — closed loop + calibrated write/act.**
5. Turn on **write/act** for the reversible operations in Imp. 1 and Imp. 3 (reorder Next/Later, open spike tickets, set non-committed labels) once their adversaries are calibrated (override rate in band).
6. **Improvement 4 (Closed Loop)** — now there is enough shipped-with-pre-registered-metric history for the Victory-Bias Auditor to be meaningful. This is last because it depends on every prior pod having produced honest, pre-registered bets.
7. **Improvement 5 (Alignment & Escalation)** is woven through from the start (it is the safety plane), but its **Escalation Router** is *tuned* during Walk and *trusted* during Run, using escalation-precision as the dial.

**Dependency in one line:** Evidence Store → Sentinel(2) → Prioritization(1) → Ship-Gate(3) → Closed-Loop(4), with Alignment(5) spanning all of them. You can stop at any phase and still be strictly better than the assistant-only baseline.

---

## Part 9 — Anti-goals: where autonomy must stop

Autonomy is a means, not the point. Naming what this system must **not** do is as important as what it does — over-autonomy is its own failure mode, and the research (41–86% naive failure) says the unsafe move is removing the human from irreversible decisions.

- **It does not set strategy or vision.** It executes within a human-set strategy and surfaces when reality contradicts that strategy (Imp. 2). Choosing the company's direction remains a human act.
- **It does not make irreversible calls alone.** Pricing, billing, data deletion, security posture, killing a live customer-facing feature, public commitments — always human-gated (Imp. 3, 4, 5 safety rules). The system can prepare the decision to a one-click brief; it cannot pull the trigger.
- **It does not manufacture evidence.** No-claim-without-citation is absolute. If the Evidence Store is thin, the correct behavior is to *flag the gap and slow down*, not to confidently fill it with a plausible-sounding invented user need (the F1/F5 trap).
- **It does not optimize a single metric into the ground.** Every pod with a target metric also carries guardrail metrics (Imp. 3), so "move enable-rate" cannot be satisfied by degrading something else unseen.
- **It does not hide its reasoning.** Every autonomous decision is broadcast with its evidence and its adversary's dissent (Imp. 5). A system whose decisions cannot be audited is one leadership will, correctly, switch off.
- **It does not silence the adversary to ship faster.** The Evidence Adversary, Red Team, Victory-Bias Auditor, and Consensus Checker have standing power to block or escalate. A configuration that lets the "builder" agents overrule the verifiers to hit a date re-creates exactly the confident-wrong failure the whole system exists to prevent.

The test of success is not "how much did the system do unattended" — it is **"did the human spend their scarce judgment only on the rare, genuinely strategic, hard-to-reverse calls, while trusting the loop to run everything else with evidence and cross-checks?"**

---

## Sources

- Pendo — *2019 Feature Adoption Report* (80% of features rarely/never used; 12% drive 80% of usage): https://www.pendo.io/resources/the-2019-feature-adoption-report/ · coverage: https://wraltechwire.com/2020/01/28/pendo-study-with-80-of-features-not-used-software-execs-re-evaluating-success-metrics/
- Standish Group CHAOS data (64% of features rarely-to-never used; 45% never / 19% rarely), via Ant Murphy: https://www.antmurphy.me/newsletter/why-you-should-remove-features
- Ronny Kohavi et al. — *Online Experimentation at Microsoft* (~⅓ of well-designed experiments improve the target metric): https://exp-platform.com/Documents/ExP_DMCaseStudies.pdf · O'Reilly summary: https://www.oreilly.com/radar/the-sobering-truth-about-the-impact-of-your-business-ideas/
- HiPPO (Avinash Kaushik / Ronny Kohavi) — ExP Platform: https://exp-platform.com/hippo/ · Kaushik on data-driven culture: https://www.kaushik.net/avinash/seven-steps-to-creating-a-data-driven-decision-making-culture/
- Cemri, Pan, Yang et al. — *Why Do Multi-Agent LLM Systems Fail?* (MAST taxonomy; 41–86.7% failure; 14 modes across spec/design 41.8%, inter-agent misalignment 36.9%, verification 21.3%), arXiv:2503.13657: https://arxiv.org/abs/2503.13657
- Agent reliability framing (error compounding, stale context, ReliabilityBench/Vending-Bench): https://simmering.dev/blog/agent-benchmarks/
- Teresa Torres — *Continuous Discovery Habits* / Opportunity Solution Trees (weekly contact; test riskiest weakest-evidence assumptions): https://www.producttalk.org/opportunity-solution-trees/
- Melissa Perri — *Escaping the Build Trap* / feature factory (output vs. outcome): https://www.befreed.ai/book/escaping-the-build-trap-by-melissa-perri

---

*Baseline-audit figures (7 skills, zero write/act matches, 34 human-in-loop gates) are derived directly from the plugin files in this worktree: `README.md`, `.claude-plugin/plugin.json`, `.mcp.json`, `CONNECTORS.md`, and `skills/*/SKILL.md`.*
