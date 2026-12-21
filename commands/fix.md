---
id: command.fix
title: "Command: /fix"
kind: command
status: active
version: 0.1.0
owner: role.remediation
target_skill: skill.fix
aliases:
  - "/fix"
depends_on:
  - area.core
  - role.remediation
related:
  - skill.fix
  - skill.debug
  - skill.remediation
  - role.qa
  - role.verifier
  - workflow.bug-fix
  - workflow.audit-cycle
  - template.finding
tags:
  - bug-fix
  - remediation
  - regression
---

# /fix

## Command & Aliases

- **Canonical Command**: `/fix`
- **Aliases**: None
- **Plain-English Invocation**: "Fix this bug", "Correct the root cause of a defect", or "Remediate a confirmed finding with regression tests."

## Primary Owner & Target Skill

- **Primary Owner**: [Remediation Engineer](../agents/remediation.md) (`role.remediation`)
- **Target Skill**: `skill.fix`

## Preconditions & Scope Filter

- **Preconditions**: Confirmed expected behavior and either a reproducible failing symptom/test (from [/debug](./debug.md)) or a confirmed finding record ([Finding Template](../templates/FINDING.md)).
- **Scope Filter**: Keep changes strictly scoped to correcting the confirmed root cause and protecting against regression. Do not bundle unrelated refactors, formatting sweeps, or dead-code removals.

## Execution Steps

1. Announce `skill.fix` and verify expected behavior against approved specifications, tests, and local overrides before editing code.
2. Confirm or construct a minimal failing reproduction test proving the defect exists on the current revision (if root cause is unclear, run [/debug](./debug.md) first).
3. Branch from `staging` on a focused `fix/<slug>` purpose branch per [Git Policy](../core/git-policy.md).
4. Implement the smallest clean root-cause correction without weakening unrelated assertions or masking symptoms.
5. Run the reproduction test (confirming it now passes), adjacent regression tests, linter, and type-check/build.
6. Hand off the diff and verification packet to the [Code Reviewer](../agents/code-reviewer.md) and, for audit findings, to a distinct [Independent Verifier](../agents/verifier.md) (`verifier != fixer`).

## Approval Gates

- Invoking `/fix` **never grants host permissions** or bypasses approval gates for architectural changes, breaking contract changes, real-data migrations, merges to `main`, or deploys (see [Approvals](../core/approvals.md)).
- Remediation never self-closes a formal audit finding; closure requires independent revalidation.

## Exit Evidence

- **Reproduction & Passing Regression**: Failing-before / passing-after reproduction proof, focused root-cause diff, passing regression suite output, exact commit hash, and handoff for independent review/verification.

## Fallback Behavior

- **Cannot Reproduce**: Stop guessing; return to [/debug](./debug.md) to isolate a reproducible symptom or propose the next discriminating check.
- **Three Stagnant Fix Attempts**: Preserve diagnostic evidence, stop iterating on the same approach, and escalate to the [Tech Lead](../agents/tech-lead.md) for context rotation or specialist help without marking the issue resolved.
