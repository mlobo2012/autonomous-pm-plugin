# Autonomous PM

Anthropic's plugin advises. Autonomous PM operates.

Built on [Anthropic's product-management plugin v1.2.0](https://github.com/anthropics), Autonomous PM keeps the useful PM skills and adds an operating layer: a 17-agent product team, a shared evidence substrate, and deterministic gates that decide when the system may act and when a human must approve.

This is for PMs, founders, and product operators who already have their work spread across Linear or Jira, Notion, Slack, Amplitude or Pendo, support tickets, sales calls, and customer research. The goal is simple: move from asking an assistant for advice to supervising a product-management loop that senses, decides, de-risks, learns, and keeps stakeholders aligned.

## What you get out of the box (inherited from Anthropic's plugin)

- `write-spec` - turns a product idea or problem into a clear PRD with requirements, scope, success metrics, and open questions.
- `roadmap-update` - helps create, refresh, or reprioritise a roadmap using familiar product planning formats.
- `stakeholder-update` - drafts status updates for executives, engineering, customers, or cross-functional partners.
- `synthesize-research` - turns interviews, surveys, support tickets, and notes into themes, personas, and opportunities.
- `competitive-brief` - creates a competitor brief with feature comparisons, positioning, and strategic implications.
- `metrics-review` - reviews product metrics, trends, targets, and follow-up actions.
- `brainstorm` (`product-brainstorming`) - stress-tests product ideas, explores problem spaces, and generates options.

## What's net-new in Autonomous PM

1. **The right to act on your systems (gated WRITE/ACT)**
   - **How:** Agents operate over your connector MCPs - Linear/Jira, Notion, Slack, Amplitude, Pendo, Intercom, Fireflies, and more. Two hooks, `hooks/evidence-gate.sh` and `hooks/human-escalation.sh`, decide whether an action can proceed automatically or must stop for human approval.
   - **Use case:** "reprioritise my backlog from this week's signal" actually moves the Linear cards, opens the investigation ticket, and posts the Slack update when the action is reversible and well-evidenced.

2. **Evidence substrate + no-claim-without-citation gate**
   - **How:** `lib/evidence.py` records source-backed evidence, and `hooks/evidence-gate.sh` blocks any score, verdict, or decision payload that does not cite a real evidence record.
   - **Use case:** It kills HiPPO. Nothing gets prioritised "because the CEO asked"; it cites a metric, ticket cluster, or transcript, or it is rejected.

3. **Adversarial verifiers that argue against the confident call**
   - **How:** Four verifiers - Evidence Adversary, Pre-Mortem Red Team, Victory-Bias Auditor, and Consensus Checker - are placed where confident mistakes are most expensive. `lib/launch.py` makes "validated" impossible below the pre-registered target.
   - **Use case:** "spec out SSO" returns the strongest case it will flop plus the cheapest test to kill the risk first.

4. **Always-on sensing + drift detection**
   - **How:** Signal Ingestor keeps fresh customer, analytics, competitive, and meeting evidence flowing. Drift Sentinel uses the `lib/drift.py` two-sided rule: it cannot call a roadmap assumption contradicted without both the documented claim and the opposing signal.
   - **Use case:** "which roadmap assumptions did the last two weeks of data just falsify?" is pushed proactively instead of waiting for a quarterly review.

5. **Closed loop with memory**
   - **How:** Launch Tracker pre-registers the target, Adoption Auditor pulls actuals at the decision date, and Outcome Adjudicator writes the next bet, iterate ticket, or sunset recommendation.
   - **Use case:** "did what we shipped last quarter get adopted, and what should we cut?" becomes a routine operating question with an evidence trail.

6. **Calibrated human-escalation boundary**
   - **How:** `lib/escalation.py` and `hooks/human-escalation.sh` classify each action by reversibility, blast radius, confidence, and agent disagreement.
   - **Use case:** You watch a dashboard and get pinged only for the rare call ("kill this live feature?"), not "which competitor should I analyse?"

## The 17 agents across 5 pods

| Role | Pod | Mandate |
|---|---|---|
| Evidence Librarian | Pod 1 - Evidence-Gated Prioritization | Owns the Evidence Store; resolves every claim to cited records |
| Prioritization Analyst | Pod 1 - Evidence-Gated Prioritization | Proposes RICE/ICE scores, each component citation-backed |
| ⚔ Evidence Adversary | Pod 1 - Evidence-Gated Prioritization | Must break the top N items or certify no disconfirming evidence |
| Signal Ingestor | Pod 2 - Signal + Drift | Scheduled pulls; clusters raw signal into cited themes |
| Drift Sentinel | Pod 2 - Signal + Drift | Diffs live signal vs. standing strategy docs; flags divergence |
| Synthesis Editor | Pod 2 - Signal + Drift | Writes the digest + drift log; proposes (never commits) doc edits |
| Spec Author | Pod 3 - Pre-Mortem Ship-Gate | Drafts the PRD (the plugin's existing `write-spec`) |
| Assumption Mapper | Pod 3 - Pre-Mortem Ship-Gate | Extracts load-bearing assumptions; tags evidence strength |
| ⚔ Pre-Mortem Red Team | Pod 3 - Pre-Mortem Ship-Gate | Argues the feature already failed; names cheapest killer test |
| Discovery Runner | Pod 3 - Pre-Mortem Ship-Gate | Designs + launches the assumption test |
| Launch Tracker | Pod 4 - Closed-Loop | Pre-registers predicted metric + target + decision date at ship |
| Adoption Auditor | Pod 4 - Closed-Loop | Pulls actual outcome at decision_date; compares to target |
| Outcome Adjudicator | Pod 4 - Closed-Loop | Renders iterate / hold / double-down / kill |
| ⚔ Victory-Bias Auditor | Pod 4 - Closed-Loop | Blocks "success" verdicts that didn't clear the pre-registered target |
| Alignment Broadcaster | Pod 5 - Alignment & Escalation | Emits audience-tailored decision updates with evidence + dissent |
| Escalation Router | Pod 5 - Alignment & Escalation | Routes the rare strategic call to the right human with a brief |
| ⚔ Consensus Checker | Pod 5 - Alignment & Escalation | Detects agent/commitment conflicts; blocks until reconciled |

## How to install

Install from the public repo marketplace:

```bash
claude plugin marketplace add mlobo2012/autonomous-pm-plugin
claude plugin install autonomous-pm
```

For local development, point Claude Code at this plugin directory:

```bash
claude --plugin-dir /path/to/autonomous-pm-plugin
```

To switch on live operation, connect your own systems through their MCP servers: Linear or Jira for the roadmap, Notion for knowledge, Amplitude or Pendo for metrics, Slack for broadcasts, and your research/support sources for customer signal. Without those connections, the enforcement spine and demo cycle still run, but live writes and always-on pulls cannot know your real product world.

## HONESTY BOUNDARY

a working multi-agent PM system with a real enforcement spine you can run today; always-on unattended autonomy switches on when you connect your own Linear/Notion/Amplitude

It is not zero-setup full autonomy out of the box. You install the plugin, connect your own tools, choose the autonomy scope you trust, and let the gates decide which actions are safe to run and which need a human.

## Sources

- Pendo 2019 Feature Adoption Report (80% of features rarely/never used): https://www.pendo.io/resources/the-2019-feature-adoption-report/ (coverage: https://wraltechwire.com/2020/01/28/pendo-study-with-80-of-features-not-used-software-execs-re-evaluating-success-metrics/)
- Standish Group CHAOS (64% rarely-to-never used): https://www.antmurphy.me/newsletter/why-you-should-remove-features
- Kohavi et al. Online Experimentation at Microsoft (~1/3 of experiments improve the metric): https://exp-platform.com/Documents/ExP_DMCaseStudies.pdf (O'Reilly: https://www.oreilly.com/radar/the-sobering-truth-about-the-impact-of-your-business-ideas/)
- HiPPO (Kaushik / Kohavi, ExP Platform): https://exp-platform.com/hippo/ (Kaushik: https://www.kaushik.net/avinash/seven-steps-to-creating-a-data-driven-decision-making-culture/)
- Cemri et al. Why Do Multi-Agent LLM Systems Fail? MAST taxonomy, 41-86.7% failure, arXiv:2503.13657: https://arxiv.org/abs/2503.13657
- Teresa Torres Continuous Discovery Habits / Opportunity Solution Trees: https://www.producttalk.org/opportunity-solution-trees/
- Melissa Perri Escaping the Build Trap / feature factory: https://www.befreed.ai/book/escaping-the-build-trap-by-melissa-perri

## Running the tests

```bash
pip install -r requirements.txt   # only dependency is pytest
bash scripts/run-tests.sh          # unit + integration + hook tests + plugin validation
```

`scripts/e2e-claude-code.sh` runs offline and falls back to plugin validation when the `claude` CLI is not installed. `scripts/e2e-live-enforcement.sh` requires the `claude` CLI on your PATH and exits non-zero without it, by design, so it is not run in CI environments that lack Claude Code.
