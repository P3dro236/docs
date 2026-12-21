---
id: knowledge.engineering.kiss
title: "Pragmatic Clean Code: KISS, DRY, YAGNI, Complexity, and Anti-Patterns"
kind: knowledge
domain: engineering
status: partial
version: 0.1.0
covers:
  - knowledge.engineering.kiss
  - knowledge.engineering.dry
  - knowledge.engineering.yagni
  - knowledge.engineering.complexity
  - knowledge.engineering.anti-patterns
aliases:
  - clean-code
  - kiss
  - dry
  - yagni
  - complexity
  - anti-patterns
  - knowledge.engineering.dry
  - knowledge.engineering.yagni
  - knowledge.engineering.complexity
  - knowledge.engineering.anti-patterns
tags: [knowledge, engineering, clean-code, kiss, dry, yagni, complexity, anti-patterns, data-driven]
depends_on: [core.constitution, core.quality-policy]
related:
  - area.knowledge
  - knowledge.engineering.solid
  - knowledge.engineering.refactoring
  - knowledge.quality.code-review
  - knowledge.quality.debt
sources: [SRC-001, SRC-006, "https://www.sonarsource.com/docs/CognitiveComplexity.pdf", "https://ieeexplore.ieee.org/document/1702388", "https://kentcdodds.com/blog/aha-programming", "https://sandimetz.com/blog/2016/1/20/the-wrong-abstraction"]
provenance: "Normalized from user-owned local engineering standards SRC-001 and SRC-006; dead-code removal harmonized with core.constitution and core.approvals."
updated: 2026-12-21
---

# Pragmatic Clean Code: KISS, DRY, YAGNI, Complexity, and Anti-Patterns

This canonical reference consolidates pragmatic software craft guidelines for day-to-day implementation and refactoring. Its governing principle is **judgment over dogma**: never apply clean-code rules mechanically when doing so reduces clarity, readability, or alignment with an established repository architecture.

## Problem, Applicability, and Counterexamples

- **Problem solved**: Prevents accidental complexity, premature abstraction, brittle duplicated business rules, deep conditional nesting, and silent error handling across application codebases.
- **When it applies**: Any production codebase, library, CLI, API, or frontend surface where code will be read, modified, or maintained across more than one session or contributor.
- **Counterexamples (when NOT to apply rigidly)**:
  - Do not extract a shared helper when two routines merely look structurally similar by coincidence but represent different business rules that evolve independently.
  - Do not enforce mechanical line-count or function-length limits by splitting a linear, cohesive algorithm into fragmented micro-helpers that obscure control flow.
  - Do not remove pre-existing dead code, unused imports, or unused dependencies autonomously during an unrelated task; report them and request explicit user approval first ([core/approvals.md](../../core/approvals.md)).

## Mechanism and Worked Example

### KISS (Keep It Simple and Direct)

Prefer the simplest, most direct implementation that satisfies verified requirements. Every indirection layer must earn its maintenance cost.

- **Intent-revealing naming**: Choose clear, semantic, pronounceable identifiers for files, modules, classes, functions, types, and variables. Avoid opaque abbreviations (`usr`, `cfg`, `tmp`, `mgr`, `proc`), while keeping universally understood domain or protocol abbreviations (`id`, `url`, `http`, `dto`).
- **Action and predicate conventions**: Name functions and methods after their observable action or effect (for example, `calculateOrderTotal`, `parseAuthHeader`), and prefix boolean predicates with `is`, `has`, `can`, or `should`.
- **Eliminate magic values**: Replace unexplained numeric or string literals with named constants or declarative configuration maps.
- **Single-purpose functions**: Keep each function focused on one clear purpose at a single level of abstraction. Prefer **guard clauses** (early returns) to validate preconditions and flatten nested `if/else` trees. When a function exceeds 3–4 parameters, consider grouping related inputs into a semantic options object or struct.
- **No hidden side effects**: Query functions must not silently mutate external state.

### DRY (Don't Repeat Yourself — With Judgment)

Extract repeated logic into a cohesive function or helper when multiple call sites enforce the **same business rule** and share the same reason to change. Tolerate minor local duplication when unifying two branches would couple unrelated domains or require awkward boolean flags.

### YAGNI (You Aren't Gonna Need It)

Do not build speculative wrappers, generic factories, plugin layers, or extension hooks for hypothetical future requirements. Solve the confirmed current requirement cleanly so that future extension remains straightforward without paying upfront indirection cost.

### Complexity and Data-Driven Control Flow

Control cyclomatic and cognitive complexity by making state transitions and rule mappings explicit:

- **Guard clauses first**: Reject invalid inputs and trivial cases at the top of a function before executing the main path.
- **Data-driven design**: Replace repetitive `if/else` or `switch` chains with declarative dispatch tables, configuration maps, or schemas whenever rules vary by data rather than distinct algorithmic structure.
- **Complexity as an inspection signal**: Treat long functions, deep nesting, or large files as signals to inspect architectural boundaries rather than rigid numerical bans ([core/quality-policy.md](../../core/quality-policy.md)).

**Worked Example (Replacing Nested Conditionals with Guard Clauses and Data-Driven Dispatch):**

```typescript
// Before: nested conditionals + magic numbers + silent fallback
function computeShippingFee(order: { total: number; tier: string; isCancelled: boolean }): number {
  if (!order.isCancelled) {
    if (order.total > 0) {
      if (order.tier === "express") {
        return 25;
      } else if (order.tier === "priority") {
        return 15;
      } else if (order.tier === "standard") {
        return 8;
      } else {
        return 0; // silent fallback hides invalid input
      }
    }
  }
  return 0;
}

// After: guard clauses + declarative dispatch table + explicit boundary error
const SHIPPING_FEE_BY_TIER = {
  standard: 8,
  priority: 15,
  express: 25,
} as const;

type ShippingTier = keyof typeof SHIPPING_FEE_BY_TIER;

function computeShippingFeeSafe(order: {
  total: number;
  tier: ShippingTier;
  isCancelled: boolean;
}): number {
  if (order.isCancelled || order.total <= 0) {
    return 0;
  }
  const fee = SHIPPING_FEE_BY_TIER[order.tier];
  if (fee === undefined) {
    throw new RangeError(`Unsupported shipping tier: ${String(order.tier)}`);
  }
  return fee;
}
```

### Anti-Patterns and Boundary Safety

Avoid recurring implementation anti-patterns that degrade reliability or security:

- **Swallowed exceptions**: Never leave empty `catch` blocks. Handle errors explicitly, enrich them with safe operational context, or rethrow.
- **Unvalidated external boundaries**: Validate all external inputs (HTTP payloads, CLI arguments, files, environment variables, form data) at the entry boundary before passing them into domain logic.
- **Unsafe typing and injection surfaces**: Avoid `any` in TypeScript and unsafe casts in statically typed languages; use parameterized queries instead of concatenated SQL; sanitize or escape HTML rendering.
- **Sensitive leakage**: Never expose secrets, tokens, or internal stack traces in logs or user-facing error responses.
- **Redundant comments**: Never write comments that restate *what* the code obviously does (such as incrementing a counter). Comment only *why*: business constraints, external API quirks, documented workarounds, or non-obvious trade-offs.
- **Formatting drift**: Follow the repository's configured formatter and linter (such as ESLint, Biome, Prettier, Checkstyle, Spotless, or `dotnet-format`) rather than imposing personal style.

## Implementation Cost and Maintenance

- **Initial setup cost**: Low for disciplined naming, guard clauses, and data-driven tables; requires checking existing repository linters, formatters, and conventions before editing.
- **Ongoing maintenance**: Reduces long-term change cost by keeping business rules single-sourced and boundary validation explicit. Reviewing complexity indicators periodically prevents gradual drift into monolith functions.

## Risks, Anti-Patterns, and Compatible Approaches

- **Common failure modes**:
  - Over-DRYing unrelated code paths into flag-heavy abstractions ("wrong abstraction" coupling).
  - Removing pre-existing dead code or unused dependencies without checking dynamic references or obtaining explicit user approval ([core/approvals.md](../../core/approvals.md)).
  - Cleaning up unrelated code outside the active task scope, introducing unreviewed regression risk.
- **Compatible complementary approaches**:
  - Pragmatic SOLID and modular boundaries ([solid-and-modular-design.md](solid-and-modular-design.md)).
  - Characterization-backed incremental refactoring ([refactoring.md](refactoring.md)).
  - Four-pillar independent code review ([../quality/code-review.md](../quality/code-review.md)).

## Simpler Alternatives and Migration Path

- **Simpler default**: Keep logic inline in a clear, well-named function with guard clauses until at least two or more real call sites share the same business rule and reason to change.
- **Migration path**:
  1. Introduce guard clauses and named constants locally without altering public signatures.
  2. Replace repetitive conditional chains with declarative lookup maps.
  3. Extract shared pure functions only after confirming shared domain semantics and test coverage.
  4. Report pre-existing unused files, exports, or packages separately for explicit user cleanup approval.

## Versioned Primary References

| Reference | Version / Edition | Date Checked | Notes |
|---|---|---|---|
| Owned local standard `SRC-001` (normalized) | Phase 1 curation (`0.1.0`) | 2026-12-21 | Pragmatic clean code rules: naming, guard clauses, DRY/KISS/YAGNI, data-driven control flow, boundary safety |
| Owned local standard `SRC-006` (normalized) | Phase 1 curation (`0.1.0`) | 2026-12-21 | Global engineering rules consolidated across harnesses |
| [core/quality-policy.md](../../core/quality-policy.md) | `0.1.0` | 2026-12-21 | Complexity indicators as review signals; explicit approval required for dead-code removal |

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.sonarsource.com/docs/CognitiveComplexity.pdf | G. Ann Campbell / SonarSource | Cognitive Complexity: A New Way of Measuring Understandability (v1.7) | 2026-12-21 | Cognitive complexity scoring rules, nesting penalties, and contrast with cyclomatic complexity |
| https://ieeexplore.ieee.org/document/1702388 | Thomas J. McCabe | A Complexity Measure, IEEE Trans. Software Engineering (1976) | 2026-12-21 | Original graph-theoretic definition of cyclomatic complexity |
| https://kentcdodds.com/blog/aha-programming | Kent C. Dodds | AHA Programming (2020) | 2026-12-21 | Avoid Hasty Abstractions heuristic balancing DRY against premature coupling |
| https://sandimetz.com/blog/2016/1/20/the-wrong-abstraction | Sandi Metz | The Wrong Abstraction (2016) | 2026-12-21 | Cost analysis showing duplication is cheaper than an ill-fitting shared abstraction |

## Extended Guidance

### Cyclomatic vs. Cognitive Complexity: Verified Thresholds

| Metric | Primary Specification | What It Measures | Recommended Operational Threshold |
|---|---|---|---|
| **Cyclomatic Complexity ($M$)** | McCabe (IEEE TSE, 1976): $M = E - N + 2P$ | Linearly independent control-flow paths (bounds minimum branch test count) | Warn > `10`; require split/justification > `15` (exempt generated parsers/dispatch tables) |
| **Cognitive Complexity** | SonarSource (G. Ann Campbell, v1.7) | Human comprehension load: +1 per flow break, +1 per nesting level, +1 per boolean operator switch; 0 for flat guard clauses and flat `switch` | Target <= `10` in core domain logic; CI error ceiling `15` (Sonar default) |

#### Rules by language

The two metrics are not interchangeable. Pick one per gate, and check which one your tool computes.

| Language | Tool and rule | Metric | Default | Suggested gate |
|---|---|---|---:|---|
| Python | Ruff `C901` | Cyclomatic | 10 | 10 |
| JavaScript, TypeScript | ESLint `complexity` | Cyclomatic | 20 | Warn at 10 |
| JavaScript, TypeScript | `sonarjs/cognitive-complexity` | Cognitive | 15 | 15 |
| Go | `gocognit` in golangci-lint | Cognitive | 30 | 15 |
| Go | `cyclop` in golangci-lint | Cyclomatic | 10 | 10 to 12 |
| Java | Checkstyle `CyclomaticComplexity`, PMD `CognitiveComplexity` | As named | 10, 15 | Defaults |
| C# | Roslyn `CA1502` (off by default), Sonar `S3776` | Cyclomatic, cognitive | 25, 15 | Lower `CA1502` to 15, or use `S3776` |

**Test the gate with code on both sides of the threshold.** Nesting alone does not raise cyclomatic complexity much. The same functions, measured with Ruff 0.16.9, ESLint 10.17.0, eslint-plugin-sonarjs 4.2.3, gocyclo and gocognit:

| Fixture | Cyclomatic | Cognitive | Gate at 10 cyclomatic, 15 cognitive |
|---|---:|---:|---|
| Four nested `for`/`if` levels | 5 | 10 | Passes both |
| Seven levels with an `else if` chain | 11 in Ruff, 12 in ESLint and gocyclo | 27 | Fails both |
| Dispatch table | 1 | 0 | Passes both |

Ruff reports one less because it does not count boolean operators. A threshold copied from one tool to another can therefore change the result.

Introduce a gate on changed code first, and freeze existing violations. Exempt generated files. Measure linter time in your own CI, since installing dependencies and type checking usually take longer than the complexity rule.

### DRY vs. WET / AHA / Rule of Three Synthesis

- **Authoritative knowledge vs. accidental similarity**: Deduplicate *authoritative domain rules* (tax calculations, authorization policies, canonical validation schemas) immediately. Keep *coincidentally similar* code in separate features independent until three genuine call sites reveal a stable seam (`knowledge.engineering.aha`, `knowledge.engineering.wet`, `knowledge.engineering.rule-of-three`).
- **Wrong-abstraction recovery**: When a shared helper accumulates caller-specific boolean flags (`render(x, isAdmin, isCompact, skipHeader)`), inline the abstraction back into callers and re-extract only the genuinely invariant core (Sandi Metz, *The Wrong Abstraction*).

### Practical Implementation: Static Analysis Gate

The two complexity rules were tested with ESLint 10.17.0 and eslint-plugin-sonarjs 4.2.3. The `max-*` rules were not.

```json
{
  "rules": {
    "complexity": ["warn", 10],
    "sonarjs/cognitive-complexity": ["error", 15],
    "max-depth": ["warn", 3],
    "max-params": ["warn", 4]
  }
}
```

### Multi-Agent Guidance and Validation Checklist

- **Multi-agent guidance**: Coding agents frequently invent speculative base classes or single-use `utils/` wrappers. Require helpers to stay local to their module until >= 3 verified call sites justify extraction, and block diffs that increase cognitive complexity above the CI ceiling.
- **Validation checklist**:
  - [ ] Static cyclomatic and cognitive complexity checks run in CI.
  - [ ] Guard clauses replace deeply nested `if/else` pyramids.
  - [ ] No shared helper branches on caller-specific boolean mode flags.

