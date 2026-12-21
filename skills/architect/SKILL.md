---
id: skill.architect
title: Pragmatic Architecture Selection and ADR Authoring
kind: skill
status: active
version: 0.1.0
owner: role.architect
aliases: [skill-architect, architecture-selection]
tags: [architecture, adr, proportionality, trade-offs, boundaries]
depends_on: [core.constitution, core.approvals, core.grill-me-policy, role.architect, template.adr]
related: [command.architect, workflow.new-project, skill.plan, skill.contract-design, skill.impact-analysis, skill.refactor]
source_ids: [phase-0-spec, SRC-003, SRC-009]
updated: 2026-12-21
---

# Pragmatic Architecture Selection and ADR Authoring

## Trigger and Exclusions

- **Trigger**: Explicit `/architect`, selecting system architecture for a new product, evaluating a material structural shift in an existing system, or documenting an Architecture Decision Record (ADR).
- **Exclusions**:
  - Do NOT force enterprise patterns (Clean Architecture, Hexagonal, DDD, microservices) onto small scripts, lean CRUD apps, or early prototypes without real complexity drivers.
  - Do NOT silently replace an already approved architecture without explicit user approval per [core/approvals.md](../../core/approvals.md).
  - Do NOT write production feature code; produce ranked options, boundary definitions, and ADRs only.

## Read Only These Prerequisites

- [core/constitution.md](../../core/constitution.md)
- [core/approvals.md](../../core/approvals.md)
- [templates/ADR.md](../../templates/ADR.md)
- Existing `.agents/decisions/` (especially prior ADRs and overrides), repository manifests, and module layout

## Inputs and Permissions

- **Required inputs**: Functional requirements, scale/latency/availability dimensions, team/delivery constraints, existing stack/data constraints, and budget/operational limits.
- **Host permissions needed**: `read-only` for repository diagnosis; `workspace-write` to write ADRs under `.agents/decisions/` once decided.

## Ordered Procedure and Decision Points

1. **Diagnose actual complexity and proportionality**:
   - Inspect current stack, module boundaries, data store, and coupling drivers before proposing any pattern.
   - Apply proportionality matching project size:
     - *Small scripts, CLIs, lean CRUDs*: simple feature/resource modules (`routes/controllers -> services -> queries/models`); avoid mirrored pass-through DTOs and artificial domain/application/infra layers.
     - *Medium modular APIs / applications*: clear separation between transport/presentation, pure domain rules, and persistence/external integrations; eliminate circular module dependencies.
     - *Complex / multi-team systems*: explicit domain module boundaries, dependency inversion at external edges, and versioned public contracts.
2. **Generate up to three credible options**:
   - Include a lean baseline option alongside up to two viable alternatives.
   - When evolving an existing system, explicitly include preserving the current architecture with targeted improvements as one option so the user can choose to retain it.
3. **Evaluate each option objectively**: Compare fit to primary workload, operational and maintenance drawbacks, security/data boundaries, dependency footprint, migration effort, and reversibility.
4. **State recommendation separately from neutral trade-offs**: Present the recommended option with concise technical rationale, explicitly noting why rejected alternatives lose for this specific scale and constraint profile.
5. **Define clear layer and dependency rules**:
   - Keep transport/UI layers focused on input validation, auth checks, delegation, and response formatting—never leaking raw SQL or complex business logic.
   - Keep core domain rules deterministic and decoupled from HTTP request/response or UI frameworks where practical.
   - Prohibit circular module dependencies; resolve via shared contract extraction or dependency inversion.
6. **Obtain approval and record ADR**: After explicit user decision (required for new architecture or structural changes), create an ADR from [templates/ADR.md](../../templates/ADR.md) linking any superseded ADR without deleting historical decisions.

## Fallback When Tools Are Unavailable

- **Missing domain reference articles**: If no article in [the knowledge index](../../knowledge/README.md) covers the decision, or its `status` is `partial`, say so and ground the trade-off in official documentation and observed repository constraints.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Comparison matrix of up to 3 viable options (including migration effort and drawbacks), explicit recommendation rationale, defined module/dependency boundaries, and saved ADR tied to user approval.
- **Failure / stagnation behavior**: If architectural options conflict with an existing constraint (such as zero-network policy or budget cap), pause and escalate the constraint conflict to the user before recommending workarounds.

## Local State Updates

- Creates `.agents/decisions/ADR-<NNN>-<slug>.md` and updates `.agents/decisions/index.md` with status (`proposed` -> `accepted` / `superseded`).

## Related Knowledge and Sources

- Policies & Templates: [core/approvals.md](../../core/approvals.md), [templates/ADR.md](../../templates/ADR.md)
- Skills: [skill.contract-design](../contract-design/SKILL.md), [skill.impact-analysis](../impact-analysis/SKILL.md), [skill.plan](../plan/SKILL.md)
- Knowledge to load on demand: Style comparison and fit: [pragmatic-architecture-and-boundaries](../../knowledge/architecture/pragmatic-architecture-and-boundaries.md), [hexagonal-and-onion](../../knowledge/architecture/hexagonal-and-onion.md), [microservices-serverless-and-plugins](../../knowledge/architecture/microservices-serverless-and-plugins.md), [event-driven-and-sagas](../../knowledge/architecture/event-driven-and-sagas.md). Load only what the task needs.
- Provenance: `phase-0-spec` (`GRILL-ME-SPECIFICATION.md`, `SKILLS-INVENTORY.md`) + normalized owned `SRC-003` (`ARCHITECTURE.md` proportionality and boundary rules) and `SRC-009`.
