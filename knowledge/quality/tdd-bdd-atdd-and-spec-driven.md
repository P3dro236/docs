---
id: knowledge.quality.tdd
title: "Test-First and Specification-Driven Development: TDD, ATDD, BDD, and SDD"
kind: knowledge
domain: quality
status: active
version: 0.1.0
aliases: [tdd, test-driven-development, atdd, bdd, gherkin, specification-driven, sdd, executable-specs, knowledge.quality.atdd, knowledge.quality.bdd, knowledge.quality.specification-driven]
covers: [knowledge.quality.tdd, knowledge.quality.atdd, knowledge.quality.bdd, knowledge.quality.specification-driven]
tags: [quality, tdd, atdd, bdd, specification-driven, testing]
depends_on: [core.quality-policy, knowledge.quality.regression]
related: [knowledge.quality.contracts, knowledge.quality.coverage, knowledge.collaboration.task-graph]
sources: ["https://www.informit.com/store/test-driven-development-by-example-9780321146533", "https://dannorth.net/introducing-bdd/", "https://martinfowler.com/bliki/GivenWhenThen.html", "https://cucumber.io/docs/bdd/better-gherkin/"]
updated: 2026-12-21
---

# Test-First and Specification-Driven Development: TDD, ATDD, BDD, and SDD

## Problem, Applicability, and Counterexamples

Replaces ambiguous prose requirements and post-hoc "test-after" regressions with executable behavioral specifications written *before* implementation—giving both human engineers and coding agents unambiguous completion criteria and immediate design feedback.

**When to use**:
- **TDD**: Core domain algorithms, state machines, parsers, billing/tax rules, security policy predicates, and **every single bug fix** (prove the bug fails red before fixing it!).
- **ATDD / BDD**: Multi-stakeholder business workflows where product, QA, and engineering must agree on edge-case acceptance rules *before* writing code.
- **Specification-Driven Development (SDD)**: API/schema-first systems (OpenAPI 3.2, Protobuf, JSON Schema, state-transition tables) and **multi-agent parallel delivery** where frozen upfront specs prevent worker drift.

**When to avoid / Counterexamples**:
- **Do NOT force strict unit-level TDD during throwaway exploratory UI/architecture spikes** where you don't yet know the shape of the API—explore in a time-boxed spike, discard or freeze the contract, *then* write tests and production code!
- **Do NOT introduce Cucumber / Gherkin `.feature` step-definition layers** when non-technical stakeholders never read or co-author `.feature` files—Cucumber regex glue becomes pure maintenance drag compared to readable native `describe/it` Given-When-Then tests in TypeScript, Python, or Go!

## Mechanism and Worked Example

### Test-Driven Development (TDD): Red-Green-Refactor and Design Feedback
Formalized by Kent Beck (2002):
1. **Red**: Write one tiny failing test asserting a single observable behavior (verify it fails for the *expected* reason—guards against tautological tests that never actually execute!).
2. **Green**: Write the minimal straightforward production code to pass the test.
3. **Refactor**: Clean up duplication, naming, and cohesion while keeping tests 100% green (separate behavior commits from pure refactoring commits).
- **Classicist (Detroit) vs. Mockist (London) TDD**: Prefer **Classicist TDD** (test observable behavior through public module boundaries using real collaborators or fast in-memory Fakes) over Mockist interaction-verifying mocks—Classicist tests survive internal refactoring cleanly without false failures ([Regression and Characterization Testing](./regression-and-characterization-testing.md)).

### Acceptance Test-Driven Development (ATDD): Executable Business Criteria
Operates one level above unit TDD, at the **feature/story boundary**: Product, Engineering, and QA distill concrete examples and edge cases into executable acceptance tests (`knowledge.product.acceptance`) *before* implementation starts, running through the real application boundary (API handler / service facade + real test DB) rather than mocking internals. Works as an outer loop ("Double-Loop TDD"): `Write failing Acceptance Test -> inner Red-Green-Refactor TDD cycles -> Acceptance Test turns green -> Ship`.

### Behavior-Driven Development (BDD): Ubiquitous Language Without Gherkin Bloat
Introduced by Dan North (2006) to reframe testing around **observable business behavior** using **Given** (initial context) / **When** (domain event/action) / **Then** (verifiable outcome) in the domain's Ubiquitous Language (`knowledge.architecture.ddd`).
- **Pragmatic rule**: **Adopt the BDD conversation & Given-When-Then structure universally; adopt Gherkin/Cucumber tooling ONLY if business analysts or compliance auditors actively review `.feature` files.** Otherwise write crisp Given-When-Then tests directly in Vitest, pytest, JUnit 5, or Go `testing` with zero extra parser layer!

### Specification-Driven Development (SDD) for Human and Multi-Agent Delivery
Treats formal, machine-verifiable **Specifications**—OpenAPI 3.2 contracts, Protobuf/AsyncAPI schemas, DBML/SQL constraints, FSM transition tables, and executable acceptance suites—as the **single source of truth** authored and frozen *before* implementation begins:
- **Why SDD is transformative for AI coding agents**: Unspecified prompts invite hallucinated edge cases and incompatible parallel branches. Freezing machine-checkable specs in Wave 0 (`openapi/v1.yaml` + failing acceptance tests + invariant matrix) lets coding agents iterate autonomously against deterministic verification oracles until 100% of spec checks pass!
- **Invariant**: Agents are **strictly forbidden** from altering frozen specification tests to make broken implementation code pass (`core/quality-policy.md`)—any genuine spec discrepancy escalates cleanly to the human owner or `role.architect`!

### Objective Method Selection Matrix
| Need | Best Practice | Avoid |
|---|---|---|
| Bug fix or complex pure logic/parser/policy | **TDD (Classicist Red-Green-Refactor)** | Testing private methods via mocks |
| Cross-team feature with nuanced business rules | **ATDD (Double-Loop)** + plain-code Given-When-Then | Writing acceptance tests 2 weeks after code merges |
| Regulated/non-technical stakeholder sign-off on rules | **BDD with Gherkin `.feature`** (business-level only, never UI clicks!) | Encoding CSS selectors (`"When I click #btn-submit"`) in Gherkin |
| Parallel multi-agent / multi-service delivery | **Specification-Driven Development (SDD)** (Wave 0 frozen schemas + tests) | Letting agents invent ad-hoc JSON shapes concurrently |

**Worked Example (unexecuted Given-When-Then ATDD/BDD spec in plain TypeScript without Gherkin glue):**

```typescript
// Unexecuted example — Business-readable Given-When-Then acceptance test (no Cucumber overhead)
describe("Invoice voiding policy", () => {
  it("prevents voiding an already-paid invoice and requires a credit note", async () => {
    // Given an open invoice that has already been paid
    const invoice = await fixtures.createInvoice({ tenantId: TENANT_A, status: "paid", totalCents: 4900 });

    // When a billing admin attempts to void the invoice
    const res = await api.post(`/v1/invoices/${invoice.id}:void`, {
      as: BILLING_ADMIN_A,
      body: { reason: "Duplicate entry" },
    });

    // Then the system rejects the transition with RFC 9457 conflict and preserves paid status
    expect(res.status).toBe(409);
    expect(res.body.type).toContain("invoice-already-paid");
    expect((await db.findInvoice(invoice.id))?.status).toBe("paid");
  });
});
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for Classicist TDD and native-code ATDD/BDD; High if maintaining fragile UI-coupled Cucumber/Gherkin step regexes across 200 `.feature` files.
- **Maintenance impact**: Behavior-focused tests survive internal refactors intact; specification-first contracts cut rework and review back-and-forth by 30%–50% on complex features.
- **Testing strategy**: Keep acceptance tests fast and deterministic (real in-process HTTP + ephemeral DB container, zero brittle browser UI clicks for business-rule permutations—save browser E2E for the thin top of the pyramid!).

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Writing brittle Mockist unit tests that assert exact private method call counts (breaks on every clean refactor!); writing imperative UI-click Gherkin (`Given I open Chrome, When I type 'foo' into #x...`) instead of declarative business intent; skipping the **Red** verification step (accidentally shipping a test that always passes even when broken!); letting coding agents weaken or skip failing spec assertions to turn CI green; forcing rigid TDD during early throwaway exploration.
- **Multi-agent guidance**: Use **SDD + Double-Loop ATDD**: freeze Wave 0 schemas and failing acceptance/contract tests first, isolate test ownership from implementation when auditing (`role.qa` / `role.verifier`), and forbid implementation agents from editing frozen acceptance specs without explicit approval.
- **Compatible approaches**: Pair with [Contract and End-to-End Testing](./contracts-and-end-to-end.md), [Coverage and Mutation Testing](./coverage-and-mutation.md), and [Task Graphs and Parallelism](../collaboration/task-graph-and-parallelism.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Classicist TDD on core domain logic & every bug fix + plain-code Given-When-Then acceptance tests at the API/service boundary + frozen OpenAPI/schema contracts before parallel work.
- **Migration path**: Regression test per bug -> Classicist TDD on new core modules -> Double-Loop ATDD/SDD with Wave 0 frozen specs for multi-module or multi-agent features.
- **Validation checklist**:
  - [ ] Every bug fix includes a minimal regression test verified Red before the fix and Green after.
  - [ ] Tests assert observable business behavior through public boundaries (not private call sequences).
  - [ ] BDD/ATDD scenarios describe declarative domain intent (zero fragile UI-click Gherkin glue).
  - [ ] Under SDD, frozen Wave 0 specs/schemas are verified unchanged by implementing agents.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.informit.com/store/test-driven-development-by-example-9780321146533 | Kent Beck | Test-Driven Development: By Example (Addison-Wesley, 2002) | 2026-12-21 | Red-Green-Refactor cycle and TDD as an incremental design feedback mechanism |
| https://dannorth.net/introducing-bdd/ | Dan North | Introducing BDD (2006, enduring reference) | 2026-12-21 | Framing tests as executable behavioral specifications in Ubiquitous Language |
| https://martinfowler.com/bliki/GivenWhenThen.html | Martin Fowler | Given-When-Then & Specification by Example (2013) | 2026-12-21 | Structuring behavioral acceptance scenarios clearly with or without Gherkin parsers |
| https://cucumber.io/docs/bdd/better-gherkin/ | Cucumber / SmartBear | Writing Better Gherkin (Declarative vs. Imperative, current) | 2026-12-21 | Avoiding brittle UI-coupled step definitions in BDD suites |
