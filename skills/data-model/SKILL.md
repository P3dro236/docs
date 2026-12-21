---
id: skill.data-model
title: Data Modeling and Integrity Specification
kind: skill
status: active
version: 0.1.0
owner: role.data
aliases: [skill-data-model, entity-integrity-design]
tags: [data, schema, integrity, privacy, retention]
depends_on: [core.security-policy, core.quality-policy, role.data]
related: [skill.architect, skill.contract-design, skill.migration-plan, skill.backup-check, skill.plan]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Data Modeling and Integrity Specification

## Trigger and Exclusions

- **Trigger**: Designing persistent entities for a new product/feature, clarifying ownership/retention/concurrency rules, or auditing schema integrity before implementation or migration.
- **Exclusions**:
  - Do NOT couple domain entities prematurely to a specific ORM before access patterns, consistency needs, and lifecycle rules are clear.
  - Do NOT execute live schema migrations inside this skill; sequence transitions via [skill.migration-plan](../migration-plan/SKILL.md).

## Read Only These Prerequisites

- [core/security-policy.md](../../core/security-policy.md)
- Settled functional requirements, actor/permission matrix, and data lifecycle decisions in `.agents/decisions/`
- Existing schema/models/migrations (if modifying an existing project)

## Inputs and Permissions

- **Required inputs**: Core domain entities, primary read/write workflows, consistency/offline/sync requirements, data sensitivity classes, and retention/deletion obligations.
- **Host permissions needed**: `read-only` to inspect existing schemas; `workspace-write` to record the data model spec under `.agents/plans/` or agreed schema design docs.

## Ordered Procedure and Decision Points

1. **Map entities, identifiers, and ownership**: Define each entity, canonical primary/natural keys, tenant or user ownership boundaries, and cardinality of relationships.
2. **Enforce integrity invariants at the right layer**:
   - Specify uniqueness constraints, foreign keys, non-null guarantees, valid state-machine transitions, check constraints, and optimistic/pessimistic concurrency rules (for example, version counters or conflict-resolution rules for offline/multi-device sync).
   - Never rely solely on client-side validation for invariants that protect money, access control, or relational consistency.
3. **Classify data sensitivity and lifecycle**:
   - Tag PII, credentials, secrets, financial records, and audit logs.
   - Define creation, retention, archival, anonymization, and deletion semantics (including jurisdiction requirements such as LGPD/GDPR right-to-erasure vs. legal audit retention; flag legal uncertainty for qualified review).
4. **Align indexes and queries to real access patterns**: Map critical queries, pagination strategy (cursor vs. offset), N+1 risks, and write amplification without over-indexing speculative queries.
5. **Define evolution and recovery boundaries**: Specify how schema changes evolve safely over time (feeding [skill.migration-plan](../migration-plan/SKILL.md)) and which datasets require verified backup/restore objectives (feeding [skill.backup-check](../backup-check/SKILL.md)).

## Fallback When Tools Are Unavailable

- **No ERD/diagram generator**: Represent entity relationships cleanly with a Mermaid `erDiagram` and structured Markdown integrity tables.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Entity-relationship specification with explicit keys, constraints, ownership/access boundaries, concurrency/sync semantics, data sensitivity & retention rules, and critical access-pattern index mapping.
- **Failure / stagnation behavior**: If conflicting retention/deletion or offline conflict-resolution rules appear, pause modeling of the affected entity and escalate to [skill.grill-me](../grill-me/SKILL.md).

## Local State Updates

- Saves data model artifact under `.agents/plans/` or links it from the active plan revision and ADR index.

## Related Knowledge and Sources

- Policies: [core/security-policy.md](../../core/security-policy.md)
- Skills: [skill.migration-plan](../migration-plan/SKILL.md), [skill.contract-design](../contract-design/SKILL.md), [skill.backup-check](../backup-check/SKILL.md)
- Knowledge to load on demand: Modeling, constraints and engine behavior: [modeling-levels-and-dictionary](../../knowledge/data/modeling-levels-and-dictionary.md), [relational-normalization-and-constraints](../../knowledge/data/relational-normalization-and-constraints.md), [indexing](../../knowledge/data/indexing.md), plus the article for the engine in use from [the knowledge index](../../knowledge/README.md). Load only what the task needs.
- Provenance: `phase-0-spec` (`GRILL-ME-SPECIFICATION.md`, `SECURITY-POLICY.md`, `SKILLS-INVENTORY.md`).
