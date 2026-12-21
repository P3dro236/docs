---
id: skill.impact-analysis
title: Consumer and Compatibility Impact Analysis
kind: skill
status: active
version: 0.1.0
owner: role.architect
aliases: [skill-impact-analysis, blast-radius-analysis]
tags: [architecture, compatibility, dependencies, blast-radius, migration]
depends_on: [core.constitution, core.approvals, role.architect]
related: [workflow.migration, workflow.refactoring, skill.migration-plan, skill.refactor, skill.contract-design]
source_ids: [phase-0-spec, SRC-009, SRC-020]
updated: 2026-12-21
---

# Consumer and Compatibility Impact Analysis

## Trigger and Exclusions

- **Trigger**: Before modifying shared interfaces, database schemas, public exports, authentication/permission models, core utilities, or before proposing deletions of code/files/dependencies (`workflow.migration`, `workflow.refactoring`, major feature changes).
- **Exclusions**:
  - Do NOT delete files, exports, or packages directly during impact analysis; dead-code/unused-dependency removal always requires explicit user approval.
  - Do NOT skip dynamic reference checks (string-based routes, reflection, DI containers, CLI scripts, CI pipelines, SQL views/triggers).

## Read Only These Prerequisites

- [core/approvals.md](../../core/approvals.md)
- Target files/symbols/schemas proposed for change and repository build/test/CI configuration

## Inputs and Permissions

- **Required inputs**: Proposed change specification (symbols, endpoints, tables, files, or dependencies affected) and target repository root.
- **Host permissions needed**: Strictly `read-only` (static search, AST/reference inspection, config inspection).

## Ordered Procedure and Decision Points

1. **Map direct dependents**: Search the entire repository (code, tests, scripts, configs, CI, docs, SQL migrations/views) for all direct imports, callers, queries, event subscribers, and configuration references to the target artifact.
2. **Trace transitive and dynamic consumers**:
   - Follow re-exports, barrel files, DI registrations, string-based route/event bindings, serialization contracts, and external API/webhook consumers.
   - Distinguish confirmed in-repo callers from external/published consumers whose usage cannot be observed inside this clone.
3. **Classify compatibility impact**:
   - `non-breaking`: Strictly internal or purely additive with safe defaults.
   - `behavior-sensitive`: Preserves signature but changes ordering, validation, rounding, nullability, error codes, or side effects.
   - `breaking`: Removes/renames public fields/endpoints/columns or invalidates persisted historical data.
4. **Identify protection and approval requirements**:
   - List every uncovered dependent flow needing characterization or contract tests before edits.
   - Flag any proposed removal of apparently unused symbols/files/packages into an explicit "Candidate Unused Items — Approval Required" section rather than recommending silent deletion.
   - Flag any breaking public contract or data-impacting schema change as requiring explicit user approval and [skill.migration-plan](../migration-plan/SKILL.md).
5. **Emit blast-radius matrix**: Deliver an exact table mapping `Target -> Direct/Dynamic Consumers -> Compatibility Class -> Required Tests -> Required Approvals`.

## Fallback When Tools Are Unavailable

- **External consumers unobservable**: Explicitly mark external API/SDK/database consumer reach as `unverified` and treat public contract edits as breaking unless confirmed otherwise by the user.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Complete blast-radius matrix citing exact inspected files/symbols, dynamic-reference check notes, compatibility classification, required characterization tests, and explicit approval triggers.
- **Failure / stagnation behavior**: If dynamic dispatch or external integrations prevent complete certainty, report uncertainty explicitly and apply backward-compatible expand-and-contract transitions instead of assuming zero callers.

## Local State Updates

- Read-only; results are attached to the active plan, migration plan, or refactoring functional inventory in `.agents/`.

## Related Knowledge and Sources

- Policies: [core/approvals.md](../../core/approvals.md)
- Workflows & Skills: [workflows/migration.md](../../workflows/migration.md), [skill.migration-plan](../migration-plan/SKILL.md), [skill.refactor](../refactor/SKILL.md)
- Provenance: `phase-0-spec` (`SKILLS-INVENTORY.md`, `PROJECT-CONSTITUTION.md`) + normalized owned `SRC-009` and `SRC-020` (dynamic reference verification before unused classification).
