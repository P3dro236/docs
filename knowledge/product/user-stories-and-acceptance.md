---
id: knowledge.product.user-stories
title: "Actionable User Stories (INVEST) and Testable Acceptance Criteria"
kind: knowledge
domain: product
status: active
version: 0.1.0
aliases: [user-stories, invest, vertical-slicing, acceptance-criteria, definition-of-done, knowledge.product.user-stories--dod, knowledge.product.acceptance]
covers: [knowledge.product.user-stories, knowledge.product.acceptance]
tags: [product, user-stories, acceptance, planning, quality]
depends_on: [core.quality-policy, knowledge.product.prd]
related: [knowledge.quality.tdd, knowledge.ux.mental-models, knowledge.collaboration.task-graph]
sources: ["https://xp123.com/invest-in-good-stories-and-smart-tasks/", "https://www.mountaingoatsoftware.com/blog/five-simple-but-powerful-ways-to-split-user-stories", "https://www.atlassian.com/agile/project-management/user-stories"]
updated: 2026-12-21
---

# Actionable User Stories (INVEST) and Testable Acceptance Criteria

## Problem, Applicability, and Counterexamples

Breaks broad product goals into small, independently deliverable vertical increments with binary pass/fail acceptance criteria—preventing vague "implement auth" tickets that hide half-finished edge cases and endless review arguments over whether work is truly done.

**When to use**: Sprint/milestone planning, backlog refinement, ATDD/SDD test authoring, and scoping discrete task packets for human engineers or AI agents.

**When to avoid / Counterexamples**:
- **Do NOT force technical refactoring or infrastructure tasks into artificial user-story templates** (*"As a database, I want an index so that I can scan faster"* is theater!)—write honest engineering tasks stating technical objective, risk reduced, and measurable verification command instead!
- Never slice stories horizontally by layer (*"Story 1: Build DB table; Story 2: Build API; Story 3: Build UI"*)—horizontal slices deliver zero testable user value until all three finish!

## Mechanism and Worked Example

### User Stories, Vertical Slicing, and the INVEST Checklist
Bill Wake's **INVEST** criteria (2003) distinguish shippable vertical slices from bloated epics:
- **I — Independent**: Minimizes hard blocking dependencies on peer stories so it can be ordered or shipped cleanly.
- **N — Negotiable**: Captures user intent (`As a <specific role>, I want <capability>, so that <observable outcome>`), leaving exact implementation negotiable with engineering/design.
- **V — Valuable**: Delivers a concrete, verifiable slice of end-user (or operator) value on its own.
- **E — Estimable**: Clear enough that engineering understands complexity, unknowns, and constraints (if not, run a time-boxed discovery spike first!).
- **S — Small**: Sized to complete, review, and integrate cleanly within **1–3 days** (keeps PR diffs within the empirical `<= 400 LOC` review ceiling, see [Code Review](../quality/code-review.md)!).
- **T — Testable**: Carries unambiguous, binary pass/fail acceptance criteria.

**SPIDR Vertical Slicing Techniques** (Mike Cohn): Split oversized stories by **S**pike, **P**aths (happy path first, alternate payment/auth flows next), **I**nterfaces (web/CLI first, advanced filter bar next), **D**ata (single currency first, multi-currency next), or **R**ules (core validation first, edge-case promo stacking next).

### Objective Acceptance Criteria and Definition of Done (DoD)
Separate **story-specific Acceptance Criteria** from the repository-wide **Definition of Done (DoD)**:
- **Acceptance Criteria (Unique per Story)**: Write **3–7 concrete, falsifiable conditions** covering:
  1. Happy path observable behavior (Given / When / Then or crisp bulleted assertions).
  2. Key **negative / boundary / authorization cases** (invalid input -> `422` RFC 9457; cross-tenant actor -> `403`/`404`; empty state; network retry idempotency).
  3. Concrete non-functional bounds if story-specific (e.g., export completes for 50k rows in `< 30s`).
- **Definition of Done (Global Baseline — never repeat on every ticket!)**: Clean CI (types, lint, unit/integration/contract tests, secret & CVE scans), WCAG 2.2 AA + Light/Dark + `375px` mobile check (for UI), zero console/hydration errors, independent `role.code-reviewer` / `role.security-auditor` sign-off, updated docs/migrations, and verified staging smoke check.

**Worked Example (unexecuted INVEST user story + falsifiable acceptance criteria):**

```markdown
<!-- Unexecuted example — Vertical User Story with binary positive + negative Acceptance Criteria -->
### Story: Void an Unpaid Invoice
**As a** tenant Billing Admin, **I want** to void an open invoice with a recorded reason, **so that** erroneous charges are cancelled without deleting audit history.

**Acceptance Criteria**:
1. **Given** an `open` invoice in the admin's tenant, **When** `POST /v1/invoices/{id}:void` is called with a `3–200` char `reason`, **Then** status transitions to `void`, an immutable audit row records `(actor_id, reason, timestamp_utc)`, and HTTP `200` returns the updated invoice.
2. **Given** a `paid` invoice, **When** void is attempted, **Then** the API returns HTTP `409` (`application/problem+json`) leaving status `paid`.
3. **Given** a Billing Admin from Tenant B, **When** voiding Tenant A's invoice, **Then** the API returns `403`/`404` with zero state mutation.
4. **UI**: Action requires an explicit confirmation modal stating irreversible impact, labeled `"Void Invoice"` / `"Keep Invoice"`, operable via keyboard and passing `axe-core` in Light and Dark themes.
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low (10–15 minutes during refinement per story); prevents the single costliest engineering waste—reworking misunderstood edge cases after code review.
- **Maintenance impact**: Convert acceptance criteria directly into automated ATDD/BDD tests ([TDD, ATDD, BDD, and SDD](../quality/tdd-bdd-atdd-and-spec-driven.md)) so criteria stay executable long after the ticket closes.
- **Testing strategy**: Check every criterion against the "binary testability test": could two independent QA engineers disagree on whether it passed? If yes, rewrite with concrete inputs and expected outputs!

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Writing vague criteria like `"Works nicely"`, `"Fast"`, or `"Handles errors properly"`; listing only the happy path while ignoring authorization, validation, empty states, and concurrency; splitting stories horizontally (`DB`, `API`, `UI`) delaying integration until sprint end; cramming 40 acceptance criteria into one giant unreviewable 3-week epic; forcing infra refactoring into silly `"As a server..."` personas.
- **Multi-agent guidance**: Acceptance criteria are the primary verification prompt for implementation and verification agents (`role.verifier`)—require every task packet to include explicit positive AND negative criteria mapped 1:1 to runnable verification commands.
- **Compatible approaches**: Pair with [PRD and Scope](./prd-and-scope.md), [TDD, ATDD, BDD, and SDD](../quality/tdd-bdd-atdd-and-spec-driven.md), and [Mental Models, Personas, and Journeys](../ux/mental-models-personas-and-journeys.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Short vertical story (or technical task card for infra) + 3–6 crisp binary Acceptance Criteria (happy + negative + authz/a11y) + one repo-wide `Definition of Done`.
- **Migration path**: Informal bullet tasks -> INVEST vertical slicing + Given-When-Then criteria -> automated ATDD spec suites generated straight from criteria.
- **Validation checklist**:
  - [ ] Story slices vertically end-to-end and fits comfortably within 1–3 days (`<= 400 LOC` reviewable PRs).
  - [ ] Technical/infra tasks use clear engineering objective cards (zero forced fake user personas).
  - [ ] Every acceptance criterion is binary-testable and covers both happy paths and negative/authz/error cases.
  - [ ] Global quality gates live in a single repo-wide Definition of Done.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://xp123.com/invest-in-good-stories-and-smart-tasks/ | Bill Wake | INVEST in Good Stories, and SMART Tasks (2003, enduring reference) | 2026-12-21 | Original INVEST heuristic for vertical, independent, small, testable user stories |
| https://www.mountaingoatsoftware.com/blog/five-simple-but-powerful-ways-to-split-user-stories | Mike Cohn | SPIDR: Five Ways to Split User Stories (current) | 2026-12-21 | Vertical story splitting by Spike, Paths, Interfaces, Data, and Rules |
| https://www.atlassian.com/agile/project-management/user-stories | Atlassian Agile Coach | User Stories, Acceptance Criteria & Definition of Done (current) | 2026-12-21 | Distinguishing per-story acceptance criteria from team-wide Definition of Done |
