---
id: skill.review
title: Independent Four-Pillar Code Review
kind: skill
status: active
version: 0.1.0
owner: role.code-reviewer
aliases: [skill-review, code-review-procedure]
tags: [code-review, quality, architecture, security, clean-code, diff]
depends_on: [core.quality-policy, core.approvals, core.git-policy, role.code-reviewer, skill.reuse-review, skill.unslop-code, template.finding]
related: [command.review, workflow.new-feature, workflow.bug-fix, workflow.refactoring, workflow.audit-cycle, skill.finding-triage, skill.independent-recheck]
source_ids: [phase-0-spec, SRC-012, SRC-025, SRC-032, SRC-033, SRC-034]
updated: 2026-12-21
---

# Independent Four-Pillar Code Review

> **Golden Rule**: Never approve code solely because automated tests pass. Tests may be incomplete, tightly coupled to mocks, missing edge/error states, or blind to architectural, security, and regression flaws.

## Trigger and Exclusions

- **Trigger**: Explicit `/review` or mandatory after any substantive implementation: new features/endpoints/components/services, structural refactorings, public API/contract changes, non-trivial bug fixes, concurrency/persistence edits, or any change touching external input validation, auth, secrets, cryptography, or database queries.
- **Exclusions**:
  - Exempt ONLY for strictly cosmetic text/comment typos or mechanical formatting with zero logic impact (note: visual/UI styling changes still require separate visual verification per [core/design-policy.md](../../core/design-policy.md)).
  - Do NOT create, review, or merge remote Pull Requests unless explicitly requested by the user per [core/git-policy.md](../../core/git-policy.md); default scope is the local Git diff.
  - The reviewer MUST be independent from the change author and operate strictly read-only. Never silently edit code during review.

## Read Only These Prerequisites

- [core/quality-policy.md](../../core/quality-policy.md)
- [core/approvals.md](../../core/approvals.md)
- [templates/FINDING.md](../../templates/FINDING.md)
- Exact local `git diff`, changed files (full context + key callers), approved acceptance criteria/plan, and literal test/lint/type-check/build output

## Inputs and Permissions

- **Required inputs**: Target local revision/diff, goal of change, approved scope/contracts/ADRs, and executed validation outputs from the author.
- **Host permissions needed**: Strictly `read-only` (file reading and read-only `git status` / `git diff`).

## Ordered Procedure and Decision Points

### Step 1 — Verify Preconditions and Independence
- Confirm reviewer is distinct from the author (or prepare explicit single-session self-review disclosure).
- Confirm the author actually ran relevant tests, linter, type-check, and build against the latest revision; missing test evidence is a blocking gap unless the environment genuinely prevents execution and that limit is documented.

### Step 2 — Inspect Full Context Across Four Mandatory Pillars

Evaluate the diff AND surrounding callers/contracts systematically across all four pillars (normalized from owned `SRC-033` + [core/quality-policy.md](../../core/quality-policy.md)):

1. **Architecture**:
   - Clear single responsibility and cohesion; no mixed domain/transport/persistence logic.
   - Healthy coupling and strictly acyclic module dependencies; new dependencies justified (native/existing alternatives checked, license and maintenance verified, supported LTS preferred).
   - Preserved layer boundaries, ADRs, and public contracts.
2. **Clean Code & Simplicity**:
   - Intent-revealing naming, clear control flow (guard clauses, low nesting, no magic numbers), and English explanations for public APIs and complex logic.
   - Pragmatic reuse verified via [skill.reuse-review](../reuse-review/SKILL.md) (shared business rules extracted; accidental similarity kept decoupled).
   - Speculative abstractions, pass-through wrappers, and unnecessary indirection flagged via [skill.unslop-code](../unslop-code/SKILL.md).
   - Check dead-code gate (`CNF-07`): verify zero pre-existing dead code, unused imports, or unused packages were deleted without explicit user approval. Log unrelated technical debt separately.
3. **Security Hygiene**:
   - External input validation (HTTP, CLI, files, env vars) for type, schema, and bounds.
   - Zero hardcoded secrets, tokens, private keys, or personal local filesystem paths; no sensitive data leaked in logs or user-facing error messages.
   - Explicit error handling without silent swallowing; parameterized database queries (zero SQL string interpolation); escaped/sanitized HTML/DOM output (XSS prevention); enforced authentication and authorization checks (IDOR/privilege escalation prevention).
4. **Quality & Regressions**:
   - Tests genuinely assert expected behavior and critical edge/error/empty/null/concurrent states (not hollow mock assertions, `.skip`, or weakened assertions).
   - Preserved backward compatibility, serialization contracts, and side-effect ordering across callers; zero simulated production features or abandoned placeholders.

### Step 3 — Classify Findings Rigorously (Real Defects vs. Personal Preferences)

- Every real finding MUST specify: **Stable ID**, **Severity**, **Pillar**, **Exact Location (`file:line` or symbol)**, **Why It Matters (concrete bug, risk, or violation)**, and **Concrete Remediation**.
- **Separate Real Defects from Personal Preferences**: Stylistic preferences or equivalent idioms belong strictly in a non-blocking `Informational / Suggestions` section—NEVER inflate personal taste into `Medium`, `High`, or `Critical`.

| Severity | Criteria | Default Gate (`CNF-06` harmonized) |
|---|---|---|
| `Critical` | Security vulnerability, data loss/corruption risk, or severe production failure | **Always blocks** until remediated and independently verified. |
| `High` | Material functional bug, broken contract/layer boundary, severe coupling, or unverified critical change | **Always blocks** until remediated and independently verified. |
| `Medium` | Maintainability, testability, edge-state, or significant duplication defect without immediate failure | **Blocks during first-publication / formal audits** unless explicitly risk-accepted; fix in scope or log explicitly in routine iteration. |
| `Low` | Bounded readability, naming, or objective minor quality defect | **Blocks during first-publication audits** unless explicitly excepted; recommended/non-blocking in routine iteration. |
| `Informational` | Non-blocking observation, unrelated debt log, or optional style suggestion | Never blocks. |

### Step 4 — Emit Structured Report and Enforce Remediation Triad
- Issue explicit verdict tied to exact revision: `approved`, `approved-with-notes` (routine iteration only with zero `Critical`/`High`), or `changes-requested` / `blocked`.
- Route blocking findings to the author or `role.remediation` ([skill.remediation](../remediation/SKILL.md)), then require re-verification by `role.verifier` ([skill.independent-recheck](../independent-recheck/SKILL.md)) or a clean re-review round rather than taking verbal assurances.
- Escalate after 3 stagnant fix-review cycles on the same root cause without lowering severity to force approval.

## Fallback When Tools Are Unavailable

- **Single-session host (same author)**: Execute the full 4-pillar checklist rigorously, explicitly tag the report `self-review (independent code review pending)`, and never claim independent sign-off.
- **No automated test runner**: Flag unexecuted runtime checks explicitly as `unverified` in the test assessment section.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Structured review report (following [templates/FINDING.md](../../templates/FINDING.md)) with exact revision hash, scope inspected, severity counts, real defects (with file/line, risk, concrete fix), separate non-blocking suggestions, critical test-sufficiency assessment, and explicit verdict.
- **Failure / stagnation behavior**: Never approve with open blocking findings or unverified claims of test execution. After 3 stagnant review cycles, preserve evidence and escalate to Tech Lead and user.

## Local State Updates

- Saves formal audit review reports under `.agents/audits/code/` when part of a release/audit cycle and updates `.agents/state.md`.

## Related Knowledge and Sources

- Policies & Templates: [core/quality-policy.md](../../core/quality-policy.md), [core/approvals.md](../../core/approvals.md), [templates/FINDING.md](../../templates/FINDING.md)
- Skills: [skill.reuse-review](../reuse-review/SKILL.md), [skill.unslop-code](../unslop-code/SKILL.md), [skill.finding-triage](../finding-triage/SKILL.md), [skill.independent-recheck](../independent-recheck/SKILL.md)
- Provenance: Consolidated and normalized in English from `phase-0-spec` (`QUALITY-POLICY.md`, `SKILLS-INVENTORY.md`) + owned sources `SRC-012`, `SRC-025`, `SRC-032`, `SRC-033`, `SRC-034` (harmonizing `CNF-06` and `CNF-07`).
