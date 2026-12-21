---
id: knowledge.product.adr
title: "Architecture Decision Records (MADR 4.0) and Technical RFCs"
kind: knowledge
domain: product
status: active
version: 0.1.0
aliases: [adr, madr, madr-4, architecture-decision-record, rfc, design-doc, technical-proposal, knowledge.product.rfc]
covers: [knowledge.product.adr, knowledge.product.rfc]
tags: [product, adr, rfc, architecture, governance, documentation]
depends_on: [core.approvals]
related: [knowledge.product.prd, knowledge.product.discovery, knowledge.collaboration.conflict-resolution]
sources: ["https://adr.github.io/madr/", "https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions", "https://www.industrialempathy.com/posts/design-docs-at-google/"]
updated: 2026-12-21
---

# Architecture Decision Records (MADR 4.0) and Technical RFCs

## Problem, Applicability, and Counterexamples

Preserves *why* consequential technical decisions were made (and which alternatives were rejected!) directly inside Git—preventing future engineers and AI agents from repeating past mistakes, re-litigating settled debates, or building divergent incompatible subsystems.

**When to use**:
- **RFC (Before deciding)**: Collaborative design proposals for cross-cutting changes, new APIs/schemas, security boundaries, or multi-team migrations requiring asynchronous peer feedback before approval.
- **ADR (Recording the decision)**: Every architecturally significant, hard-to-reverse decision (database choice, auth model, rendering architecture, queue/sync topology, major dependency adoption) logged permanently in `docs/decisions/`.

**When to avoid / Counterexamples**:
- Do not write a 5-page RFC/ADR for routine local refactors, trivial helper libraries, or easily reversible single-file choices—over-documenting trivialities causes review fatigue and makes engineers ignore real ADRs!

## Mechanism and Worked Example

### Architecture Decision Records (MADR 4.0): Immutable Context and Trade-Off Memory
**Verified standard baseline (Dec 2026)**: **MADR `4.0.0`** (released September 17, 2024; current stable standard at `adr.github.io/madr/`, expanding Michael Nygard's 2011 ADR format with minimal/bare variants):
- **Storage & Naming**: Commit numbered Markdown files in **`docs/decisions/0001-use-postgresql-for-primary-oltp.md`** (imperative problem-solution title: *"Use X for Y"*).
- **MADR 4.0 Core Structure**:
  1. **YAML Frontmatter**: `status` (`proposed` | `accepted` | `rejected` | `deprecated` | `superseded by ADR-XXXX`), `date`, `decision-makers`, `consulted`, `informed` (explicit RACI clarity!).
  2. **Context and Problem Statement**: Exact technical/business tension and constraints at decision time.
  3. **Decision Drivers**: Ranked criteria the winning option must satisfy (latency, team skills, TCO, compliance).
  4. **Considered Options**: Explicit list of **all viable alternatives evaluated** (the single most valuable addition over Nygard—answers *"Why didn't we use MongoDB/Redis here?"* two years later!).
  5. **Decision Outcome & Consequences**: Chosen option, explicit positive *and* negative consequences (honest trade-offs!), and **Confirmation** (how compliance will be verified—CI fitness test, code review rule, or benchmark!).
- **Immutability Convention**: Once an ADR is `accepted`, treat its historical record as **immutable**—when circumstances change later, write a new `ADR-0014` and update `ADR-0003`'s status to `superseded by ADR-0014` so institutional memory stays intact!

### Technical Requests for Comments (RFCs): Collaborative Design Review Before Code
An **RFC** (or Engineering Design Doc) is the **collaborative pre-build blueprint** reviewed via Pull Request *before* implementation starts:
- **Canonical Lean RFC Sections**:
  1. **Summary & Links** (linked PRD + Goals / Explicit Non-Goals).
  2. **Current State & Proposed Architecture** (concise Mermaid diagram + exact API/schema/event contracts).
  3. **Alternatives Considered & Trade-Offs** (at least 2 real alternatives + "do nothing").
  4. **Security, Privacy & Trust Boundaries** (concise STRIDE table per [Threat Modeling](../security/threat-modeling-and-secure-design.md)).
  5. **Operations, Migration, Cost & Rollback Plan** (Expand-Contract DDL, SLO metrics, monthly cost delta, concrete rollback steps!).
  6. **Phased Implementation & Test Plan** (maps cleanly to Wave 0 / Wave 1 task DAG).
- **RFC Lifecycle**: `Draft` -> `In Review` (explicit review deadline, e.g., 2–5 business days, named reviewers across arch/security/ops) -> `Approved` (extract any lasting architectural choices into crisp ADRs!) or `Withdrawn/Rejected` (keep in Git so future teams don't re-propose dead ends!).

**Worked Example (unexecuted MADR 4.0 Minimal ADR in Markdown):**

```markdown
<!-- Unexecuted example — docs/decisions/0004-use-postgres-skip-locked-for-job-queue.md (MADR 4.0) -->
---
status: "accepted"
date: 2026-12-21
decision-makers: [tech-lead, backend-owner]
consulted: [security-architect]
informed: [frontend-owner]
---

# Use PostgreSQL `FOR UPDATE SKIP LOCKED` for Background Job Queues

## Context and Problem Statement
Async CSV exports and webhook processing need durable at-least-once job execution (< 100 jobs/sec projected over 18 months) without adding a separate broker cluster.

## Decision Drivers
* Zero additional stateful infrastructure to patch/monitor
* Atomic job enqueue inside existing PostgreSQL ACID transactions (no dual-write)

## Considered Options
* PostgreSQL `FOR UPDATE SKIP LOCKED` job table (e.g., River / pg-boss)
* Managed AWS SQS + Transactional Outbox relay
* Self-hosted RabbitMQ cluster

## Decision Outcome
Chosen option: **PostgreSQL `FOR UPDATE SKIP LOCKED`**, because it eliminates dual-writes and separate broker ops at projected throughput (< 500 jobs/sec).

### Consequences
* Good, because job creation commits atomically with domain writes and shares existing WAL PITR backups.
* Bad, because heavy job payloads can add primary DB IOPS; revisit if sustained load exceeds 500 jobs/sec.

### Confirmation
Verified by integration tests asserting atomic rollback on failed domain TX and concurrent worker non-duplication.
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Very low (1–2 hours to write an RFC/ADR in Markdown inside Git using `templates/ADR.md`); pays massive dividends during onboarding, incident postmortems, and multi-agent context recovery!
- **Maintenance impact**: Keep ADRs short (1–2 pages) and immutable; link active ADRs from module READMEs so agents and humans actually discover them.
- **Testing strategy**: Link every ADR's **Confirmation** clause directly to an automated CI fitness test, linter rule, or integration check whenever feasible.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Writing ADRs *without* recording **Considered Options** or **Negative Consequences** (reads like post-hoc propaganda instead of engineering analysis!); silently overwriting historical `accepted` ADRs instead of superseding them; turning RFCs into 25-page bureaucratic novels that stall delivery for weeks; storing RFCs/ADRs in disconnected private Google Docs/Notion pages inaccessible to Git history and coding agents; failing to close RFC reviews with a clear decision owner and deadline.
- **Multi-agent guidance**: Always instruct agents to read `docs/decisions/` before proposing architectural changes—prevents agents from randomly switching libraries or contradicting settled decisions! Record resolved multi-agent arbitration outcomes (`role.arbiter`) as ADRs.
- **Compatible approaches**: Pair with [PRD and Scope](./prd-and-scope.md), [Threat Modeling](../security/threat-modeling-and-secure-design.md), and [Conflict Resolution](../collaboration/conflict-resolution-and-escalation.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Keep `docs/decisions/` using **MADR 4.0 Minimal** for every One-Way Door choice, plus a 1–2 page PR-reviewed Markdown RFC for cross-cutting features.
- **Migration path**: Lightweight MADR 4.0 ADRs in Git -> add PR-reviewed RFCs for multi-module/security/migration changes -> automate ADR index generation and CI fitness confirmations.
- **Validation checklist**:
  - [ ] Every One-Way Door technical choice has a numbered Git-versioned ADR (`MADR 4.0`) listing Context, Drivers, Considered Options, Consequences, and Confirmation.
  - [ ] Accepted ADRs stay immutable (later pivots create a new ADR marking the old one `superseded`).
  - [ ] Cross-cutting RFCs include security trust boundaries, cost impact, migration/rollback plan, and an explicit review deadline.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://adr.github.io/madr/ | MADR Community (Oliver Kopp, Olaf Zimmermann et al.) | Markdown Architectural Decision Records (MADR 4.0.0, Sept 17, 2024) | 2026-12-21 | Canonical MADR 4.0 structure, YAML frontmatter RACI fields, Considered Options, and Confirmation section |
| https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions | Michael Nygard | Documenting Architecture Decisions (2011, foundational reference) | 2026-12-21 | Original immutable numbered ADR practice stored alongside source code in Git |
| https://www.industrialempathy.com/posts/design-docs-at-google/ | Malte Ubl | Design Docs at Google (2020, enduring engineering reference) | 2026-12-21 | Concise collaborative RFC/design-doc structure emphasizing trade-offs, security, and pre-code review |
