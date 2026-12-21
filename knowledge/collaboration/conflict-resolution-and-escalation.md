---
id: knowledge.collaboration.conflict-resolution
title: "Technical Conflict Resolution, Arbitration, and Human Escalation Protocols"
kind: knowledge
domain: collaboration
status: active
version: 0.1.0
aliases: [conflict-resolution, arbitration, dispute-resolution, escalation, knowledge.collaboration.conflict-resolution--approval-gates, knowledge.collaboration.escalation]
covers: [knowledge.collaboration.conflict-resolution, knowledge.collaboration.escalation]
tags: [collaboration, conflict-resolution, escalation, governance]
depends_on: [core.orchestration-policy, core.approvals]
related: [knowledge.collaboration.integration, knowledge.quality.code-review]
sources: ["https://google.github.io/eng-practices/review/reviewer/standard.html", "https://www.anthropic.com/engineering/building-effective-agents", "https://adr.github.io/"]
updated: 2026-12-21
---

# Technical Conflict Resolution, Arbitration, and Human Escalation Protocols

## Problem, Applicability, and Counterexamples

Breaks technical deadlocks objectively without author self-approval, stops runaway agent retry loops, and brings high-impact or irreversible decisions to human owners with clear options.

**When to use**: Disagreements between producer and reviewer roles, conflicting architectural assumptions across parallel workers, repeated test/build failures, or any action crossing a mandatory approval gate.

**When to avoid / Counterexamples**:
- Never trigger formal arbitration when a deterministic test, compiler check, benchmark, or explicit repository policy settles the question immediately.

## Mechanism and Worked Example

### Evidence-Based Technical Conflict Resolution and Arbitration
Resolve technical disputes in four bounded steps:
1. **Separate fact from preference**: Check governing contracts first (`core/constitution.md`, `core/security-policy.md`, ADRs, RFCs, standard specs, reproducible test outputs).
2. **One bounded technical exchange**: Each side states concrete risks, reversibility, and evidence (file:line, benchmark, standard clause) in <= 1 concise round—prohibit endless debate loops.
3. **Independent arbitration (`role.arbiter`)**: If unresolved, escalate to an independent arbiter role (never the producer self-approving) that weighs reversibility, blast radius, and policy compliance to issue a binding technical verdict.
4. **Record durable precedent**: If the dispute exposes an undocumented project convention, record the decision in an ADR (`knowledge.product.adr`) so the same debate never repeats.

### Structured Escalation Triggers and Decision Packets
Escalate immediately to the human owner when any of these objective triggers fire:
- **Policy / approval gates (`core/approvals.md`)**: Initial implementation start, architectural pivot, paid API/cloud commitment, production deploy, `main` merge, PR open/merge, or dead-code/dependency deletion.
- **Ambiguous or contradictory requirements**: Business rules cannot be inferred safely without guessing user intent.
- **Bounded retry exhaustion**: **2 consecutive failed remediation loops** on the same defect or blocker (prevents token burn and thrashing).
- **Missing external access/credentials**: Unreachable private registry, missing secret, or manual local host verification.

**Escalation Packet Standard** (keep concise—<= 15 lines): (1) Exact blocker & evidence, (2) 2–3 concrete options with cost/risk trade-offs, (3) Recommended safe default, (4) What remains paused until decided.

**Worked Example (unexecuted escalation packet):**

```markdown
<!-- Unexecuted example — concise human escalation packet -->
## Escalation Required: Billing Checkout Integration Mode
- **Trigger**: Architecture & PCI-scope decision (`core/approvals.md`) blocking `T3-billing`.
- **Options**:
  1. **Hosted Stripe Checkout (Recommended default)**: Lowest PCI scope (SAQ-A), fastest delivery (~1 day), minimal custom UI styling.
  2. **Embedded Payment Elements**: Custom in-app checkout branding, higher frontend test surface, SAQ-A/A-EP review required.
- **Paused**: `src/modules/billing/checkout/*` (all other milestone tasks unaffected).
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Negligible (reuses `templates/FINDING.md` and `core/approvals.md`).
- **Maintenance impact**: Enforce the 2-retry escalation cap strictly—unlimited autonomous retries waste compute and routinely introduce worse regressions.
- **Testing strategy**: Audit multi-agent transcripts periodically to confirm zero silent bypasses of approval gates and zero author self-approvals.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Letting an implementing agent override `role.security-auditor` or `role.code-reviewer`; spinning 5+ failed fix attempts hoping tests turn green; escalating vague open-ended questions ("what should I do?") with zero concrete options; silently assuming a business rule and shipping without noting the assumption.
- **Multi-agent guidance**: Bind escalation caps (`max_remediation_loops: 2`) inside the orchestrator harness so deadlocks surface deterministically.
- **Compatible approaches**: Aligns with [Code Review](../quality/code-review.md), [Integration Gates and Durable Checkpoints](./integration-and-checkpoints.md), and `core.approvals`.

## Simpler Alternatives and Migration Path

- **Minimal default**: Direct human decision on PR comment whenever reviewer and author disagree after one round.
- **Migration path**: PR comment escalation -> 2-retry cap + structured escalation packet -> dedicated `role.arbiter` for multi-agent pipelines.
- **Validation checklist**:
  - [ ] Producer roles never self-approve disputed blocking findings.
  - [ ] Repeated remediation loops escalate automatically after 2 failed attempts.
  - [ ] Every human escalation states concrete options, trade-offs, and a recommended default.
  - [ ] Zero approval-gated actions execute without explicit user confirmation.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://google.github.io/eng-practices/review/reviewer/standard.html | Google | Engineering Practices: Resolving Conflicts in Code Review (current) | 2026-12-21 | Fact-based dispute resolution and escalation when reviewer consensus stalls |
| https://www.anthropic.com/engineering/building-effective-agents | Anthropic Engineering | Building Effective Agents (Dec 2024) | 2026-12-21 | Bounding evaluator-optimizer loops and surfacing human checkpoints on high-stakes actions |
| https://adr.github.io/ | ADR Community | Architectural Decision Records (current) | 2026-12-21 | Recording resolved architectural disputes as durable repository precedent |
