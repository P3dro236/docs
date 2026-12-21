---
id: knowledge.engineering.refactoring
title: Safe Incremental Refactoring and Functional Preservation
kind: knowledge
domain: engineering
status: partial
version: 0.1.0
covers:
  - knowledge.engineering.refactoring
aliases:
  - refactoring
  - safe-refactoring
  - functional-preservation
tags: [knowledge, engineering, refactoring, characterization, incremental, functional-preservation]
depends_on: [core.constitution, core.approvals, core.quality-policy]
related:
  - area.knowledge
  - knowledge.engineering.kiss
  - knowledge.engineering.solid
  - knowledge.quality.regression
  - knowledge.quality.debt
  - knowledge.quality.code-review
  - knowledge.collaboration.handoff
sources: [SRC-004, SRC-018, SRC-023, SRC-037, SRC-038]
provenance: "Consolidated and normalized from user-owned local refactoring standards SRC-004, SRC-018, SRC-023, SRC-037, and SRC-038; trigger rules and dead-code gates harmonized with core.constitution and core.approvals."
updated: 2026-12-21
---

# Safe Incremental Refactoring and Functional Preservation

Refactoring improves the internal structure, modularity, readability, testability, and security of existing code **without changing observable external behavior**, unless a behavioral change is explicitly approved by the user.

## Problem, Applicability, and Counterexamples

- **Problem solved**: Eliminates structural debt and architectural erosion without triggering "big bang" rewrites, silent feature loss, contract breakage, or unverified regressions.
- **When it applies (strictly on demand)**:
  - Explicit requests to refactor a project or substantial module.
  - Restructurings, application modernization (language, framework, or pattern upgrades), layer decoupling, or technical debt elimination.
  - Applying clean-code or architectural standards across an existing codebase.
- **Counterexamples (when NOT to activate full refactoring ceremony)**:
  - Isolated new feature implementation.
  - Point bug fixes that do not require structural reorganization.
  - Technical questions, explanations, or trivial cosmetic adjustments.
  - Codebases where the user actually wants a behavioral redesign rather than behavior-preserving structural improvement (separate specification and approval are required first).

## Mechanism and Worked Example

### Functional Preservation Invariant

No feature, business rule, screen, UI component, form field, user-facing label or message, endpoint, validation rule, external integration, public contract, or persisted data compatibility may be silently removed or altered.

### Eight-Phase Safe Refactoring Model

| Phase | Primary Role | Core Output | Objective Exit Gate |
|---|---|---|---|
| **1. Functional Inventory** | Architect (read-only) | Baseline inventory of routes, screens, components, copy, business rules, validations, integrations, contracts, and data schemas | 100% of target scope mapped with files/symbols and I/O; zero production edits |
| **2. Architectural Diagnosis** | Architect (read-only) | Prioritized structural findings linked to files/symbols and impact | Root-cause debt separated from personal preference; zero production edits |
| **3. Characterization** | Architect + Developer | Automated characterization tests covering under-tested critical flows | Characterization suite executes and passes on the **unmodified baseline** before structural edits |
| **4. Incremental Planning** | Architect (+ user approval gate) | Ordered, compilable, reversible batches with ADRs, risks, and acceptance criteria | Explicit user approval obtained if any behavioral change, public contract change, deletion, or data migration is required |
| **5. Incremental Implementation** | Developer | Small, verifiable batch diffs executed in planned order | Public contracts, copy, validations, and data compatibility preserved after every batch; zero stubbed implementations |
| **6. Regression and Quality Validation** | Developer | Test suite, characterization tests, linter, formatter, type-check, build, and regression checklist | All checks green after the last edit with zero skipped tests or weakened assertions |
| **7. Independent Audit** | Independent Auditor (read-only) | Independent review verdict against functional inventory, regression checklist, and 4-pillar review criteria | Distinct reviewer from author confirms functional parity and zero blocking findings |
| **8. Compliance Report** | Developer / Coordinator | Factual summary of observed files, symbols, executed checks, verdict, and remaining items | Only directly observed facts reported; no unauthorized pushes or destructive operations |

### Safe Incremental Execution Order

Execute structural changes in low-risk-to-high-risk order rather than rewriting everything at once:

1. **Stabilize boundaries**: Verify characterization tests on critical routes, services, and calculations before moving code.
2. **Non-destructive local cleanup**: Standardize local names, extract magic constants, and introduce guard clauses inside existing functions without changing exported APIs.
3. **Extract pure and data-driven logic**: Isolate deterministic business rules from I/O, HTTP, or DOM side effects, and replace repetitive conditionals with declarative lookup maps.
4. **Modular reorganization**: Split oversized files or classes into cohesive modules, keeping temporary re-exports or adapters while many callers still reference legacy paths; remove adapters only after all callers are updated, tested, and approved.
5. **Harden boundaries**: Centralize input validation and explicit error handling while preserving exact contractual status codes and error payload semantics.

**Stack-Specific Incremental Tactics:**
- **JS / TS / React**: Extract custom hooks for complex state/effects, keep presentational components lean, and replace `any` with validated types or schemas already used by the repository.
- **Node.js / Express**: Separate `router -> controller (HTTP/validation) -> service (pure rules) -> repository (parameterized queries)`.
- **Java / C#**: Prefer constructor injection and immutable records/DTOs; split oversized services by use case without inventing unnecessary 1-to-1 interfaces.
- **SQL**: Preserve schema compatibility; isolate and optimize queries without changing result semantics or executing destructive DDL without explicit approval.

**Worked Example (Safe Module Split Using Temporary Re-Export):**

```typescript
// Step 1: Extract cohesive billing calculator into billing/pricing.ts
export function calculateSubtotal(items: ReadonlyArray<{ priceCents: number; qty: number }>): number {
  return items.reduce((sum, item) => sum + item.priceCents * item.qty, 0);
}

// Step 2: Preserve existing callers in legacy billing.ts via re-export during migration
export { calculateSubtotal } from "./billing/pricing";
```

Once characterization tests confirm zero regression, migrate callers incrementally in a dedicated batch and remove the compatibility re-export only with approval if external consumers may import it.

### Mandatory Approval and Autonomy Boundaries

Agents may autonomously inspect, inventory, diagnose, plan, and add non-destructive characterization tests. Agents must **stop and obtain explicit user approval** before:

1. Removing features, screens, components, endpoints, or files that might still have active or dynamic references.
2. Altering observable business rules or user-facing behavior.
3. Breaking public contracts (APIs, DTOs, schemas, CLI flags, shared component props).
4. Executing database migrations that impact existing persisted data.
5. Introducing significant new external dependencies or running destructive repository operations (`reset --hard`, `push --force`).

## Implementation Cost and Maintenance

- **Initial setup cost**: Moderate upfront investment in Phases 1–4 (functional inventory and characterization tests), proportional to the size and risk of the legacy surface.
- **Ongoing maintenance**: Dramatically lowers post-refactoring incident rates and rework by catching subtle serialization, UI copy, or legacy-data regressions at the exact batch that introduced them. *(Comparative cost analysis for Strangler Fig and Branch by Abstraction patterns is deferred to Phase 2.)*

## Risks, Anti-Patterns, and Compatible Approaches

- **Common failure modes**:
  - "Big bang" multi-file rewrites that combine structural cleanup with silent behavioral changes.
  - Replacing existing implementations with stubs, placeholders, or skipped tests to make builds pass.
  - Self-approving a large refactoring without independent read-only verification.
  - Treating an apparent legacy quirk as a bug and changing it silently instead of confirming intended business behavior with the user.
- **Compatible complementary approaches**:
  - Regression prevention and characterization testing ([../quality/regression-and-characterization-testing.md](../quality/regression-and-characterization-testing.md)).
  - Technical debt diagnosis ([../quality/technical-debt-diagnosis.md](../quality/technical-debt-diagnosis.md)).
  - Multi-agent role delegation and isolation ([../collaboration/multi-agent-handoff-and-isolation.md](../collaboration/multi-agent-handoff-and-isolation.md)).

## Simpler Alternatives and Migration Path

- **Simpler default**: For small, well-tested modules (single file with existing high-confidence unit tests), apply focused local cleanup (rename, guard clauses, extract function) followed by standard test execution and independent code review without creating multi-document refactoring artifacts.
- **Migration path**: Escalate from local cleanup to the full 8-phase protocol whenever test coverage is weak, multiple modules share contracts, or user-visible flows and persisted data could regress silently.

> **Verification note (Stage 3C):** Automated codemods that reorder function arguments can alter observable behavior if argument expressions have side effects; verify purity or preserve evaluation order via temporaries before applying.

## Versioned Primary References

| Reference | Version / Edition | Date Checked | Notes |
|---|---|---|---|
| Owned local standard `SRC-004` (normalized) | Phase 1 curation (`0.1.0`) | 2026-12-21 | 8-phase safe refactoring standard and functional preservation invariant |
| Owned local standards `SRC-018`, `SRC-023`, `SRC-037`, `SRC-038` (normalized) | Phase 1 curation (`0.1.0`) | 2026-12-21 | Consolidated on-demand triggers, negative exclusions, incremental tactics, and phase gates |
| [core/quality-policy.md](../../core/quality-policy.md) | `0.1.0` | 2026-12-21 | Bounded review loop, dead-code approval rule, and evidence standards |


<!-- Neon Phase 2 additive patch (## Versioned Primary References) -->

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://refactoring.com/catalog/ | Martin Fowler | Refactoring: Improving the Design of Existing Code (2nd ed., Addison-Wesley, 2018) | 2026-12-21 | Canonical catalog of behavior-preserving refactoring mechanics |
| https://martinfowler.com/bliki/BranchByAbstraction.html | Martin Fowler / Paul Hammant | Branch by Abstraction (2014) | 2026-12-21 | Incremental mainline replacement without long-lived branches |
| https://martinfowler.com/bliki/StranglerFigApplication.html | Martin Fowler | Strangler Fig Application (2004 / updated 2024) | 2026-12-21 | Incremental legacy replacement via routing facade |
| https://www.informit.com/store/working-effectively-with-legacy-code-9780131177055 | Michael C. Feathers | Working Effectively with Legacy Code (Prentice Hall, 2004) | 2026-12-21 | Seams, Sprout/Wrap patterns, and characterization testing |
| https://ast-grep.github.io/ | ast-grep Maintainers | ast-grep Documentation (current) | 2026-12-21 | Tree-sitter AST structural search and rewrite rules for codemods |

## Phase 2 Research Gaps

- Formal references to primary refactoring catalogs (Martin Fowler's *Refactoring*, Michael Feathers' *Working Effectively with Legacy Code* seam and characterization patterns) and large-scale migration patterns (Branch by Abstraction, Strangler Fig, Parallel Run) need primary-source verification in Phase 2.
- Automated refactoring tooling comparisons (codemods, AST transforms, IDE structural refactors) remain to be documented in Phase 2.

<!-- Neon Phase 2 additive patch (## Phase 2 Research Gaps) -->

### Primary Catalogs, Large-Scale Migration Patterns, and Automated Tooling

- **Foundational catalogs**:
  - Martin Fowler's *Refactoring* (2nd ed., 2018) codifies behavior-preserving micro-refactors (Extract Function, Replace Conditional with Polymorphism, Split Phase, Parameterize Function).
  - Michael Feathers' *Working Effectively with Legacy Code* (2004) defines **seams** (places where behavior can be altered without editing call sites), Sprout/Wrap patterns, and **characterization tests** to lock down observed behavior before editing untested code.
- **Large-scale migration patterns** (select by blast radius):
  1. **Branch by Abstraction**: Introduce an interface seam on mainline, build the replacement incrementally behind it across small PRs, switch callers via flag/config, then remove legacy code—avoiding long-lived divergent Git branches.
  2. **Strangler Fig**: Route incremental slices of endpoints/workflows through a facade from legacy modules to replacement modules until legacy usage hits zero.
  3. **Parallel Run (Shadow Verification)**: Execute candidate logic alongside live logic with candidate side effects suppressed; cut over only after diff telemetry confirms zero unexplained discrepancies.
- **Automated refactoring tooling comparison**:
  - *IDE / LSP structural refactors (TypeScript LS, IntelliJ, Roslyn, rust-analyzer)*: First choice for type-aware symbol renames and extractions.
  - *AST codemods (`ast-grep`, `ts-morph`, `jscodeshift`, `LibCST`, `go fix`)*: First choice for repeatable multi-file API migrations; commit the codemod rule with the diff.
  - *Regex search-and-replace*: Acceptable only for literal strings; unsafe for scope-sensitive symbol renames.

### Practical Implementation (Unexecuted `ast-grep` Structural Rewrite Rule)

```yaml
# migrate-legacy-logger.yml (unexecuted example)
id: migrate-legacy-logger
language: typescript
rule:
  pattern: legacyLog($MSG, $META)
fix: logger.info($META, $MSG)
```

### Testing, Approvals, and Multi-Agent Guidance

- **Commit separation invariant**: Keep pure structural commits (`refactor:`) strictly separate from functional changes (`feat:`/`fix:`) so reviewers can verify behavior preservation cleanly.
- **Approval gate**: Per `core/approvals.md`, removing deprecated legacy paths or unused dependencies after cutover requires verified zero callers and explicit user approval.
- **Validation checklist**:
  - [ ] Characterization/regression tests exist and pass before refactoring begins.
  - [ ] Refactoring diffs contain zero intentional behavior changes.
  - [ ] AST codemod diffs pass full type-checking and test verification.

