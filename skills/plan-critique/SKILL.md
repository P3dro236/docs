---
id: skill.plan-critique
title: Adversarial Plan Critique
kind: skill
status: active
version: 0.1.0
owner: role.critic
aliases: [skill-plan-critique, plan-challenge]
tags: [planning, critique, review, overengineering, risk]
depends_on: [core.constitution, core.grill-me-policy, core.orchestration-policy, role.critic]
related: [skill.plan, skill.architect, workflow.new-project, template.plan, template.finding]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Adversarial Plan Critique

## Trigger and Exclusions

- **Trigger**: Automatically required before requesting user approval on a new or materially revised delivery plan (`workflow.new-project`, `skill.plan`), or whenever a stakeholder asks to stress-test an architecture/delivery proposal.
- **Exclusions**:
  - The Critic MUST NOT write a competing implementation or silently rewrite the author's plan; critique only and return concrete counterexamples and questions.
  - Do NOT use for post-implementation diff inspection; use [skill.review](../review/SKILL.md) or [skill.audit](../audit/SKILL.md).

## Read Only These Prerequisites

- [core/constitution.md](../../core/constitution.md)
- [core/orchestration-policy.md](../../core/orchestration-policy.md)
- The draft plan revision, linked ADRs, `.agents/decisions/index.md`, and `.agents/decisions/overrides.md`

## Inputs and Permissions

- **Required inputs**: Target draft plan revision, user constraints/exclusions, and observed repository baseline (if existing project).
- **Host permissions needed**: Strictly `read-only`.

## Ordered Procedure and Decision Points

1. **Verify constraint alignment**: Cross-check every proposed phase, dependency, and assumption against user requirements, explicit exclusions, budget/scale targets, and `.agents/decisions/overrides.md`. Flag silent scope creep or dropped constraints.
2. **Hunt for contradictions and missing foundations**:
   - Check whether parallel tasks share write paths or depend on unfrozen schemas/interfaces.
   - Check whether migration, rollback, error/offline states, or security boundaries are deferred into vague future steps despite blocking first release.
3. **Challenge overengineering and premature complexity**:
   - Test every proposed service split, message queue, caching layer, abstraction layer, or external dependency against actual scale and team size.
   - Propose a concrete simpler baseline whenever complexity lacks observed justification.
4. **Stress-test failure modes and hidden assumptions**:
   - Construct concrete counterexamples (partial failure, concurrent edits, schema mismatch, post-credit cost spike, unavailable third-party API, single-session fallback).
   - Verify whether every acceptance criterion maps to an objective, executable check rather than hand-waving.
5. **Classify critique findings**:
   - `blocking`: Contradiction, broken dependency order, violated policy/override, or severe unmitigated risk.
   - `simplification`: Viable simpler path with lower maintenance/cost.
   - `assumption-check`: Unverified premise needing evidence or explicit invalidation criteria.
6. **Return structured critique to the plan author**: Require explicit disposition (`resolved`, `accepted-with-rationale`, or `escalated-to-user`) for every `blocking` item before approval closing.

## Fallback When Tools Are Unavailable

- **Single-session host**: Execute the critique checklist in a dedicated fresh-perspective pass and label output `self-critique (independent critic pending)` so the user knows no separate agent reviewed the plan.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Written critique report tied to the exact plan revision, listing concrete counterexamples, simplification options, dependency/ownership gaps, and clear `ready-for-approval` vs. `revise-plan` recommendation.
- **Failure / stagnation behavior**: If the plan author and critic disagree on a technical trade-off after one revision round, escalate to [skill.dispute-resolution](../dispute-resolution/SKILL.md) (`role.arbiter`) or present both options clearly to the user if it changes a user commitment.

## Local State Updates

- Read-only; critique notes are recorded in `.agents/plans/` or referenced by the plan revision log by the Tech Lead.

## Related Knowledge and Sources

- Policies & Roles: [core/orchestration-policy.md](../../core/orchestration-policy.md), [agents/critic.md](../../agents/critic.md)
- Skills: [skill.plan](../plan/SKILL.md), [skill.dispute-resolution](../dispute-resolution/SKILL.md)
- Provenance: `phase-0-spec` (`GRILL-ME-SPECIFICATION.md`, `MULTI-AGENT-ORCHESTRATION.md`, `SKILLS-INVENTORY.md`).
