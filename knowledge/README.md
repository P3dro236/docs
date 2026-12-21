---
id: area.knowledge
title: Knowledge Reference Library
kind: area
status: active
version: 0.1.0
aliases: [knowledge, knowledge-base, reference-library]
tags: [area, knowledge, reference, engineering, architecture, security, quality, operations, ai, collaboration]
depends_on: [core.context-engineering, template.knowledge]
related:
  - root.readme
  - knowledge.engineering.kiss
  - knowledge.engineering.solid
  - knowledge.engineering.refactoring
  - knowledge.architecture.layered
  - knowledge.security.owasp-top-10
  - knowledge.quality.code-review
  - knowledge.quality.regression
  - knowledge.quality.debt
  - knowledge.operations.git
  - knowledge.ai.prompting
  - knowledge.collaboration.handoff
updated: 2026-12-21
---

# Knowledge Reference Library

`knowledge/` holds canonical, domain-organized technical reference articles loaded on demand by skills, roles, and workflows. Closely related coverage topics may share a single substantive article with explicit section anchors, declared `covers` canonical IDs, and unique search aliases ([templates/KNOWLEDGE.md](../templates/KNOWLEDGE.md)).

## Editorial Integrity and Phase 1 Curation Boundary

Every article in `knowledge/` follows strict provenance and anti-fabrication discipline:

- **Phase 1 curated articles** are normalized exclusively from verified, user-owned local engineering standards, translated into idiomatic English, sanitized of local machine paths and personal details, and harmonized with [core/](../core/README.md) policies.
- **Honest `partial` status**: Phase 1 articles that preserve strong owned operational guidance but still require external versioned primary specifications, formal cost models, or empirical benchmarks are marked `status: partial` with an explicit `## Phase 2 Research Gaps` section.
- **No fabricated placeholders**: Topics without an owned local source (or where third-party redistribution rights are unverified) are intentionally **not** created as empty stubs in Phase 1. They remain honestly uncreated (`missing`) and tracked for Phase 2 research and primary-source verification.

## Phase 1 Canonical Articles Index

The following **11 canonical articles** cover **32 baseline `knowledge.*` topics** across **7 domains** in Phase 1:

| Domain | Article | Canonical ID | Covered Baseline IDs | Status | Normalized Sources |
|---|---|---|---|---|---|
| `engineering` | [clean-code-principles.md](engineering/clean-code-principles.md) | `knowledge.engineering.kiss` | `kiss`, `dry`, `yagni`, `complexity`, `anti-patterns` | `partial` | `SRC-001`, `SRC-006` |
| `engineering` | [solid-and-modular-design.md](engineering/solid-and-modular-design.md) | `knowledge.engineering.solid` | `solid`, `soc`, `cohesion`, `coupling`, `composition`, `dependency-inversion` | `partial` | `SRC-002`, `SRC-006`, `SRC-021` |
| `engineering` | [refactoring.md](engineering/refactoring.md) | `knowledge.engineering.refactoring` | `refactoring` | `partial` | `SRC-004`, `SRC-018`, `SRC-023`, `SRC-037`, `SRC-038` |
| `architecture` | [pragmatic-architecture-and-boundaries.md](architecture/pragmatic-architecture-and-boundaries.md) | `knowledge.architecture.layered` | `monolith`, `modular-monolith`, `layered`, `feature-based`, `clean` | `partial` | `SRC-003`, `SRC-021` |
| `security` | [appsec-audit-vectors.md](security/appsec-audit-vectors.md) | `knowledge.security.owasp-top-10` | `owasp-top-10`, `asvs`, `api-security` | `partial` | `SRC-013`, `SRC-033` |
| `quality` | [code-review.md](quality/code-review.md) | `knowledge.quality.code-review` | `code-review` | `partial` | `SRC-012`, `SRC-025`, `SRC-032`, `SRC-033`, `SRC-034` |
| `quality` | [regression-and-characterization-testing.md](quality/regression-and-characterization-testing.md) | `knowledge.quality.regression` | `regression`, `unit`, `integration` | `partial` | `SRC-016`, `SRC-022`, `SRC-024`, `SRC-038` |
| `quality` | [technical-debt-diagnosis.md](quality/technical-debt-diagnosis.md) | `knowledge.quality.debt` | `debt` | `partial` | `SRC-021`, `SRC-038` |
| `operations` | [git-workflow-and-worktrees.md](operations/git-workflow-and-worktrees.md) | `knowledge.operations.git` | `git`, `conventional-commits`, `worktrees` | `partial` | `SRC-006`, `SRC-008` |
| `ai` | [prompting.md](ai/prompting.md) | `knowledge.ai.prompting` | `prompting` | `partial` | `SRC-100` |
| `collaboration` | [multi-agent-handoff-and-isolation.md](collaboration/multi-agent-handoff-and-isolation.md) | `knowledge.collaboration.handoff` | `delegation`, `isolation`, `handoff` | `partial` | `SRC-005`, `SRC-008`, `SRC-037` |

## Knowledge Domain Directory Map (17 Domains)

All 17 reference domains defined for the `docs` library are listed below with their editorial scope and Phase 1 curation state. Uncreated domain directories and remaining topics are intentionally deferred to Phase 2 research:

| Subdirectory | Editorial Scope | Phase 1 Status |
|---|---|---|
| `engineering/` | Choose principles by the cost of change | **3 partial articles** (12 topics backed; remaining 9 topics queued for Phase 2) |
| `architecture/` | Compare fit, failure modes, cost, and migration | **1 partial article** (5 topics backed; remaining 25 topics queued for Phase 2) |
| `languages/` | Version, idioms, typing, tooling, and maintainable examples | Deferred to Phase 2 research (0 owned local standards normalized) |
| `frontend/` | Select rendering, components, and state boundaries | Deferred to Phase 2 research (third-party local skills kept reference-only) |
| `ux/` | Map task evidence to interaction choices | Deferred to Phase 2 research (third-party local skills kept reference-only) |
| `design/` | Define identity, tokens, examples, and anti-patterns | Deferred to Phase 2 research (third-party local skills kept reference-only) |
| `styles/` | Show when each visual direction helps or hinders | Deferred to Phase 2 research (0 owned local standards normalized) |
| `products/` | Match density and navigation to product tasks | Deferred to Phase 2 research (project-private notes excluded) |
| `backend/` | Decide whether a service is needed and specify contracts | Deferred to Phase 2 research (0 owned local standards normalized) |
| `data/` | Choose persistence, model entities, and plan recovery | Deferred to Phase 2 research (project-private runbooks kept reference-only) |
| `platforms/` | Document platform constraints and validation | Deferred to Phase 2 research (uncertain-rights/private notes excluded) |
| `security/` | Specify defensive requirements and evidence | **1 partial article** (3 topics backed; remaining 39 topics queued for Phase 2) |
| `quality/` | Map checks to risks and verify outcomes | **3 partial articles** (5 topics backed; remaining 13 topics queued for Phase 2) |
| `operations/` | Estimate cost, deploy safely, and recover | **1 partial article** (3 topics backed; remaining 27 topics queued for Phase 2) |
| `ai/` | Justify inference, portability, fallback, and cost | **1 partial article** (1 topic backed; remaining 23 topics queued for Phase 2) |
| `collaboration/` | Reduce coordination overhead and preserve context | **1 partial article** (3 topics backed; remaining 8 topics queued for Phase 2) |
| `product/` | Define outcomes and constraints for launch | Deferred to Phase 2 research (0 owned local standards normalized) |

## Authoring New Articles

Use [templates/KNOWLEDGE.md](../templates/KNOWLEDGE.md) for every new or upgraded article. Before graduating any article from `partial` to `active`, verify all six template sections against current, versioned primary documentation and resolve every item listed under `## Phase 2 Research Gaps`.
