---
id: knowledge.engineering.aha
title: "Abstraction Heuristics: Balancing WET, AHA, and the Rule of Three Against Premature Coupling"
kind: knowledge
domain: engineering
status: active
version: 0.1.0
aliases: [wet, write-everything-twice, rule-of-three, aha, avoid-hasty-abstractions, wrong-abstraction, knowledge.engineering.wet, knowledge.engineering.rule-of-three]
covers: [knowledge.engineering.wet, knowledge.engineering.rule-of-three, knowledge.engineering.aha]
tags: [engineering, aha, wet, rule-of-three, abstraction, maintainability]
depends_on: [core.quality-policy, knowledge.engineering.kiss, knowledge.engineering.refactoring]
related: [knowledge.engineering.solid, knowledge.engineering.design-patterns, knowledge.architecture.vertical-slice]
sources: ["https://sandimetz.com/blog/2016/1/20/the-wrong-abstraction", "https://kentcdodds.com/blog/aha-programming", "https://refactoring.com/"]
updated: 2026-12-21
---

# Abstraction Heuristics: Balancing WET, AHA, and the Rule of Three Against Premature Coupling

## Problem, Applicability, and Counterexamples

Prevents the costliest self-inflicted maintainability trap in software engineering—creating speculative, brittle shared abstractions after seeing two superficially similar snippets that later diverge along different business axes and force flag-ridden conditionals across the codebase.

**When to use**: Every time an engineer or coding agent notices similar code in two modules and wonders *"Should I extract a shared utility/base class right now, or keep these two implementations independent?"*

**When to avoid / Counterexamples**:
- **Never apply WET or Rule of Three to *authoritative domain invariants* or *security boundaries***—duplicating tax calculations, password hashing parameters, tenant RBAC checks, or canonical API/DB schemas creates silent inconsistency and security vulnerabilities; deduplicate authoritative knowledge immediately (`knowledge.engineering.dry`)!

## Mechanism and Worked Example

### WET (Write Everything Twice): Tolerating Strategic Duplication
**WET ("Write Everything Twice")** counters dogmatic DRY applied to *code structure* rather than *domain knowledge*:
- **True Knowledge Duplication (Extract immediately!)**: Two places enforcing the same business rule (*"Invoices over $10k require manager approval"* or *"Validate tenant ownership"*). If the policy changes, both MUST change together—sharing one source of truth prevents divergence bugs.
- **Accidental / Coincidental Structural Similarity (Keep WET!)**: An `AdminExportForm` and a `CustomerProfileForm` happen to share 3 similar HTML inputs today, yet evolve for completely different users tomorrow. Keeping them separate avoids coupling unrelated lifecycles!

### The Rule of Three: Waiting for Stable Generalization Seams
Popularized by Martin Fowler (attributed to Don Roberts in *Refactoring*):
1. **Occurrence #1**: Just write straightforward, concrete, local code solving the exact problem.
2. **Occurrence #2**: Notice the similarity, wince slightly, and keep it concrete/local unless it is a core domain invariant—two points define a line, not yet a stable pattern!
3. **Occurrence #3**: Three independent real call sites reveal *which parts are truly invariant* and *which parts genuinely vary*—now extract a clean, minimal abstraction grounded in observed reality rather than speculation!

### AHA (Avoid Hasty Abstractions) and Wrong-Abstraction Recovery
Coined by Kent C. Dodds (2020) synthesizing Sandi Metz's *The Wrong Abstraction* (2016): **"Prefer duplication over the wrong abstraction."**
- **How Wrong Abstractions rot (Sandi Metz's 6-step trap)**: Someone extracts a shared helper too early -> Requirement #3 differs slightly -> next engineer adds `isSpecialMode: boolean` -> Requirement #4 adds `skipHeader?: boolean` and `overrideLayout?: "compact" | "full"` -> soon a 200-line branching monster terrifies everyone and couples 6 unrelated screens!
- **Objective Recovery Protocol (Reverse the Sunk-Cost Fallacy)**:
  1. **Inline** the bloated shared helper back into every caller (`Refactor -> Inline`).
  2. Delete the branches each caller doesn't use.
  3. Re-extract *only* the tiny, genuinely identical pure primitives (if any remain) once each caller is crystal clear again!

### Objective Extraction Decision Matrix
| Signal | Action | Rationale |
|---|---|---|
| Same authoritative security/billing/policy invariant (`>= 2` places) | **Extract immediately (DRY)** | Divergence creates security/financial bugs |
| Pure stateless math/format helper (`formatMoney`, `clampLimit`) | **Extract at `2–3` uses** | Zero hidden business-axis coupling |
| Two UI screens / vertical slices that look similar today | **Keep separate (WET / AHA)** | Likely to diverge for different user roles |
| Shared helper already has `>= 2–3` caller-specific boolean mode flags | **Inline & split (Wrong-Abstraction Recovery)** | Cheaper to duplicate than maintain coupled flags |

**Worked Example (unexecuted Wrong-Abstraction smell vs. clean separated AHA functions in TypeScript):**

```typescript
// Unexecuted example — BAD (hasty abstraction accumulating caller-specific boolean flags)
// function renderUserRow(u: User, isAdmin: boolean, compact: boolean, showAudit: boolean) { ... }

// GOOD (AHA) — Keep divergent callers cleanly separated; share only tiny pure primitives
export function formatUserLabel(u: { name: string; email: string }): string {
  return `${u.name} <${u.email}>`;
}
export function renderAdminAuditRow(u: AdminUser) { /* focused admin layout, zero flags */ }
export function renderTeamMemberRow(u: MemberUser) { /* focused member layout, zero flags */ }
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Zero tooling cost; dramatically reduces long-term cost of change by keeping modules loosely coupled and readable locally without chasing 5 layers of generic wrappers.
- **Maintenance impact**: Slightly more lines of straightforward concrete code initially (20–40 lines), repaid tenfold whenever one feature pivots without breaking three unrelated screens.
- **Testing strategy**: Concrete, decoupled functions require simpler unit tests with zero combinatorial flag-matrix explosion ($2^k$ flag permutations disappear!).

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Copy-pasting critical security/authz/billing rules across handlers under the excuse of "WET" (catastrophic divergence risk!); refusing to inline a flag-ridden shared component because of sunk-cost pride; letting AI coding agents prematurely invent `BaseGenericCrudService<T, DTO, Filter>` after seeing 1 endpoint; extracting shared utilities into an unowned `src/utils/misc.ts` junk drawer.
- **Multi-agent guidance**: Instruct coding agents explicitly: *keep new helpers local to their feature/slice until 3 genuine call sites exist (except authoritative security/domain invariants), and never add caller-specific boolean mode flags to an existing shared helper!*
- **Compatible approaches**: Pair with [Clean Code Principles](./clean-code-principles.md), [Refactoring](./refactoring.md), and [Vertical Slice Architecture](../architecture/vertical-slice-and-packaging.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Share authoritative domain/security invariants once; keep feature/UI code concrete until 3 real call sites prove a clean parameter-free (or narrow) abstraction seam; inline any helper exceeding 2 caller-mode flags.
- **Migration path**: Concrete feature implementations -> observe 3 independent uses -> extract narrow pure primitive -> periodically inline any shared helper that turns into a flag-driven monolith.
- **Validation checklist**:
  - [ ] Authoritative security, billing, and domain invariants exist in one single source of truth (DRY).
  - [ ] Shared helpers have `>= 3` real call sites (or clear single-axis invariance) and zero caller-specific boolean mode flags.
  - [ ] Feature slices tolerate coincidental structural duplication rather than coupling unrelated change axes.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://sandimetz.com/blog/2016/1/20/the-wrong-abstraction | Sandi Metz | The Wrong Abstraction (Jan 20, 2016, enduring classic) | 2026-12-21 | How hasty abstractions accumulate flags, sunk-cost traps, and inline-to-recover refactoring |
| https://kentcdodds.com/blog/aha-programming | Kent C. Dodds | AHA Programming — Avoid Hasty Abstractions (June 2020) | 2026-12-21 | Synthesizing DRY, WET, and optimizing for change rather than minimizing line count |
| https://refactoring.com/ | Martin Fowler (citing Don Roberts) | Refactoring: Improving the Design of Existing Code (2nd ed., Addison-Wesley, 2018) | 2026-12-21 | The Rule of Three heuristic for timing structural generalization |
