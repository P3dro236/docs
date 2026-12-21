---
id: skill.plan
title: Delivery Planning and Approval Packaging
kind: skill
status: active
version: 0.1.0
owner: role.tech-lead
aliases: [skill-plan, delivery-planning]
tags: [planning, roadmap, dependencies, approval-gate, mermaid]
depends_on: [core.constitution, core.approvals, core.grill-me-policy, core.orchestration-policy, role.tech-lead, template.plan]
related: [command.plan, workflow.new-project, workflow.existing-project, skill.plan-critique, skill.architect, skill.task-split, skill.cost-estimate]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Delivery Planning and Approval Packaging

## Trigger and Exclusions

- **Trigger**: Explicit `/plan`, moving from discovery/architecture to an executable delivery plan, or revising an existing plan revision after scope or architectural changes.
- **Exclusions**:
  - Do NOT write production implementation code inside `/plan`.
  - Do NOT treat a draft plan as approved until it passes [skill.plan-critique](../plan-critique/SKILL.md), independent review (or explicit single-session disclosure), and explicit user approval tied to the exact plan revision.
  - Do NOT re-run full discovery questionnaires if requirements are already settled in `.agents/decisions/`; inspect first.

## Read Only These Prerequisites

- [core/approvals.md](../../core/approvals.md)
- [core/orchestration-policy.md](../../core/orchestration-policy.md)
- [templates/PLAN.md](../../templates/PLAN.md)
- Project `.agents/state.md`, `.agents/decisions/index.md`, `.agents/decisions/overrides.md`, and active ADRs or interview logs

## Inputs and Permissions

- **Required inputs**: Settled scope/exclusions, selected architecture direction (or delta scope for existing systems), target environments, and quality/security constraints.
- **Host permissions needed**: `read-only` to inspect workspace; `workspace-write` to save the versioned plan under `.agents/plans/`. Markdown never grants host access.

## Ordered Procedure and Decision Points

1. **Confirm settled foundations**: Verify scope, explicit exclusions, key constraints, and unresolved `pending` questions from `.agents/decisions/`. Surface any blocking gap before sequencing tasks.
2. **Order technical foundations first**: Sequence schemas, public contracts ([skill.contract-design](../contract-design/SKILL.md)), data integrity rules ([skill.data-model](../data-model/SKILL.md)), and core runtime infrastructure strictly ahead of parallel feature tasks.
3. **Draft the versioned plan artifact** using [templates/PLAN.md](../../templates/PLAN.md):
   - Assign an explicit plan revision number (for example, `revision 1`, `revision 2`).
   - Include applicable sections only (omit irrelevant boilerplate): scope and explicit exclusions, PRD/acceptance criteria, ordered phases/tasks, Mermaid dependency/delivery graph, file ownership boundaries, test/verification strategy, risks and mitigations, operating cost expectations (via [skill.cost-estimate](../cost-estimate/SKILL.md) when recurring spend applies), and rollback notes.
4. **Run adversarial critique and independent review**:
   - Invoke [skill.plan-critique](../plan-critique/SKILL.md) (`role.critic`) to challenge hidden assumptions, contradictions, and overengineering.
   - Have an independent reviewer inspect the revised plan. Resolve confirmed findings and bump the revision number if material structure changes.
   - If only one session is available, explicitly disclose that independent plan review is pending and ask the user whether to proceed.
5. **Present the explicit approval closing**: Summarize scope, exclusions, plan revision number, key trade-offs, and any unresolved commitments, then ask explicitly for approval of that exact revision (silence remains `pending` per [core/approvals.md](../../core/approvals.md)).
6. **Bind approval to revision**: Record affirmative user approval against the exact plan revision in `.agents/decisions/index.md` and `.agents/state.md`. If a material constraint later shifts, invalidate only dependent sections.

## Fallback When Tools Are Unavailable

- **Single-session host**: Perform structured self-critique using [skill.plan-critique](../plan-critique/SKILL.md) criteria, disclose lack of independent review explicitly in the approval prompt, and wait for user decision.
- **Read-only workspace**: Present the complete versioned plan inline with revision ID for user review and manual saving.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Saved versioned plan in `.agents/plans/` containing Mermaid dependency graph, explicit exclusions, risk/test mapping, critique resolution notes, and an explicit approval prompt referencing the exact revision number.
- **Failure / stagnation behavior**: Never start implementation on an unapproved or self-approved plan. If critique uncovers an unresolvable requirement contradiction, stop planning and route back to [skill.grill-me](../grill-me/SKILL.md).

## Local State Updates

- Writes `.agents/plans/plan-rev-<N>.md` and updates `.agents/state.md` and `.agents/decisions/index.md` with approval status (`awaiting-approval` -> `approved-rev-<N>`).

## Related Knowledge and Sources

- Policies & Templates: [core/approvals.md](../../core/approvals.md), [templates/PLAN.md](../../templates/PLAN.md)
- Skills: [skill.plan-critique](../plan-critique/SKILL.md), [skill.architect](../architect/SKILL.md), [skill.task-split](../task-split/SKILL.md)
- Provenance: `phase-0-spec` (`GRILL-ME-SPECIFICATION.md`, `MULTI-AGENT-ORCHESTRATION.md`, `SKILLS-INVENTORY.md`).
