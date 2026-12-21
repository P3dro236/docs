---
id: skill.learn
title: Scoped Lesson Capture and Library Promotion Gate
kind: skill
status: active
version: 0.1.0
owner: role.maintainer
aliases: [skill-learn, lesson-capture]
tags: [learning, memory, lessons, governance, promotion-gate]
depends_on: [core.memory-policy, core.approvals, core.language, role.maintainer]
related: [command.learn, skill.docs, skill.improve, skill.source-review, integration.obsidian]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Scoped Lesson Capture and Library Promotion Gate

## Trigger and Exclusions

- **Trigger**: Explicit `/learn`, capturing a recurring pitfall, hard-won debugging lesson, workflow adjustment, or technical insight discovered during project work.
- **Exclusions**:
  - NEVER silently promote project-derived lessons into the shared `docs` library; promotion ALWAYS requires explicit user approval per [core/approvals.md](../../core/approvals.md) and [core/memory-policy.md](../../core/memory-policy.md).
  - NEVER store private user details, client names, credentials, or project-specific secrets inside shared `docs` candidates.

## Read Only These Prerequisites

- [core/memory-policy.md](../../core/memory-policy.md)
- [core/approvals.md](../../core/approvals.md)
- Existing `.agents/decisions/index.md`, `.agents/decisions/overrides.md`, and the incident/evidence behind the lesson

## Inputs and Permissions

- **Required inputs**: Observed problem/trigger, root cause, verified resolution or rule, scope (this project only vs. candidate for shared `docs`), and sanitized evidence.
- **Host permissions needed**: `workspace-write` inside project `.agents/` for local recording; shared `docs` edits ONLY after explicit user promotion approval.

## Ordered Procedure and Decision Points

1. **Verify the lesson is factual and actionable**: Distill the exact symptom, root cause, concrete preventive rule, and condition where the rule applies (avoid vague platitudes).
2. **Classify scope strictly across the three stores** ([core/memory-policy.md](../../core/memory-policy.md)):
   - **Project-local (default)**: Belongs in the project's `.agents/decisions/` (or `.agents/decisions/overrides.md` if it overrides a shared default for this project).
   - **Personal user preference**: Belongs strictly outside the shared `docs` clone in the user's personal profile.
   - **Shared-library candidate**: Generalizable engineering/process rule useful across unrelated projects, completely free of project-specific domain artifacts, paths, or private data.
3. **Record locally first**: Save the lesson in `.agents/decisions/` with date, context, rule, evidence, and `promotion_status: local-only | candidate-pending-approval`.
4. **Gate shared-library promotion**:
   - If the lesson looks genuinely generalizable, present a sanitized English summary showing which canonical `docs` file/ID it would improve and ask explicitly: *"Keep local only, or approve promotion into shared `docs`?"*
   - Only after explicit approval, route promotion through [skill.improve](../improve/SKILL.md) under normal branch and validation rules.

## Fallback When Tools Are Unavailable

- **Read-only workspace**: Present the formatted local lesson record inline for manual placement under `.agents/decisions/`, clearly stating `promotion_status: local-only`.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Saved local lesson record with concrete trigger/cause/rule, explicit scope classification (`project-local` vs. `personal` vs. `shared-candidate`), sanitized text (zero secrets/PII), and explicit `promotion_status`.
- **Failure / stagnation behavior**: If a proposed local lesson contradicts an approved project ADR or constitution rule, surface the conflict to the user before creating an override entry.

## Local State Updates

- Appends lesson to `.agents/decisions/` and updates `.agents/decisions/index.md` (plus optional external Obsidian note only if configured per [integrations/obsidian.md](../../integrations/obsidian.md)).

## Related Knowledge and Sources

- Policies: [core/memory-policy.md](../../core/memory-policy.md), [core/approvals.md](../../core/approvals.md)
- Skills: [skill.improve](../improve/SKILL.md), [skill.docs](../docs/SKILL.md)
- Provenance: `phase-0-spec` (`MEMORY-POLICY.md`, `MAINTENANCE.md`, `SKILLS-INVENTORY.md`).
