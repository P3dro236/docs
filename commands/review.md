---
id: command.review
title: "Command: /review"
kind: command
status: active
version: 0.1.0
owner: role.code-reviewer
target_skill: skill.review
aliases:
  - "/review"
depends_on:
  - area.core
  - role.code-reviewer
related:
  - skill.review
  - skill.reuse-review
  - skill.unslop-code
  - role.tech-lead
  - workflow.new-feature
  - workflow.bug-fix
  - workflow.refactoring
  - template.finding
tags:
  - code-review
  - quality
  - diff
---

# /review

## Command & Aliases

- **Canonical Command**: `/review`
- **Aliases**: None
- **Plain-English Invocation**: "Review my local changes", "Inspect this diff against approved criteria", or "Run an independent code review."

## Primary Owner & Target Skill

- **Primary Owner**: [Code Reviewer](../agents/code-reviewer.md) (`role.code-reviewer`)
- **Target Skill**: `skill.review`

## Preconditions & Scope Filter

- **Preconditions**: A local Git diff, branch range, or change set, plus the approved scope/acceptance criteria and executed test/build evidence.
- **Scope Filter**: Inspect local repository changes only. Remote Pull Request review/approval operations occur ONLY on explicit user request per [Git Policy](../core/git-policy.md).

## Execution Steps

1. Announce `skill.review` and verify reviewer independence from the change author (disclosing honestly if running in a single-session fallback).
2. Inspect the exact local diff and surrounding context against approved acceptance criteria, frozen contracts, ADRs, and local overrides.
3. Evaluate correctness, edge/failure states, typing safety, error handling, security hygiene (checking for leaked secrets, private paths, or injection risks), reuse appropriateness (`skill.reuse-review`), unnecessary indirection (`skill.unslop-code`), dependency justification/licenses, and English documentation of public APIs.
4. Verify that claimed tests, linters, and builds were actually executed against the current revision without weakened assertions.
5. Record prioritized findings (`Critical`, `High`, `Medium`, `Low`, and non-blocking `Informational`) citing exact file paths, line ranges, concrete risk, and minimal remediation guidance.
6. Log unrelated technical debt separately without conflating it with blocking diff findings.
7. Issue an explicit verdict (`approved`, `changes-requested`, or `blocked`) tied to the exact revision.

## Approval Gates

- Invoking `/review` **never grants host permissions**, merges branches, or performs remote PR actions.
- `Critical` and `High` findings block integration into `staging` until corrected and re-reviewed.

## Exit Evidence

- **Prioritized Findings**: Structured review report with exact revision hash, severity-ranked findings (or zero-findings confirmation), reuse/dependency/privacy check summary, explicit verdict, and single-session disclosure if applicable.

## Fallback Behavior

- **Single-Session Host (Same Author)**: Perform a disciplined structured review pass, explicitly label it `self-review (independent review pending)`, and never claim independent sign-off.
- **Missing Test Evidence**: Flag unexecuted tests as a blocking gap rather than assuming correctness from static inspection alone.
