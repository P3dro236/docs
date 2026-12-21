---
id: knowledge.quality.code-review
title: Independent Four-Pillar Code Review
kind: knowledge
domain: quality
status: partial
version: 0.1.0
covers:
  - knowledge.quality.code-review
aliases:
  - code-review
  - four-pillar-review
  - independent-code-review
tags: [knowledge, quality, code-review, verification, architecture, security, clean-code]
depends_on: [core.constitution, core.quality-policy, core.approvals]
related:
  - area.knowledge
  - knowledge.engineering.kiss
  - knowledge.engineering.solid
  - knowledge.engineering.refactoring
  - knowledge.security.owasp-top-10
  - knowledge.quality.regression
  - template.finding
sources: [SRC-012, SRC-025, SRC-032, SRC-033, SRC-034, "https://google.github.io/eng-practices/review/", "https://dl.acm.org/doi/10.1145/2491411.2491444", "https://smartbear.com/learn/code-review/best-practices-for-peer-code-review/", "https://github.blog/changelog/2025-10-28-upcoming-deprecation-of-codeql-action-v3/", "https://github.com/Bachmann1234/diff_cover"]
provenance: "Normalized from user-owned local code-review standards SRC-012, SRC-025, SRC-032, SRC-033, and SRC-034; harmonized with core.quality-policy triad, first-publication severity gate, 3-attempt escalation, and separate visual verdicts."
updated: 2026-12-21
---

# Independent Four-Pillar Code Review

Independent code review verifies that non-trivial changes satisfy architectural boundaries, clean-code clarity, defensive security, and real test quality before integration. Its golden rule is: **never approve code merely because automated tests pass**—tests can be incomplete, circular, overly mocked, or blind to architectural and security defects.

## Problem, Applicability, and Counterexamples

- **Problem solved**: Catches logic bugs, layer violations, silent regressions, missing boundary validation, and weak test assertions that the original author overlooks due to confirmation bias.
- **When it applies (mandatory)**:
  - New features, endpoints, modules, services, or UI components.
  - Structural refactorings, architectural changes, or public contract/API modifications.
  - Non-trivial bug fixes, state management changes, concurrency logic, or persistence changes.
  - Any modification involving external input parsing, authentication, authorization, cryptography, secrets, or database queries.
- **Counterexamples (when full review ceremony is unnecessary)**:
  - Purely trivial typo fixes in comments/docs or whitespace-only formatting with zero logic or contract impact.
  - Note: User-visible UI layout, styling, or interaction changes still require an explicit **visual/UX verdict** separate from functional review ([core/quality-policy.md](../../core/quality-policy.md), [core/design-policy.md](../../core/design-policy.md)).

## Mechanism and Worked Example

### Independence Invariant and Review Triad

- The reviewer must be a **different agent or engineer** from the author and operate strictly **read-only** (never silently editing code under review).
- A single session must never claim independent sign-off; if only one worker is available, label the check honestly as **self-review** and queue independent verification separately ([core/orchestration-policy.md](../../core/orchestration-policy.md#single-worker-honest-fallback)).
- Follow the [core/quality-policy.md](../../core/quality-policy.md) triad: **reviewer** (identifies findings) -> **correction owner** (implements fixes and regression tests) -> **independent verifier** (revalidates fixes and checks adjacent regressions).

### Four-Pillar Evaluation Checklist

Inspect the full diff, complete modified files, and relevant callers/consumers across all four pillars:

1. **Architecture**:
   - Clear separation of responsibilities (SRP) per module, class, and function.
   - Controlled coupling without reaching into private internals of sibling modules.
   - High cohesion (elements grouped together belong to one domain concept).
   - Healthy dependency direction (zero circular dependencies; any new dependency justified).
   - Preserved application layers (presentation/routes do not query databases directly; domain rules remain isolated from I/O).
2. **Clean Code**:
   - Intent-revealing naming following repository conventions without opaque abbreviations.
   - Clear control flow using guard clauses, shallow nesting, and zero unexplained magic values.
   - Meaningful duplication extracted without premature or wrong abstractions.
   - Controlled cyclomatic/cognitive complexity; long repetitive conditionals simplified or made data-driven.
   - Appropriately sized functions/classes operating at one level of abstraction.
   - Zero speculative wrappers, factories, or layers violating KISS/YAGNI.
   - Any pre-existing dead code or unused imports flagged for explicit user approval rather than silently deleted ([core/approvals.md](../../core/approvals.md)).
3. **Security**:
   - All external inputs (HTTP, CLI, files, parameters, environment variables) validated for type, format, and bounds.
   - Zero hardcoded credentials, secrets, tokens, or leakage in logs, errors, or versioned files.
   - Explicit error handling without swallowed exceptions or exposed stack traces.
   - Parameterized SQL/database queries (zero string-concatenated SQL).
   - Escaped or sanitized HTML/DOM output (XSS prevention).
   - Explicit authentication and authorization checks on endpoints and resources (preventing IDOR and privilege escalation).
4. **Quality**:
   - Automated tests assert real observable behavior (not empty mocks or tautological assertions).
   - Error scenarios, boundary values, null/empty inputs, and critical paths are covered.
   - Public contracts, existing behaviors, and compatibility with the rest of the repository (typing, linting, formatting, conventions) are preserved without regressions.
   - During refactorings, verify item-by-item functional parity against the functional inventory and confirm no tests were skipped or weakened.

### Reviewer Conduct and Finding Format

Every real finding must specify:
- **Severity**: `Critical` | `High` | `Medium` | `Low`
- **Pillar**: `Architecture` | `Clean Code` | `Security` | `Quality`
- **Exact location**: `<file>:<line-or-symbol>`
- **Why it is a problem**: Concrete defect, risk, or architectural/security violation
- **Concrete remediation**: Specific, actionable fix

**Real Defect vs. Personal Preference**: Strictly separate real defects (bugs, security flaws, contract breaks, maintainability risks) from personal stylistic preferences. Place non-blocking stylistic suggestions in a dedicated section—never inflate severity over subjective taste.

### Verdict, Blocking Rules, and Escalation

| Context | Blocking Threshold | Escalation Rule |
|---|---|---|
| **Routine implementation / refactoring review** | Any `Critical` or `High` finding produces `REJECTED` and blocks completion until fixed and independently re-verified. `Medium` and `Low` findings are fixed in scope when safe or explicitly reported. | After **3 consecutive stagnant attempts** on one root cause, stop looping, preserve evidence, and escalate ([core/orchestration-policy.md](../../core/orchestration-policy.md#stagnation-and-escalation)). |
| **First-publication / release readiness audit** | Per [core/security-policy.md](../../core/security-policy.md), **all confirmed findings (`Critical` through `Low`) block release by default** unless explicitly excepted by the user. | Never downgrade severity to bypass a gate; record formal risk exceptions in [templates/FINDING.md](../../templates/FINDING.md). |

**Worked Example (Structured Code Review Report Excerpt):**

```markdown
**Verdict**: REJECTED (1 High finding, 1 Medium finding)
**Visual Verdict**: Inapplicable (backend-only diff)

## Scope Reviewed
- **Goal**: Add invoice cancellation endpoint
- **Files**: `src/invoices/routes.ts`, `src/invoices/service.ts`, `tests/invoices.test.ts`
- **Observed Checks**: `npm test` (14 passed), `npm run typecheck` (0 errors) — note: tests mock the repository and omit cross-tenant authorization coverage.

## Findings (Real Defects)
### [HIGH] — [Security] — Missing tenant ownership check on cancellation
- **Location**: `src/invoices/routes.ts:68` (`POST /invoices/:id/cancel`)
- **Why**: Endpoint checks authentication (`requireAuth`) but passes `req.params.id` directly to `cancelInvoice`, allowing any authenticated user to cancel another tenant's invoice (IDOR).
- **Fix**: Pass `req.user.tenantId` into `cancelInvoice(id, tenantId)` and enforce tenant ownership in the SQL `WHERE` clause; add an integration test asserting `403`/`404` on cross-tenant cancellation.

## Non-Blocking Personal Preferences
- Consider renaming `resData` to `cancellationSummary` in `src/invoices/service.ts:24` for readability (non-blocking).
```

## Implementation Cost and Maintenance

- **Initial setup cost**: Low—requires a prepared diff summary, observed test/lint output, and an independent read-only review pass.
- **Ongoing maintenance**: Scales proportionally with change risk; keeping diffs atomic and scoped to a single purpose minimizes review turnaround time and reviewer fatigue.

## Risks, Anti-Patterns, and Compatible Approaches

- **Common failure modes**:
  - Rubber-stamping diffs solely because CI tests are green.
  - Reviewing huge, mixed-purpose diffs that blend refactoring, formatting churn, and new behavior.
  - Conflating subjective style preferences with blocking `High` findings, causing friction and review fatigue.
  - Allowing the author to self-certify independent review.
- **Compatible complementary approaches**:
  - Clean code and SOLID baselines ([../engineering/clean-code-principles.md](../engineering/clean-code-principles.md), [../engineering/solid-and-modular-design.md](../engineering/solid-and-modular-design.md)).
  - Regression and characterization testing ([regression-and-characterization-testing.md](regression-and-characterization-testing.md)).
  - AppSec inspection vectors ([../security/appsec-audit-vectors.md](../security/appsec-audit-vectors.md)).

## Simpler Alternatives and Migration Path

- **Simpler default**: For single-worker sessions on low-risk local tasks, run the 4-pillar checklist as an explicit **self-review** and disclose that independent review has not yet occurred.
- **Migration path**: Introduce cross-agent or cross-tool read-only code review for every non-trivial change, and enforce the full reviewer -> remediation -> independent verifier triad before external releases or major refactorings.

## Versioned Primary References

| Reference | Version / Edition | Date Checked | Notes |
|---|---|---|---|
| Owned local standards `SRC-012`, `SRC-025`, `SRC-032`, `SRC-033`, `SRC-034` (normalized) | Phase 1 curation (`0.1.0`) | 2026-12-21 | Independent read-only workflow, 4-pillar checklist, reviewer conduct rules, and report structure |
| [core/quality-policy.md](../../core/quality-policy.md) | `0.1.0` | 2026-12-21 | Reviewer/remediation/verifier triad, 3-attempt escalation, separate functional vs. visual verdicts |
| [templates/FINDING.md](../../templates/FINDING.md) | `0.1.0` | 2026-12-21 | Canonical audit finding and risk-exception record format |

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://google.github.io/eng-practices/review/ | Google | Engineering Practices: Code Review Developer Guide (current) | 2026-12-21 | Codebase health improvement criterion, Nit labeling, and turnaround norms |
| https://dl.acm.org/doi/10.1145/2491411.2491444 | Peter C. Rigby & Christian Bird | Convergent Contemporary Software Peer Review Practices, ESEC/FSE (2013) | 2026-12-21 | Review practices converge across OSS, Google, Microsoft and AMD; review widens the set of files a developer knows (abstract read; it does not state a preferred review size) |
| https://smartbear.com/learn/code-review/best-practices-for-peer-code-review/ | Jason Cohen / SmartBear (Cisco Study) | Best Kept Secrets of Peer Code Review (2006 / updated) | 2026-12-21 | Empirical 200-400 LOC and 60-minute inspection ceilings for defect density |
| https://github.blog/changelog/2025-10-28-upcoming-deprecation-of-codeql-action-v3/ | GitHub | Upcoming deprecation of CodeQL Action v3 (Oct 28, 2025) | 2026-12-21 | v3 deprecation in December 2026 and move to v4 |
| https://github.com/Bachmann1234/diff_cover | diff-cover Maintainers | diff-cover 12.0.0 | 2026-12-21 | Coverage gate on changed lines |

## Extended Guidance

### Primary Industry Guides and Empirical Diff-Size Evidence

- **Google Engineering Practices**: Approve changes that demonstrably improve overall codebase health even if imperfect; prefix optional suggestions with `Nit:`; target <= 1 business day review turnaround to prevent rebase drift and context-switching drag.
- **Empirical defect-detection limits (SmartBear/Cisco study; Rigby & Bird, ESEC/FSE 2013)**:
  - Defect-detection density drops steeply beyond **200–400 LOC** per review or **60 minutes** of continuous inspection.
  - Reviewing faster than ~300–500 LOC/hour correlates with superficial rubber-stamping rather than bug discovery.
  - Decompose large deliverables into stacked single-concern commits/PRs (contract/migration -> domain logic -> API wiring -> UI).

### Practical Implementation (Unexecuted Severity-Tagged Review Protocol)

```markdown
<!-- Unexecuted review finding format -->
- **[BLOCKING][Security]** `src/api/export.ts:48` — `tenantId` read from query parameter instead of verified session token (BOLA/IDOR; OWASP A01:2025 / API1:2023).
- **[MAJOR][Reliability]** `src/api/export.ts:72` — Missing abort listener on client disconnect leaves DB cursor open until timeout.
- **[NIT][Maintainability]** `src/api/export.ts:19` — Extract magic literal `5000` into `MAX_EXPORT_ROWS`.
```

### Automated Checks Before Review

Block a merge only on checks that are almost always right. Show the rest as comments. If noisy rules block, people learn to suppress them without reading.

| Check | Blocks | Why |
|---|---|---|
| Format, types, tests | Yes | Deterministic |
| New dependencies with high or critical advisories | Yes | Few false positives, and cheap to fix before merging |
| Coverage of changed lines | Yes, at an agreed threshold | A repository at 88% can merge 200 untested lines and still pass an 85% global gate |
| High-confidence static security rules | Yes | Known injection patterns |
| Broad or experimental security rules | No, comment only | Need judgment |

```yaml
name: pre-review
on:
  pull_request:
permissions:
  contents: read
jobs:
  dependencies:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/dependency-review-action@v5
        with:
          fail-on-severity: high
  codeql:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      security-events: write
    steps:
      - uses: actions/checkout@v7
      - uses: github/codeql-action/init@v4
        with:
          languages: javascript-typescript
      - uses: github/codeql-action/analyze@v4
  changed-line-coverage:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0
      - uses: actions/setup-node@v7
        with:
          node-version: 26
      - uses: actions/setup-python@v7
        with:
          python-version: "3.13"
      - run: npm ci && npm run test:coverage # must write coverage/cobertura-coverage.xml
      - run: pip install diff-cover==12.0.0
      - run: diff-cover coverage/cobertura-coverage.xml --compare-branch="origin/$GITHUB_BASE_REF" --fail-under=80
```

This workflow passes actionlint. It has not run on GitHub. Replace each version tag with the full commit SHA of that release before you use it ([Supply Chain and SBOM](../security/supply-chain-sbom-and-ssdf.md)). Dependency review and CodeQL need GitHub Advanced Security on private repositories. CodeQL Action v3 reaches end of support in December 2026, so use v4. GitHub Enterprise Server may need an older major version; check its release notes.

**When a security rule is wrong**, keep the rule on. Add a test that proves the unsafe input is rejected, suppress that single line with the rule ID and the reason, and have someone other than the author approve the suppression.

### Automation Boundary, Multi-Agent Guidance, and Validation Checklist

- **Automation boundary**: CI must enforce formatting, linting, static types, complexity gates, secret scanning, and automated tests *before* human or reviewer-agent inspection begins.
- **Multi-agent guidance**: Enforce the **independence invariant**—run `role.code-reviewer` and `role.security-auditor` in a fresh context inspecting actual `git diff` and verification outputs rather than trusting an implementing agent's prose summary.
- **Validation checklist**:
  - [ ] Hand-written diff stays bounded (ideally <= 400 LOC excluding lockfiles/generated fixtures).
  - [ ] Every blocking comment cites exact `file:line`, violated invariant/standard, and concrete fix.
  - [ ] Automated CI gates passed prior to approval.

