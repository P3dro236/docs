---
id: knowledge.product.prd
title: "Product Requirements Documents (PRD) and Disciplined Scope Control"
kind: knowledge
domain: product
status: active
version: 0.1.0
aliases: [prd, product-requirements, scope, non-goals, scope-creep, mvp-scoping, knowledge.product.scope]
covers: [knowledge.product.prd, knowledge.product.scope]
tags: [product, prd, scope, planning, governance]
depends_on: [core.approvals, core.grill-me-policy]
related: [knowledge.product.user-stories, knowledge.product.discovery, knowledge.product.adr]
sources: ["https://www.svpg.com/inspired-how-to-create-tech-products-customers-love/", "https://basecamp.com/shapeup", "https://books.google.com/books/about/Working_Backwards.html?id=YF6IzQEACAAJ"]
updated: 2026-12-21
---

# Product Requirements Documents (PRD) and Disciplined Scope Control

## Problem, Applicability, and Counterexamples

Aligns stakeholders, designers, engineers, and AI agents on *which* user problem is being solved, *what* measurable outcome defines success, and—most critically—*what is explicitly out of scope* before a single line of code is written.

**When to use**: New products, multi-sprint features, cross-team initiatives, or any work involving non-obvious trade-offs, security/privacy impact, or paid commitments.

**When to avoid / Counterexamples**:
- Do not write a 10-page formal PRD for a 30-minute bug fix or minor copy/style tweak—a 5-line issue description with reproduction steps and acceptance criteria suffices.
- Never turn a PRD into a waterfall pixel-by-pixel micro-spec that dictates internal database schemas or robs engineering/design of better technical solutions (**PRD defines the Problem, Outcomes & Constraints; RFC/ADR defines the Technical Solution!**).

## Mechanism and Worked Example

### Lean Outcome-Oriented PRDs (Problem, Constraints, Metrics)
Keep PRDs concise (**1–3 pages** in Git Markdown) and focused on six verifiable sections:
1. **Problem Statement & Target Users**: Who experiences the pain, how often, and what verified evidence supports it ([Discovery, Feasibility, and Cost-Risk](./discovery-feasibility-and-cost-risk.md))?
2. **Measurable Outcomes & Guardrail Metrics**: Pair 1–2 primary success metrics (*"Cut invoice creation time from 90s to < 30s"*) with **counter/guardrail metrics** (*"Zero increase in billing support tickets or p95 API latency"*) so teams cannot game one number by hurting another!
3. **In-Scope Capabilities & User Flows**: Concrete user-facing requirements prioritized cleanly (**Must-Have / Should-Have / Later**), linking to [User Stories and Acceptance Criteria](./user-stories-and-acceptance.md).
4. **Explicit Non-Goals (Out of Scope)**: The single highest-leverage section in any PRD—prevents silent assumptions and mid-sprint derailment.
5. **Hard Constraints (Non-Functional Requirements)**: Security/authz boundaries, privacy/LGPD/GDPR data scope, WCAG 2.2 AA & mobile-web targets, latency/availability SLOs, budget ceiling, and hard deadlines.
6. **Open Questions & Rollout Criteria**: Unresolved assumptions paired with named owners and exact release/rollback gates ([Roadmap and Launch](./roadmap-and-launch.md)).

### Scope Boundaries, Explicit Non-Goals, and Scope-Creep Governance
Scope fails silently when "just one quick extra field" turns a 1-week ship into an endless 2-month slog:
- **Appetite / Time-Box vs. Variable Scope (Shape Up principle)**: Fix the time/budget appetite and flex scope cleanly by cutting nice-to-have bells and whistles rather than cutting tests, security checks, or accessibility!
- **Vertical Slice MVP**: Cut scope *horizontally* (fewer features delivered completely end-to-end—usable, tested, secure, accessible) rather than shipping 10 half-baked features with broken edge cases!
- **Change-Control Rule**: Any new requirement discovered mid-implementation triggers an explicit trade-off: **(a) Defer to `v1.1` backlog**, **(b) Swap out an equal-sized in-scope item**, or **(c) Explicitly approve extended timeline/cost** (`core/approvals.md`)—never absorb scope silently!

**Worked Example (unexecuted lean 1-page Git-tracked PRD header + Non-Goals block):**

```markdown
<!-- Unexecuted example — Lean PRD core contract (docs/product/prd-cursor-export.md) -->
# PRD: Asynchronous CSV Invoice Export
- **Status**: Approved | **Owner**: Product Lead | **Target**: v0.4.0
- **Problem**: Tenants with >10k invoices hit HTTP 504 timeouts on synchronous export.
- **Success Metric**: 99% of exports up to 250k rows complete cleanly; p95 API latency stays <200ms.
- **In Scope (Must-Have)**: Async queued export, RFC 4180 UTF-8 CSV (formula-injection escaped), signed 15-min download link, tenant-scoped RBAC.
- **Explicit Non-Goals (Out of Scope)**: Excel `.xlsx` styling, scheduled recurring emails, cross-tenant rollup exports (queued for v0.5).
- **Hard Constraints**: Zero PII in logs; max 2 concurrent exports/tenant; WCAG 2.2 AA status banner.
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Very low (1–3 hours of structured thinking before coding saves weeks of wasted engineering rework!).
- **Maintenance impact**: Treat the PRD as a living record during discovery/build, then mark it `shipped` (with actual measured outcome vs. target) rather than letting stale drafts accumulate.
- **Testing strategy**: Stress-test every PRD via `command.grill-me` (`core/grill-me-policy.md`) *before* implementation approval—challenge vague adjectives ("fast", "intuitive", "scalable") until replaced with testable thresholds!

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Writing a 40-page speculative PRD before talking to users; omitting **Non-Goals** (inviting endless mid-sprint scope creep!); writing vague unmeasurable goals (*"Improve UX"*); stuffing solution-level SQL schemas into the PRD before engineering evaluates feasibility; cutting security/tests/accessibility instead of deferring secondary features when deadlines tighten.
- **Multi-agent guidance**: Freeze the PRD's In-Scope list, Non-Goals, and Hard Constraints before running `command.plan` or dispatching parallel coding agents—instruct `skill.scope-filter` to reject unrequested "bonus features" agents invent outside explicit scope!
- **Compatible approaches**: Pair with [User Stories and Acceptance Criteria](./user-stories-and-acceptance.md), [ADR and RFC](./adr-and-rfc.md), and [Discovery, Feasibility, and Cost-Risk](./discovery-feasibility-and-cost-risk.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: A 1-page Markdown PRD (Problem, Metrics, Must-Have Scope, Explicit Non-Goals, Constraints) reviewed with engineering & design before coding starts.
- **Migration path**: Issue ticket (tiny fix) -> 1-page Lean PRD (standard feature) -> PRD + companion Technical RFC + ADRs (major platform/architecture initiative).
- **Validation checklist**:
  - [ ] Problem statement cites concrete user/operational evidence (not assumed solutions).
  - [ ] Primary success metrics are paired with explicit guardrail/counter metrics.
  - [ ] Explicit **Non-Goals** section draws an unambiguous scope perimeter.
  - [ ] Security, privacy, accessibility, latency, and budget constraints are stated as verifiable bounds.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.svpg.com/inspired-how-to-create-tech-products-customers-love/ | Marty Cagan / SVPG | INSPIRED: How to Create Tech Products Customers Love (2nd ed., Wiley, 2017) | 2026-12-21 | Outcome-driven product specs, empowering teams on problems over rigid output checklists |
| https://basecamp.com/shapeup | Ryan Singer / 37signals | Shape Up: Setting Appetite & Fixed-Time Variable-Scope Shaping (current) | 2026-12-21 | Bounding appetite, explicit no-gos (non-goals), and cutting scope cleanly instead of quality |
| https://books.google.com/books/about/Working_Backwards.html?id=YF6IzQEACAAJ | Colin Bryar & Bill Carr | Working Backwards (St. Martin's, 2021; bibliographic record) | 2026-12-21 | Starting from concrete customer-visible outcomes and clarifying constraints before implementation |
