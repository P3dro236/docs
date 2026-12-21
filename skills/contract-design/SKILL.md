---
id: skill.contract-design
title: Interface and Schema Contract Design
kind: skill
status: active
version: 0.1.0
owner: role.architect
aliases: [skill-contract-design, contract-freeze]
tags: [architecture, contracts, schemas, apis, parallel-delivery]
depends_on: [core.orchestration-policy, core.quality-policy, role.architect]
related: [workflow.new-feature, workflow.parallel-delivery, skill.architect, skill.task-split, skill.integration, skill.impact-analysis]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Interface and Schema Contract Design

## Trigger and Exclusions

- **Trigger**: Before splitting parallel implementation across specialists (`workflow.parallel-delivery`), before adding or modifying public APIs/events/CLI/component boundaries (`workflow.new-feature`), or whenever two modules exchange structured data.
- **Exclusions**:
  - Do NOT use for private internal helper functions owned entirely by a single module with no external callers.
  - Do NOT silently break existing published contracts; route breaking changes through [skill.impact-analysis](../impact-analysis/SKILL.md) and explicit user approval.

## Read Only These Prerequisites

- [core/orchestration-policy.md](../../core/orchestration-policy.md)
- [core/quality-policy.md](../../core/quality-policy.md)
- Active plan revision, relevant ADRs, and existing public schemas/types/API specifications in the repository

## Inputs and Permissions

- **Required inputs**: Consumer and producer requirements, existing versioned contracts (if any), and acceptance scenarios covering happy paths and failure cases.
- **Host permissions needed**: `read-only` for inspection; `workspace-write` to publish frozen contract definitions and shared fixtures under the agreed contract paths.

## Ordered Procedure and Decision Points

1. **Identify all boundaries requiring a contract**: Enumerate HTTP/RPC endpoints, event payloads, CLI flags/exit codes, database views/schemas, shared TypeScript/Python/JSON schemas, or shared UI component props exchanged across workstreams.
2. **Specify complete contract semantics**: For each boundary, define:
   - Exact version identifier (`v1`, semver, or schema revision)
   - Input and output types, required vs. optional fields, nullability, bounds, and serialization format
   - Explicit error and failure semantics (status codes, error codes, retryability, partial-failure shapes, idempotency keys where relevant)
   - Authorization/trust boundary expectations
3. **Create concrete executable fixtures and examples**: Produce realistic valid, invalid, empty, boundary, and error fixtures that both producers and consumers test against identically.
4. **Verify backward compatibility**: For existing systems, check whether additive/optional evolution preserves current consumers; if a breaking change is unavoidable, document the version bump and migration path and obtain explicit user approval before freezing.
5. **Freeze the contract and assign single change ownership**: Record the frozen contract revision in `.agents/` and designate a single owner (typically integration or architect) allowed to amend it. If a mid-flight contract change becomes necessary, pause dependent tasks, publish the revised contract + updated fixtures, and resume.

## Fallback When Tools Are Unavailable

- **No schema validator tooling (OpenAPI/JSON Schema/Protobuf)**: Write typed interface examples and explicit Markdown contract tables + golden JSON/text fixtures checked by unit/contract tests.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Versioned contract specification, concrete valid + error fixtures, compatibility check against existing consumers, and designated single contract owner recorded before parallel dispatch begins.
- **Failure / stagnation behavior**: Block parallel implementation dispatch if producers and consumers still hold conflicting assumptions about field names, nullability, or error codes.

## Local State Updates

- Records frozen contract path and version in `.agents/state.md` and relevant task cards.

## Related Knowledge and Sources

- Policies: [core/orchestration-policy.md](../../core/orchestration-policy.md)
- Workflows & Skills: [workflows/parallel-delivery.md](../../workflows/parallel-delivery.md), [skill.impact-analysis](../impact-analysis/SKILL.md), [skill.integration](../integration/SKILL.md)
- Knowledge to load on demand: Protocol-specific contracts: [rest-and-openapi](../../knowledge/backend/rest-and-openapi.md), [graphql](../../knowledge/backend/graphql.md), [rpc-grpc-and-ipc](../../knowledge/backend/rpc-grpc-and-ipc.md), [error-contracts-validation-and-pagination](../../knowledge/backend/error-contracts-validation-and-pagination.md). Load only what the task needs.
- Provenance: `phase-0-spec` (`MULTI-AGENT-ORCHESTRATION.md`, `SKILLS-INVENTORY.md`).
