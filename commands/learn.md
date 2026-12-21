---
id: command.learn
title: "Command: /learn"
kind: command
status: active
version: 0.1.0
owner: role.maintainer
target_skill: skill.learn
aliases:
  - "/learn"
depends_on:
  - area.core
  - role.maintainer
related:
  - skill.learn
  - skill.improve
  - workflow.maintenance
  - template.override
tags:
  - learning
  - memory
  - lessons
---

# /learn

## Command & Aliases

- **Canonical Command**: `/learn`
- **Aliases**: None
- **Plain-English Invocation**: "Record this lesson locally", "Capture a project learning and its scope", or "Log a recurring pitfall for future sessions."

## Primary Owner & Target Skill

- **Primary Owner**: [Maintainer](../agents/maintainer.md) (`role.maintainer`)
- **Target Skill**: `skill.learn`

## Preconditions & Scope Filter

- **Preconditions**: A concrete, evidence-backed engineering lesson, recurring mistake, or local operational constraint discovered during work.
- **Scope Filter**: Strictly enforce the three-store separation in [Memory Policy](../core/memory-policy.md):
  - **Project-specific lessons** stay in local `.agents/` records (`promotion_status: local-only`).
  - **Personal durable preferences** belong outside the shared clone in the user's private personal profile (never committed to the shared repo).
  - **Shared library promotion** of any project-derived lesson requires explicit user approval and sanitization before touching the shared `docs` clone.

## Execution Steps

1. Announce `skill.learn` and capture the concrete lesson: trigger/context, root cause or rule, observed evidence, affected scope, and invalidation condition.
2. Classify scope (`project-local`, `personal-preference`, or `candidate-for-shared-promotion`). Do not infer a global rule from an isolated local constraint.
3. Redact all secrets, credentials, personal identifiers, and local absolute filesystem paths.
4. Record the lesson locally in `.agents/lessons/` (or `.agents/decisions/overrides.md` if it overrides a shared rule) with explicit `promotion_status` (`local-only`, `pending-approval`, or `promoted`).
5. If the lesson generalizes safely across projects, present a concise sanitized promotion proposal to the user without modifying the shared clone until approved.

## Approval Gates

- Invoking `/learn` **never grants host permissions** and **never promotes project-derived lessons into the shared `docs` library automatically**—promotion requires explicit user approval (see [Memory Policy](../core/memory-policy.md)).

## Exit Evidence

- **Local Record with Promotion Status**: Saved sanitized local lesson record citing scope, evidence, invalidation trigger, and explicit `promotion_status` (plus optional user approval prompt if shared promotion is proposed).

## Fallback Behavior

- **Private Personal Preference**: Note clearly that personal defaults belong outside the shared Git clone; do not commit them to the repository.
- **Unverified Speculation**: Do not record unverified guesses as lessons; cite concrete observed evidence or mark as a hypothesis to verify.
