---
id: command.grill-me
title: "Command: /grill-me"
kind: command
status: active
version: 0.1.0
owner: role.product-manager
target_skill: skill.grill-me
aliases:
  - "/grill-me"
depends_on:
  - area.core
  - role.product-manager
related:
  - skill.grill-me
  - skill.scope-filter
  - skill.question-filter
  - workflow.new-project
  - template.interview
tags:
  - discovery
  - interview
  - requirements
---

# /grill-me

## Command & Aliases

- **Canonical Command**: `/grill-me`
- **Aliases**: None
- **Plain-English Invocation**: "Interview me about this project", "Run product discovery questions", or "Challenge assumptions and clarify scope."

## Primary Owner & Target Skill

- **Primary Owner**: [Product Manager](../agents/product-manager.md) (`role.product-manager`)
- **Target Skill**: `skill.grill-me`

## Preconditions & Scope Filter

- **Preconditions**: User goal or artifact to evaluate, plus read access to any existing `.agents/` decisions, interviews, and repository context.
- **Scope Filter**: Run `skill.scope-filter` and `skill.question-filter` first per [Grill Me Policy](../core/grill-me-policy.md). Skip already-answered questions unless a conflict, obsolescence, or material new scope exists. Explicit `/grill-me` may reopen a previously settled topic. A known, bounded trivial edit should bypass full discovery unless the user explicitly asks to interview.

## Execution Steps

1. Announce `skill.grill-me` and read local state, prior interviews, decisions, and affected files before asking anything.
2. Classify each candidate question (`inspect`, `infer`, `ask`, or `defer`), deciding conventional non-material details autonomously with recorded assumptions and invalidation conditions.
3. Ask adaptive batches of independent questions using stable question IDs (asking single blocking questions first before dependent branches). Present neutral choices without attaching automatic per-question recommendations.
4. Cover only relevant branches from [Grill Me Policy](../core/grill-me-policy.md) (problem/outcome, audience, languages, maturity stage, platforms, budget, actors/permissions, UX/brand, data/external services, production targets, AI justification, or existing-system delta).
5. If the user responds "I don't know", explain trade-offs in plain language and ask again. Propose missing features separately for explicit include/defer decisions.
6. Reconcile answers strictly by question ID without shifting answers silently; mark contradictions or ambiguities `pending`.
7. Persist verbatim user answers in the original language paired with an English summary in `.agents/interviews/` using [Interview Template](../templates/INTERVIEW.md).

## Approval Gates

- Invoking `/grill-me` **never grants host permissions**, adds proposed enhancements to the backlog by implication, or authorizes implementation.
- Implementation still requires explicit approval of a reviewed plan via [/plan](./plan.md).

## Exit Evidence

- **Decision Log & Pending Issues**: Saved interview record with stable question IDs, verbatim original answers, English summary, recorded assumptions/exclusions, and explicit list of any `pending` contradictions or unresolved decisions.

## Fallback Behavior

- **Session Interruption Mid-Interview**: Save all answered question IDs and remaining pending IDs immediately before checkpointing or handoff so the next session never repeats settled questions.
- **No Write Access to `.agents/`**: Output the complete structured interview log inline so the user can save it manually.
