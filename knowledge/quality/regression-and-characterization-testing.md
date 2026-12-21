---
id: knowledge.quality.regression
title: "Regression Prevention, Characterization Testing, Unit, and Integration Boundaries"
kind: knowledge
domain: quality
status: partial
version: 0.1.0
covers:
  - knowledge.quality.regression
  - knowledge.quality.unit
  - knowledge.quality.integration
aliases:
  - regression-testing
  - characterization-tests
  - unit-testing
  - integration-testing
  - knowledge.quality.unit
  - knowledge.quality.integration
tags: [knowledge, quality, testing, regression, characterization, unit, integration, contracts]
depends_on: [core.constitution, core.quality-policy]
related:
  - area.knowledge
  - knowledge.engineering.refactoring
  - knowledge.quality.code-review
  - knowledge.quality.debt
sources: [SRC-016, SRC-022, SRC-024, SRC-038]
provenance: "Normalized from user-owned local testing and regression prevention standards SRC-016, SRC-022, SRC-024, and SRC-038."
updated: 2026-12-21
---

# Regression Prevention, Characterization Testing, Unit, and Integration Boundaries

Testing provides the objective safety net that proves behavioral equivalence before, during, and after structural changes or feature delivery. When modifying existing or under-tested systems, every engineering decision must be evaluated against the risk of silent regression.

## Problem, Applicability, and Counterexamples

- **Problem solved**: Prevents unintended behavioral drift—broken JSON contracts, missing UI validations, rounding/timezone edge-case errors, and legacy data incompatibilities—especially when refactoring code with low existing test coverage.
- **When it applies**:
  - Any refactoring or modernization of existing modules ([../engineering/refactoring.md](../engineering/refactoring.md)).
  - Bug fixes (reproducing the failing case before patching) and critical business-rule development ([core/quality-policy.md](../../core/quality-policy.md)).
- **Counterexamples (when NOT to write brittle tests)**:
  - Do not write mock-heavy unit tests that assert internal private method call order instead of observable inputs and outputs; such tests fail on legitimate refactors while missing real regressions.
  - Do not introduce a new test runner framework into a repository without checking existing tooling and obtaining explicit user confirmation when none exists.

## Mechanism and Worked Example

### Regression Prevention and Characterization Testing

When a target module has weak or missing automated coverage, create **characterization tests** *before* modifying production structure:

1. Cross-reference the functional inventory against existing tests and classify each critical flow as `Covered`, `Partial`, or `Uncovered`.
2. For every `Partial` or `Uncovered` flow in scope, write automated tests exercising the code **as it behaves today**—valid inputs, invalid inputs, boundary conditions, and expected error responses—using the repository's existing test framework (for example, Vitest, Jest, Node's built-in test runner, JUnit, xUnit, NUnit, MSTest, or pytest).
3. Run the characterization suite against the **unmodified baseline** and confirm 100% pass before starting structural edits.

#### Five Critical Regression Surfaces

Check every structural or behavioral change against these five high-risk surfaces:

1. **HTTP and Serialization Contracts**: Exact JSON property names (`camelCase` vs. `snake_case`), nullable/empty types (`null` vs. `undefined` vs. `[]`), HTTP status codes (`200`, `201`, `204`, `400`, `422`), and response headers.
2. **UI Behavior and Copy**: User-visible text, labels, placeholders, form validations, error/success messages, display ordering, redirects, accessibility semantics, and `loading` / `empty` / `error` visual states.
3. **Boundary Rules and Edge Cases**: Financial rounding, timezones, empty strings/arrays, secondary user-role permissions, and idempotency semantics.
4. **Legacy Data Compatibility**: Historical database or storage records may contain null fields or older payload shapes; never introduce new strict invariants that break reads of existing persisted data.
5. **Side Effects and Execution Order**: Audit logs, event/email triggers, database transaction `commit`/`rollback` boundaries, and resource cleanup.

#### Divergence Protocol

If an unexpected behavioral difference surfaces during verification:
1. Stop the current batch immediately.
2. Compare observed behavior against the baseline functional inventory.
3. If the divergence is an accidental regression, **fix it before advancing**.
4. If the original baseline behavior appears to be a genuine legacy business bug, **record it and obtain explicit user confirmation** before changing expected behavior.

### Unit Testing Boundaries

- Focus unit tests on **deterministic pure functions and extracted domain rules**.
- Validate observable outputs and state transitions across normal, boundary, and error inputs.
- Avoid excessive mocking that mirrors internal implementation details rather than domain contracts.

### Integration and Contract Testing

- Exercise real entry boundaries: HTTP routes, input schema validation, error payload formatting, authentication/authorization middleware, and persistence queries.
- Use isolated test databases or in-memory/containerized fixtures consistent with the project's existing test conventions rather than mocking away the persistence boundary entirely when query correctness or constraints matter.

**Worked Example (Characterization Test Locking Baseline Serialization and Error Contract):**

```typescript
import { describe, expect, it } from "vitest";
import { parseDiscountRequest } from "../src/billing/parseDiscount";

describe("parseDiscountRequest characterization baseline", () => {
  it("preserves exact snake_case fields and rounding for valid input", () => {
    const result = parseDiscountRequest({ subtotal_cents: 1999, promo_code: "SAVE10" });
    expect(result).toEqual({
      ok: true,
      discount_cents: 200,
      final_cents: 1799,
    });
  });

  it("preserves 422 validation error payload for negative subtotal", () => {
    const result = parseDiscountRequest({ subtotal_cents: -1, promo_code: "" });
    expect(result).toEqual({
      ok: false,
      status: 422,
      error_code: "INVALID_SUBTOTAL",
    });
  });
});
```

### Regression Verification Checklist

Before declaring a change validated:
- [ ] All mapped flows continue producing identical outputs for identical inputs (or deviations are explicitly user-approved).
- [ ] UI screens, routes, form fields, labels, validations, error/success messages, and resilience states remain intact (when applicable).
- [ ] Public APIs, exported signatures, CLI commands, and event/queue contracts remain backward-compatible.
- [ ] Persisted data compatibility, parameterized queries, and transactions remain intact without unapproved schema changes.
- [ ] External integrations preserve expected contracts, environment variables, timeouts, and error handling.
- [ ] Characterization tests, unit/integration tests, linter, formatter, type-check, and build all executed **after the last edit** with observed green output.

### Prohibited Testing Anti-Patterns

- Weakening or altering legitimate assertions merely to force a suite to pass after an unapproved behavior change.
- Disabling or skipping failing tests (`.skip`, `@Disabled`, `[Fact(Skip=...)]`) to fabricate a green run.
- Claiming tests passed without re-running them after the final file modification.

## Implementation Cost and Maintenance

- **Initial setup cost**: Low for unit tests on pure functions; moderate for characterization tests on tightly coupled legacy modules that require boundary fixtures or test databases.
- **Ongoing maintenance**: Behavior-focused characterization and contract tests survive internal refactoring with minimal churn, whereas mock-coupled tests create ongoing maintenance drag. *(Formal test-pyramid ratios and CI runtime cost analysis are deferred to Phase 2.)*

## Risks, Anti-Patterns, and Compatible Approaches

- **Common failure modes**:
  - Treating raw line-coverage percentages as proof of correctness ([core/quality-policy.md](../../core/quality-policy.md)).
  - Testing mocks instead of real serialization, SQL constraints, or authorization behavior.
  - Skipping edge-case coverage (nulls, empty arrays, timezone boundaries, concurrent writes).
- **Compatible complementary approaches**:
  - Critical TDD for new core business rules ([core/quality-policy.md](../../core/quality-policy.md#testing-policy)).
  - Safe 8-phase incremental refactoring ([../engineering/refactoring.md](../engineering/refactoring.md)).
  - Independent code review that audits test quality ([code-review.md](code-review.md)).

## Simpler Alternatives and Migration Path

- **Simpler default**: Start with fast unit tests on pure business calculations and targeted integration tests on critical API/persistence endpoints.
- **Migration path**: Before refactoring legacy or low-coverage modules, wrap their external boundaries in characterization tests first; once extracted into cohesive pure modules, add granular unit tests alongside the retained boundary regression suite.

## Versioned Primary References

| Reference | Version / Edition | Date Checked | Notes |
|---|---|---|---|
| Owned local standards `SRC-016`, `SRC-022`, `SRC-024`, `SRC-038` (normalized) | Phase 1 curation (`0.1.0`) | 2026-12-21 | Characterization testing, 5 regression surfaces, regression checklist, and prohibited test anti-patterns |
| [core/quality-policy.md](../../core/quality-policy.md) | `0.1.0` | 2026-12-21 | Critical TDD, risk-based testing layers, coverage rationale, and evidence honesty |

## Phase 2 Research Gaps

- Primary testing references (Michael Feathers on characterization testing, Meszaros's *xUnit Test Patterns* test double taxonomy, contract testing tools like Pact, and flaky-test isolation strategies) require primary-source verification in Phase 2.
- Dedicated standalone articles for `tdd`, `bdd`, `contracts`, `end-to-end`, `coverage`, and `performance` testing remain queued for Phase 2 research.
