---
id: core.quality-policy
title: Quality, Testing, Review, and Evidence Policy
kind: policy
status: active
version: 0.1.0
aliases: [quality-policy, testing-policy, code-review-policy, evidence]
tags: [core, quality, testing, tdd, code-review, evidence, verification]
depends_on: [core.constitution, core.approvals]
related: [core.security-policy, core.design-policy, core.orchestration-policy, template.finding]
updated: 2026-12-21
---

# Quality, Testing, Review, and Evidence Policy

This policy establishes a unified, evidence-based verification loop across every engineering discipline.

## Bounded Review and Remediation Loop

Apply the same structured loop to architecture, performance, frontend, accessibility, UX, databases, code, documentation, functional requirements, and security:

1. Select applicable checks proportional to project risk and stage.
2. Assign distinct roles: **reviewer** (identifies findings), **correction owner** (implements fixes), and **independent verifier** (revalidates fixes and checks regressions).
3. Record each finding with a stable ID, severity, affected revision, expected behavior, and redacted evidence ([templates/FINDING.md](../templates/FINDING.md)).
4. Verify the original defect, inspect adjacent regressions, and log any newly discovered findings.
5. Reopen failed fixes explicitly rather than quietly marking them resolved.
6. **Three-attempt escalation rule**: After three consecutive attempts without measurable progress on one root cause, stop looping, preserve evidence, and escalate according to [orchestration-policy.md](orchestration-policy.md#stagnation-and-escalation).

## Testing Policy

- **Critical TDD**: Use Test-Driven Development for critical behavior and core business rules: write a failing example first, implement the minimal correct behavior, and refactor while keeping tests green.
- **Risk-based layers**: For non-critical behavior, combine unit, contract, integration, end-to-end, and manual verification proportionate to failure impact.
- **Meaningful coverage targets**: Define per-project coverage targets and written rationale; a raw coverage percentage alone never proves production readiness.
- **Requirement changes**: When a requested requirement changes, update affected tests autonomously and link old and new expectations in the change summary. Never weaken or delete unrelated assertions to make a suite pass.

## Code Review and Engineering Standards

- **Reuse before creating**: Inspect existing modules for reuse before writing new abstractions; extract shared rules only when their reasons to change align.
- **Dependencies and releases**: Prefer supported LTS releases and official version-specific documentation. Add third-party dependencies only when native or existing solutions impose substantial complexity or reliability risk. Audit license compatibility and ongoing maintenance cost; prefer established security libraries over custom cryptography or auth primitives.
- **Clarity and documentation**: Document public APIs and non-obvious business logic or trade-offs in English.
- **Complexity indicators**: Treat file size, function length, and cyclomatic complexity thresholds as review indicators that prompt architectural inspection, not mechanical rules.
- **Technical debt and cleanup**: Log unrelated debt observed during review without expanding current scope. Remove dead code, unused imports, or unused packages **only after explicit user approval** ([approvals.md](approvals.md)).

## Evidence and Completion Standards

- Map every acceptance criterion to a concrete verification check and recorded outcome.
- Cover edge and resilience states where relevant: loading, empty, partial, permission-denied, error, retry, concurrent modification, and offline behavior.
- Mark every criterion explicitly as one of: `pass`, `fail`, `blocked`, `unverified`, or `inapplicable` (with justification).
- Report **functional** and **visual** verdicts separately so passing functional tests never mask visual or UX defects.
- Prohibit simulated production behavior, abandoned placeholders, stubbed critical paths, or fabricated completion claims.
