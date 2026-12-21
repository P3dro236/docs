---
id: skill.dispute-resolution
title: Evidence-Based Technical Dispute Resolution
kind: skill
status: active
version: 0.1.0
owner: role.arbiter
aliases: [skill-dispute-resolution, technical-arbitration]
tags: [orchestration, arbitration, conflicts, evidence, governance]
depends_on: [core.orchestration-policy, core.memory-policy, core.approvals, role.arbiter]
related: [skill.plan-critique, skill.review, skill.integration, skill.architect, template.adr]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Evidence-Based Technical Dispute Resolution

## Trigger and Exclusions

- **Trigger**: Two agents, specialists, or reviewers reach conflicting technical conclusions (for example, Author vs. Critic on architecture, Implementer vs. Reviewer on severity/remediation, or two specialists contesting a contract boundary) and cannot reconcile in one structured exchange.
- **Exclusions**:
  - The Arbiter MUST be a third specialist distinct from both contending parties whenever multi-agent execution is available.
  - Do NOT arbitrate user-commitment conflicts (product scope, budget, risk acceptance, architecture shifts, legal/privacy trade-offs); escalate those directly to the user with neutral options.
  - Do NOT split the difference artificially ("compromise") when empirical evidence or precedence proves one position wrong.

## Read Only These Prerequisites

- [core/memory-policy.md](../../core/memory-policy.md) (Authority Resolution Order)
- [core/orchestration-policy.md](../../core/orchestration-policy.md)
- [core/approvals.md](../../core/approvals.md)
- Both contending positions with their cited code, test, policy, or specification evidence

## Inputs and Permissions

- **Required inputs**: Exact dispute statement, Position A + evidence, Position B + evidence, relevant project overrides/ADRs, and affected files/contracts.
- **Host permissions needed**: Strictly `read-only` (plus running a single discriminating read-only verification test if needed to settle a factual dispute).

## Ordered Procedure and Decision Points

1. **Classify the dispute type**:
   - *Authority / Policy precedence*: Resolve strictly by the hierarchy in [core/memory-policy.md](../../core/memory-policy.md) (Latest explicit user instruction -> Local approved decisions/overrides -> Project constitution -> Local preferences -> Personal profile -> Shared library -> General reference).
   - *Factual / Empirical behavior*: Check exact code, official specification, or run one discriminating test/benchmark to establish ground truth.
   - *Technical engineering trade-off* (within approved scope): Evaluate against approved project priorities (correctness, maintainability, relevant scale dimension, simplicity, security).
   - *User commitment / Product / Risk acceptance*: Stop arbitration immediately and escalate neutrally to the user.
2. **Audit evidence quality from both sides**: Strip unsupported rhetoric, personal style preferences, and unverified assumptions; compare only observed code paths, failing tests, policy clauses, and measurable constraints.
3. **Render a binding technical decision (or user escalation packet)**:
   - State the ruling clearly (`Adopt Position A`, `Adopt Position B`, `Adopt Synthesized Option C`, or `Escalate to User`).
   - Cite exact evidence and authority precedence justifying the decision.
   - State what condition or new evidence would reopen the ruling.
4. **Record durable decisions**: If the resolution establishes a lasting architectural or contract rule, instruct the Tech Lead / Architect to log an ADR or override entry in `.agents/decisions/`.

## Fallback When Tools Are Unavailable

- **Single-session host**: Lay out Position A, Position B, the exact evidence for each, and the precedence rule transparently; for any non-trivial unresolved trade-off, present the concise comparison directly to the user rather than pretending an independent third arbiter ruled.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Concise arbitration record documenting the exact contested question, evidence audited from each side, precedence/criteria applied, final ruling (or neutral user escalation), and reopening conditions.
- **Failure / stagnation behavior**: If neither side has sufficient evidence to settle a factual question, define the single discriminating experiment needed and pause dependent work until that evidence is collected.

## Local State Updates

- Appends ruling summary to the active task/review record or `.agents/decisions/index.md` if it creates a durable precedent.

## Related Knowledge and Sources

- Policies & Role: [core/memory-policy.md](../../core/memory-policy.md), [core/orchestration-policy.md](../../core/orchestration-policy.md), [agents/arbiter.md](../../agents/arbiter.md)
- Skills: [skill.plan-critique](../plan-critique/SKILL.md), [skill.review](../review/SKILL.md), [skill.integration](../integration/SKILL.md)
- Provenance: `phase-0-spec` (`MULTI-AGENT-ORCHESTRATION.md`, `MEMORY-POLICY.md`, `SKILLS-INVENTORY.md`).
