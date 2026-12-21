---
id: skill.grill-me
title: Adaptive Discovery Interview (Grill Me)
kind: skill
status: active
version: 0.1.0
owner: role.product-manager
aliases: [skill-grill-me, adaptive-interview]
tags: [discovery, requirements, interview, product, scope]
depends_on: [core.grill-me-policy, core.language, core.approvals, role.product-manager, skill.scope-filter, skill.question-filter, template.interview]
related: [command.grill-me, workflow.new-project, skill.architect, skill.plan, skill.design]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Adaptive Discovery Interview (Grill Me)

## Trigger and Exclusions

- **Trigger**: Explicit `/grill-me`, starting a new product or major feature with material uncertainty, or reopening a previously settled requirement due to conflict, obsolescence, or new scope.
- **Exclusions**:
  - Do NOT trigger for bounded, reversible edits with clear intent (for example, "Make the Save button blue"); inspect tokens and execute directly.
  - Do NOT conduct competitor research by default; only official technical references and user-supplied visual references are in scope.
  - Do NOT run full architectural comparison inside the raw questionnaire; hand off technical options to [skill.architect](../architect/SKILL.md).

## Read Only These Prerequisites

- [core/grill-me-policy.md](../../core/grill-me-policy.md)
- [core/language.md](../../core/language.md)
- [templates/INTERVIEW.md](../../templates/INTERVIEW.md)
- Project `.agents/START-HERE.md`, `.agents/state.md`, `.agents/decisions/index.md`, and `.agents/decisions/overrides.md`

## Inputs and Permissions

- **Required inputs**: User request, existing workspace artifacts, and any prior interview/decision records.
- **Host permissions needed**: `read-only` to inspect workspace artifacts; `workspace-write` to record interview answers and pending items in `.agents/`. Markdown never grants host access.

## Ordered Procedure and Decision Points

1. **Inspect before asking**: Read local state and affected artifacts. Classify the request by uncertainty, reversibility, and blast radius. If bounded and unambiguous, bypass the interview and route straight to execution.
2. **Select applicable discovery branches**: Activate ONLY branches that fit the request (New Idea, Familiar Solution Check, New Product Constraints, Multiple Actors, User Interface, Data/External Services, Production Readiness, AI/Inference, Parallel Team Delivery, or Existing System Delta). Skip irrelevant branches.
3. **Filter every candidate question**:
   - Run [skill.scope-filter](../scope-filter/SKILL.md) to eliminate already settled or trivial items.
   - Run [skill.question-filter](../question-filter/SKILL.md) to partition candidates into `ask`, `infer` (with recorded assumption and invalidation rule), `inspect`, or `defer`.
4. **Ask in adaptive, neutral groups**:
   - Assign stable question IDs (`Q01`, `Q02`, ...); never renumber or silently shift answers across IDs when skipping or revisiting.
   - Ask a single blocking question first when downstream questions depend on its answer; otherwise batch independent questions concisely without arbitrary caps or padding.
   - Present neutral options without injecting an automatic recommendation per question. On "I don't know", explain concrete trade-offs in plain language and re-ask.
   - Propose missing capabilities separately as explicit optional proposals (include vs. defer)—never absorb suggestions implicitly into scope.
5. **Reconcile and preserve answers**:
   - Reconcile every user reply by exact ID. Mark ambiguous or contradictory replies `pending` rather than guessing.
   - Preserve quoted user answers verbatim in the user's language in `.agents/` alongside a concise English technical summary per [core/language.md](../../core/language.md).
6. **Surface policy conflicts immediately**: If a requested feature conflicts with an existing constraint (for example, hosted AI inference in a network-forbidden project), pause ONLY the conflicting branch, present alternatives, and request an explicit decision.
7. **Save before handoff**: Persist the decision log and open items before transitioning to [skill.architect](../architect/SKILL.md), [skill.design](../design/SKILL.md), or [skill.plan](../plan/SKILL.md).

## Fallback When Tools Are Unavailable

- **No workspace write access**: Output the complete structured interview log (with stable IDs, verbatim quotes, English summaries, assumptions, and pending questions) directly in the response so the user can save it manually.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Saved `.agents/` interview record using [templates/INTERVIEW.md](../../templates/INTERVIEW.md) containing stable IDs, verbatim quotes + English summaries, explicit scope inclusions/exclusions, recorded assumptions with invalidation triggers, and zero silent answer shifts.
- **Failure / stagnation behavior**: If critical answers remain ambiguous after targeted clarification, mark affected requirements `pending` and block downstream planning on those branches rather than fabricating user intent. Escalate after 3 stagnant rounds.

## Local State Updates

- Creates or updates `.agents/decisions/interview-<slug>.md` (or updates `.agents/decisions/index.md` and `.agents/state.md` with pending question IDs).

## Related Knowledge and Sources

- Policies: [core/grill-me-policy.md](../../core/grill-me-policy.md), [core/language.md](../../core/language.md)
- Skills: [skill.scope-filter](../scope-filter/SKILL.md), [skill.question-filter](../question-filter/SKILL.md), [skill.plan](../plan/SKILL.md)
- Provenance: `phase-0-spec` (`GRILL-ME-SPECIFICATION.md`, `SKILLS-INVENTORY.md`).
