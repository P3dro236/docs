---
id: knowledge.quality.debt
title: Technical Debt and Architectural Health Diagnosis
kind: knowledge
domain: quality
status: partial
version: 0.1.0
covers:
  - knowledge.quality.debt
aliases:
  - technical-debt
  - debt-diagnosis
  - architectural-diagnosis
tags: [knowledge, quality, technical-debt, diagnosis, coupling, cohesion, testability]
depends_on: [core.constitution, core.quality-policy]
related:
  - area.knowledge
  - knowledge.engineering.kiss
  - knowledge.engineering.solid
  - knowledge.engineering.refactoring
  - knowledge.architecture.layered
  - knowledge.quality.code-review
sources: [SRC-021, SRC-038, "https://wiki.c2.com/?WardExplainsDebtMetaphor", "https://martinfowler.com/bliki/TechnicalDebtQuadrant.html", "https://docs.sonarsource.com/sonarqube-server/latest/user-guide/code-metrics/metrics-definition/", "https://pragprog.com/titles/atcrime2/your-code-as-a-crime-scene-second-edition/"]
provenance: "Normalized from user-owned local architectural diagnosis guide SRC-021 and Phase 2 gate criteria SRC-038; harmonized with core.quality-policy scope and dead-code rules."
updated: 2026-12-21
---

# Technical Debt and Architectural Health Diagnosis

Technical debt diagnosis identifies structural weaknesses that materially increase defect risk, slow down change, or obstruct verification—while filtering out cosmetic preferences and premature pattern prescriptions.

## Problem, Applicability, and Counterexamples

- **Problem solved**: Distinguishes actionable structural debt (cycles, leaked boundaries, untestable I/O coupling, duplicated business rules, security gaps) from subjective style noise before committing engineering effort to refactoring.
- **When it applies**:
  - Pre-refactoring diagnosis (Phase 2 of [../engineering/refactoring.md](../engineering/refactoring.md)).
  - Codebase onboarding, health audits, or modernization scoping.
  - Logging unrelated debt noticed during routine feature or bug-fix reviews without expanding current task scope ([core/quality-policy.md](../../core/quality-policy.md)).
- **Counterexamples (when NOT to classify code as actionable debt)**:
  - Code that is simple, well-tested, and proportional to a small application's scale—even if it does not follow Clean Architecture or DDD.
  - Stylistic preferences that do not improve clarity, testability, maintainability, or security.
  - Modifying unrelated debt opportunistically inside an unrelated bug-fix or feature commit.

## Mechanism and Worked Example

### Five Diagnostic Dimensions

Evaluate structural health relative to the repository's real **scale, stack, and purpose**, linking every finding to concrete files and symbols:

1. **Coupling and Architectural Boundaries**:
   - Domain rules trapped inside HTTP `req`/`res` handlers (Express), framework controllers (Spring/.NET), or React JSX components.
   - Circular dependencies between sibling modules or across architectural layers.
   - Direct database or ORM queries scattered throughout presentation or route files.
2. **Cohesion and Single Responsibility (SRP)**:
   - Oversized "god" files, classes, or components accumulating unrelated responsibilities.
   - Long functions mixing input validation, domain calculations, response formatting, and I/O side effects.
3. **Complexity and Real Duplication**:
   - Repetitive `if/else` or `switch` chains that would be clearer and safer as declarative data-driven dispatch maps.
   - True duplication of critical business rules across multiple files (creating silent drift when only one copy is updated).
4. **Testability**:
   - Hard-coded coupling to system clocks (`Date.now()`), network calls, local filesystems, or mutable global singletons that prevents fast isolated unit tests.
   - Fragile typing (`any`, unsafe casts) and obsolete dependencies blocking safe upgrades.
5. **Security and Reliability**:
   - Missing input validation at external boundaries.
   - Concatenated or interpolated SQL strings.
   - Unescaped HTML rendering (for example, unsanitized `dangerouslySetInnerHTML`).
   - Swallowed exceptions in empty `catch` blocks or leaked stack traces and secrets.

### The Pragmatism Filter

Before promoting any diagnostic finding into a refactoring plan, test it against two mandatory questions:

1. *Does the proposed fix genuinely improve clarity, testability, reliability, or security?*
2. *Does it respect the repository's existing conventions without introducing unnecessary indirection?*

If either answer is **no**, discard the finding from the refactoring plan rather than creating churn.

**Worked Example (Applying the Pragmatism Filter During Diagnosis):**

| Observed Pattern | Diagnostic Dimension | Passes Pragmatism Filter? | Decision |
|---|---|---|---|
| `src/orders/controller.ts:110` mixes tax calculation, SQL query string concatenation, and HTTP response formatting | Coupling + Security + Testability | **Yes** (SQLi risk + untestable tax logic) | Log as high-priority debt: parameterize SQL, extract pure tax function |
| `src/users/repository.ts` uses Spring `JpaRepository` directly without a custom `IUserPort` wrapper | Layering | **No** (adds empty pass-through indirection with zero testability or clarity gain) | Discard; keep direct framework abstraction |

## Implementation Cost and Maintenance

- **Initial setup cost**: Low—diagnosis is strictly read-only and produces a prioritized, symbol-linked list of concrete risks before any code changes occur.
- **Ongoing maintenance**: Recording unrelated debt discovered during routine reviews keeps feature diffs focused while building an evidence-backed backlog for deliberate refactoring cycles.

## Risks, Anti-Patterns, and Compatible Approaches

- **Common failure modes**:
  - **Scope creep**: Fixing unrelated debt opportunistically during a targeted bug fix, obscuring diffs and creating regressions.
  - **Pattern dogma**: Diagnosing healthy simple monoliths as "debt" solely because they lack hexagonal ports or tactical DDD layers.
  - **Unverified dead-code deletion**: Removing apparently unused code during cleanup without checking dynamic references and obtaining explicit user approval ([core/approvals.md](../../core/approvals.md)).
- **Compatible complementary approaches**:
  - Architectural proportionality ([../architecture/pragmatic-architecture-and-boundaries.md](../architecture/pragmatic-architecture-and-boundaries.md)).
  - Safe incremental refactoring ([../engineering/refactoring.md](../engineering/refactoring.md)).
  - Characterization testing before touching high-risk debt ([regression-and-characterization-testing.md](regression-and-characterization-testing.md)).

## Simpler Alternatives and Migration Path

- **Simpler default**: During everyday PR or diff reviews, log out-of-scope structural debt concisely in project state/backlog notes with exact file/symbol references rather than halting feature work.
- **Migration path**: When accumulated debt causes repeated bugs, blocks testing, or impedes a planned upgrade, run a dedicated read-only diagnostic pass across the five dimensions and feed surviving findings (after the pragmatism filter) into an approved incremental refactoring plan.

## Versioned Primary References

| Reference | Version / Edition | Date Checked | Notes |
|---|---|---|---|
| Owned diagnostic guide `SRC-021` (normalized) | Phase 1 curation (`0.1.0`) | 2026-12-21 | Five structural diagnostic dimensions and the pragmatism filter |
| Owned phase gate guide `SRC-038` (normalized) | Phase 1 curation (`0.1.0`) | 2026-12-21 | Phase 2 architectural diagnosis criteria separating real debt from personal preference |
| [core/quality-policy.md](../../core/quality-policy.md) | `0.1.0` | 2026-12-21 | Scope boundary for logging unrelated debt and approval gate for dead-code removal |

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://wiki.c2.com/?WardExplainsDebtMetaphor | Ward Cunningham | The WyCash Portfolio Management System, OOPSLA (1992) | 2026-12-21 | Original financial metaphor for technical debt |
| https://martinfowler.com/bliki/TechnicalDebtQuadrant.html | Martin Fowler | Technical Debt Quadrant (2009) | 2026-12-21 | 2x2 classification of reckless/prudent and deliberate/inadvertent debt |
| https://docs.sonarsource.com/sonarqube-server/latest/user-guide/code-metrics/metrics-definition/ | SonarSource | SonarQube Metrics Definition / SQALE Model (current) | 2026-12-21 | SQALE technical debt remediation cost and maintainability rating definitions |
| https://pragprog.com/titles/atcrime2/your-code-as-a-crime-scene-second-edition/ | Adam Tornhill | Your Code as a Crime Scene (2nd ed., Pragmatic Bookshelf, 2024) | 2026-12-21 | Hotspot prioritization combining Git change frequency with complexity |

## Extended Guidance

### Foundational Debt Models and Churn-Weighted Hotspot Prioritization

- **Ward Cunningham (OOPSLA 1992)**: Coined technical debt as shipping an initial partial understanding of a domain to learn faster, paying ongoing "interest" on changes until refactored—explicitly distinguishing deliberate learning trade-offs from sloppy unreviewed code.
- **Martin Fowler's Technical Debt Quadrant (2009)**: Classifies debt across **Prudent vs. Reckless** and **Deliberate vs. Inadvertent** axes. Only Prudent debt belongs in normal product delivery; Reckless-Deliberate shortcuts ("skip tests/design") compound interest immediately.
- **SQALE / SonarQube remediation model**: Estimates remediation principal by summing static-rule fix times to compute a Debt Ratio. Limitation: static issue counts ignore change frequency and miss cross-module architectural coupling.
- **Behavioral hotspot analysis (Adam Tornhill, *Your Code as a Crime Scene*, 2nd ed. 2024)**: Prioritize payback by **Complexity × Git Change Frequency (Churn) × Defect Concentration**. Complex code that never changes carries minimal interest; complex code edited every sprint with frequent incidents delivers the highest refactoring ROI.

### Comparing Two Debts With Numbers

Estimate what each debt costs per quarter, then divide the cost of fixing it by that amount:

- $\text{interest} = \text{changes per quarter} \times \text{extra hours per change} + \text{incidents per quarter} \times \text{hours per incident}$
- $\text{payback in quarters} = \dfrac{\text{hours to fix}}{\text{interest}}$

The numbers below are invented to show the method.

| Debt | Changes × extra hours | Incidents × hours | Interest per quarter | Hours to fix | Payback |
|---|---:|---:|---:|---:|---:|
| A: billing rules mixed into routes | 24 × 1.5 = 36 | 2 × 6 = 12 | 48 h | 32 h | 0.67 quarters |
| B: legacy CSV export, rarely edited | 2 × 2 = 4 | 1 × 16 = 16 | 20 h | 40 h | 2.00 quarters |

Incident counts are small and noisy, so vary them before you decide:

| Incident rates | A payback | B payback | First |
|---|---:|---:|---|
| Both halved | 32 / 42 = 0.76 | 40 / 12 = 3.33 | A |
| As measured | 32 / 48 = 0.67 | 40 / 20 = 2.00 | A |
| Both doubled | 32 / 60 = 0.53 | 40 / 36 = 1.11 | A |
| A halved, B at 4 times | 32 / 42 = 0.76 | 40 / 68 = 0.59 | **B** |

A wins unless B's incidents are more than about three times what was measured while A's fall by half. If your ranking flips inside a range you find plausible, do not start the large rewrite. Collect better counts for a month, or fix only the symptom, such as capping the export's memory.

The model covers engineering time only. Security exposure, legal deadlines and customer harm can outrank any payback. Do not rank by static issue counts: a file with 200 warnings that changes once a year has almost no interest.

### Practical Implementation (Unexecuted Git Churn Hotspot Query)

```bash
# Unexecuted example — rank most-frequently edited source files over the last 180 days
git log --since="180 days ago" --name-only --pretty=format: -- src/   | grep -v '^$' | sort | uniq -c | sort -rn | head -n 20
```

### Multi-Agent Guidance and Validation Checklist

- **Multi-agent guidance**: Instruct agents diagnosing debt to intersect Git churn with complexity and incident logs rather than proposing unrequested rewrites of stable, low-churn legacy files.
- **Validation checklist**:
  - [ ] Debt backlog is ranked by active churn + defect risk, not raw linter warning count.
  - [ ] Every deliberate shortcut is tracked with an explicit payback condition.
  - [ ] Stable low-churn files remain untouched unless blocking a security or dependency upgrade.

