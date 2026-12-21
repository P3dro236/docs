---
id: template.plan
title: Implementation Plan Template
kind: template
status: active
version: 0.1.0
aliases: [plan-template, delivery-plan-template]
tags: [template, planning, architecture, orchestration, approval]
depends_on: []
related: [core.grill-me-policy, core.orchestration-policy, core.approvals, template.task, template.adr]
updated: 2026-12-21
---

# Implementation Plan Template

Instantiate this file inside a target project (for example, `.agents/plans/plan-rev-1.md`) prior to requesting initial implementation approval. A plan must undergo critic challenge and independent review (or explicit single-session disclosure) before requesting approval.

---

````markdown
# Implementation Plan — <Project or Feature Name>

- **Plan revision**: rev-1
- **Product stage**: <prototype | experiment | MVP | personal | production | enterprise>
- **Budget & cost ceiling**: <zero-cost preferred | stated budget>
- **Consumption profile**: `Economy` | `Balanced` | `Quality` | `Maximum` | `Adaptive`

## Outcome, Audience, and Acceptance Criteria

- **Target audience & actors**: <who uses the system>
- **Supported languages**: <launch locales and future localization notes>
- **Primary user journeys**: <ordered core tasks>
- **Measurable success & acceptance criteria**:
  1. <verifiable outcome 1>
  2. <verifiable outcome 2>

## Scope, Exclusions, Risks, and Proposed Additions

- **In scope**: <explicitly approved deliverables>
- **Explicit exclusions**: <what is intentionally deferred or excluded>
- **Key risks & mitigations**: <risk -> mitigation>
- **Proposed additions (separate user decision required)**: <optional suggestions not yet in backlog>

## Architecture Options and Decisions

- **Options compared (up to 3)**: <summary + link to `.agents/decisions/ADR-NNNN-*.md`>
- **Selected architecture & rationale**: <choice and why>
- **Migration / reversibility cost**: <effort estimate>

## Technical Foundations, Contracts, and Delivery Map

- **Shared foundations & contract versions**: <schemas, APIs, design tokens, version IDs>
- **Integration owner (shared manifests/schemas)**: `<role.*>`

### Hierarchy and Dependency Map

Replace sample nodes and keep diagrams updated whenever ownership changes:

```mermaid
flowchart TD
    TL["Tech Lead"] --> A["Architect"]
    TL --> F["Frontend"]
    TL --> B["Backend"]
    TL --> V["Verifier"]
```

```mermaid
flowchart TD
    T1["T1 • Contract approved"] --> T2["T2 • Frontend active"]
    T1 --> T3["T3 • Backend active"]
    T2 --> T4["T4 • Integration pending"]
    T3 --> T4
    T4 --> T5["T5 • Independent verification"]
```

| Task ID | Owner Role | Predecessors | Exclusive Write Paths | Status |
|---|---|---|---|---|
| T-001 | `<role.architect>` | none | `<paths>` | `pending` |

## Testing, Coverage, Operations, and Recovery

- **Test strategy & critical TDD scope**: <unit / contract / integration / E2E / manual>
- **Coverage target & rationale**: <target + why it fits risk>
- **Operational cost & hosting**: <zero-cost / estimated ongoing cost after credits>
- **Backup, recovery, and rollback plan**: <RPO/RTO or rollback steps>

## Critique and Independent Review

- **Critic review (`role.critic`)**: <assumptions challenged and resolved>
- **Independent plan review**: <reviewer + findings resolved, or explicit single-session self-review disclosure>
- **Unresolved blockers**: <none | list>

## Approval Record

- **Requested approval**: <exact revision and scope statement>
- **Approved revision**: `pending`
- **Approver & date**: <user + YYYY-MM-DD>
- **Evidence**: <verbatim or summarized approval confirmation>
````
