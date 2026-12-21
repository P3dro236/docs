---
id: knowledge.quality.coverage
title: "Test Coverage Engineering: Line vs. Branch Coverage, Diff Gates, and Mutation Testing"
kind: knowledge
domain: quality
status: active
version: 0.1.0
aliases: [coverage, code-coverage, branch-coverage, diff-coverage, mutation-testing, stryker]
covers: [knowledge.quality.coverage]
tags: [quality, coverage, mutation-testing, testing, ci-cd]
depends_on: [core.quality-policy, knowledge.quality.regression]
related: [knowledge.quality.tdd, knowledge.quality.code-review]
sources: ["https://martinfowler.com/bliki/TestCoverage.html", "https://stryker-mutator.io/docs/", "https://testing.googleblog.com/2020/08/code-coverage-best-practices.html"]
updated: 2026-12-21
---

# Test Coverage Engineering: Line vs. Branch Coverage, Diff Gates, and Mutation Testing

## Problem, Applicability, and Counterexamples

Uses coverage metrics honestly to expose untested branches and blind spots in high-risk code—without falling into the classic "100% coverage vanity theater" trap where suites execute every line with zero meaningful assertions.

**When to use**: Every automated CI pipeline, pull-request quality gate, and risk-weighted audit of security, billing, parser, or state-machine modules.

**When to avoid / Counterexamples**:
- **Never enforce a blind global `100%` line-coverage gate across an entire repository** (Goodhart's Law: *"When a measure becomes a target, it ceases to be a good measure"*—teams game 100% gates by writing assertion-free smoke calls, mocking everything, and testing trivial getters/generated files!).
- Never equate `90%` line coverage with "bug-free"—line coverage proves only that code *ran*, NOT that outputs or edge cases were verified!

## Mechanism and Worked Example

### Coverage Metrics, Goodhart's Law Traps, Diff Coverage, and Mutation Testing

#### 1. Understanding Coverage Granularity
| Metric | What It Measures | Blind Spot | Practical Use |
|---|---|---|---|
| **Line / Statement** | Percentage of executable lines visited | Completely misses unchecked `if/else` short-circuit paths and missing assertions | Coarse baseline visibility only |
| **Branch / Decision** *(Preferred baseline)* | Both `true` and `false` outcomes of every conditional, `switch`, ternary, and `&&`/`\|\|` | Still passes with zero assertions! | **Primary CI metric** for domain/auth/billing modules |
| **Condition / MC/DC** | Every atomic boolean sub-condition independently affects the decision | High effort | Safety-critical avionics/medical/embedded (DO-178C, ISO 26262) |
| **Mutation Score** | Percentage of injected synthetic code faults (`>` -> `>=`, `&&` -> `\|\|`, deleted return) **killed** by failing tests! | Slow if run globally across a huge repo | **Gold standard for assertion strength** on critical domain/security modules! |

#### 2. Risk-Tiered Coverage & Differential PR Gates (Pragmatic Standard)
Replace flat repo-wide vanity percentages with **two objective engineering practices**:
1. **Risk-Tiered Module Targets**:
   - *High-risk core* (authz policies, crypto/HMAC wrappers, money/ledger math, state machines, parsers): Target **>= 85–95% branch coverage** PLUS **periodic/PR mutation testing (`>= 80%` mutation score)** via **Stryker** (JS/TS/.NET/Scala), **`mutmut` / `cosmic-ray`** (Python), **`PIT`** (Java), or **`cargo-mutants`** (Rust).
   - *Standard business modules*: Target **>= 70–80% branch coverage** via behavioral unit + integration tests.
   - *Thin glue / generated code / DTOs / migrations*: Exclude generated files from vanity denominator; cover wiring via integration/contract/E2E smoke tests rather than pointless getter unit tests!
2. **Differential PR Coverage (Patch Coverage)**: Measure branch coverage specifically on **newly added or modified lines in the PR** (e.g., `>= 80%` diff coverage via `diff-cover` / Codecov / Coveralls)—allows legacy codebases with 35% baseline coverage to ratchet upward steadily without blocking urgent fixes!

#### 3. Mutation Testing Mechanics (Catching Assertion-Free Tests)
A test calling `calculateDiscount(100, "VIP")` with `expect(res).toBeDefined()` yields **100% line and branch coverage**—yet catches **0% of real bugs**! Mutation testing mutates `price * 0.8` -> `price * 1.2` or `>=` -> `>` and re-runs tests; if tests still pass, a **surviving mutant** exposes a missing or weak assertion immediately. Run mutation testing **incrementally on changed files (`--incremental` / git diff)** in CI or nightly on core modules to keep compute cost tiny.

**Worked Example (unexecuted Vitest branch-threshold + Stryker incremental mutation config):**

```json
{
  "_unexecuted_example": "stryker.config.json — Targeted incremental mutation testing on critical domain/security core",
  "testRunner": "vitest",
  "mutate": [
    "src/modules/billing/domain/**/*.ts",
    "src/policies/**/*.ts",
    "!**/*.test.ts"
  ],
  "incremental": true,
  "thresholds": { "high": 85, "low": 75, "break": 70 }
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Very low for branch coverage (native V8 coverage in Vitest/Node 26, `coverage.py` `--branch`, `go test -coverprofile`, `cargo-llvm-cov`); Low–Medium for incremental mutation testing scoped strictly to core domain/security folders.
- **Performance & scalability**: Full-repo mutation testing on 100k LOC takes hours—always scope mutation testing to critical pure domain/policy modules and enable `--incremental` caching!
- **Testing strategy**: Enforce branch diff-coverage on PRs, inspect uncovered branch HTML/LCOV lines during code review (especially `catch` blocks, authz deny branches, and boundary `<`/`<=` checks), and run mutation testing on security/financial cores.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Enforcing a blind `100%` global threshold (incentivizes assertion-free "coverage padding" tests and fragile mocks!); reporting only Line coverage while `else` / error-handling / authorization-deny branches remain 0% tested; adding `/* istanbul ignore next */` comments liberally to hide real untested error branches; counting integration-mocked code as "verified" when real SQL/serialization was never hit.
- **Multi-agent guidance**: Per `core/quality-policy.md`, coding agents MUST NOT game coverage by writing assertion-less smoke tests or adding coverage-ignore pragmas without explicit justification; require every branch in authorization/state-machine diffs to have explicit behavioral assertions (positive AND negative cases!).
- **Compatible approaches**: Pair with [TDD, ATDD, BDD, and SDD](./tdd-bdd-atdd-and-spec-driven.md), [Code Review](./code-review.md), and [Regression and Characterization Testing](./regression-and-characterization-testing.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Enable **branch coverage** reports in CI + **diff coverage gate (`>= 80%`)** on new/changed non-generated code + targeted **incremental mutation testing** (`Stryker` / `PIT` / `cargo-mutants`) strictly on core billing/authz/parser modules.
- **Migration path**: Basic coverage report -> switch to branch + PR diff coverage -> exclude generated/boilerplate noise -> add incremental mutation testing on the top 10% highest-risk domain modules.
- **Validation checklist**:
  - [ ] CI tracks **branch coverage** (not line coverage alone) with PR differential coverage visibility.
  - [ ] Generated code and trivial boilerplate are excluded transparently rather than padded with useless tests.
  - [ ] High-risk security, billing, and state-machine modules undergo incremental mutation testing (`>= 75–80%` score).
  - [ ] Zero unjustified coverage-ignore pragmas or assertion-free tests exist in PR diffs.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://martinfowler.com/bliki/TestCoverage.html | Martin Fowler | Test Coverage (2012, enduring reference) | 2026-12-21 | Using coverage to discover untested code rather than chasing vanity numerical targets |
| https://stryker-mutator.io/docs/ | Stryker Mutator Project | Stryker Mutation Testing Documentation (JS/TS, .NET, Scala — current) | 2026-12-21 | Incremental mutation testing mechanics and measuring true test assertion strength |
| https://testing.googleblog.com/2020/08/code-coverage-best-practices.html | Marko Ivanković et al. / Google Testing Blog | Code Coverage Best Practices (2020) | 2026-12-21 | Empirical case for per-change (diff) coverage over static global repo thresholds |
