---
id: knowledge.data.chen
title: "ER Modeling Notations and Diagram-as-Code: Chen, Crow's Foot, UML, Mermaid, and DBML"
kind: knowledge
domain: data
status: active
version: 0.1.0
aliases: [chen, crows-foot, erd, uml-data, mermaid-er, dbml, schema-diagrams, knowledge.data.crow-foot, knowledge.data.uml, knowledge.data.mermaid, knowledge.data.dbml]
covers: [knowledge.data.chen, knowledge.data.crow-foot, knowledge.data.uml, knowledge.data.mermaid, knowledge.data.dbml]
tags: [data, chen, crow-foot, uml, mermaid, dbml, diagrams]
depends_on: [knowledge.data.conceptual-model]
related: [knowledge.data.relational, knowledge.data.migrations]
sources: ["https://dl.acm.org/doi/10.1145/320434.320440", "https://www.omg.org/spec/UML/2.5.1/", "https://mermaid.js.org/syntax/entityRelationshipDiagram.html", "https://dbml.dbdiagram.io/docs/"]
updated: 2026-12-21
---

# ER Modeling Notations and Diagram-as-Code: Chen, Crow's Foot, UML, Mermaid, and DBML

## Problem, Applicability, and Counterexamples

Selects the right visual and text-based schema notation for each audience—academic/conceptual discovery, relational database engineering, OOP domain alignment, and Git-reviewable documentation—avoiding unreadable binary diagrams that go stale after week one.

**When to use**: Design reviews, RFCs, onboarding documentation, database architecture audits, and agent-assisted schema evolution.

**When to avoid / Counterexamples**:
- Do not render 150 tables onto a single monolithic ER diagram; split diagrams by bounded context (8–20 tables per view) so relationships remain readable.
- Never store binary-only `.png`/`.drawio` screenshots without their text source in Git—diffs become unreviewable and drift silently.

## Mechanism and Worked Example

### Chen Entity-Relationship Notation
Introduced by Peter Chen (1976): represents **Entities** as rectangles (double rectangle for weak entities), **Relationships** as diamonds (carrying relationship attributes and M:N semantics directly), and **Attributes** as ovals (underlined for keys, dashed for derived). Best suited for **conceptual modeling**, early stakeholder workshops, and academic/formal ER specifications; becomes visually cluttered above ~10 entities or at physical column level.

### Crow's Foot (Information Engineering) Notation
The dominant notation for **logical and physical relational databases**: tables appear as boxes listing PK/FK columns while line endings encode both **minimum** (optional `O` vs. mandatory `|`) and **maximum** (one `|` vs. many `<` crow's foot) cardinality cleanly (`||--o{` = one-to-zero-or-many). Compact, immediately legible to SQL engineers, and supported directly by Mermaid and DBML renderers.

### UML Class Diagrams for Data & Domain Modeling
Uses standardized OMG **UML 2.5.1** class boxes (name, attributes, optional operations) with numeric multiplicity (`1`, `0..1`, `0..*`, `1..*`), association, aggregation, composition (filled diamond = lifecycle ownership), and generalization (inheritance triangles). Best when aligning **rich domain models** (`knowledge.architecture.ddd`) with persistence mappings—requires explicit physical translation because UML inheritance and M:N associations do not map 1:1 to SQL tables without strategy selection.

### Mermaid `erDiagram` (Docs-as-Code)
Plain-text Crow's Foot ER diagrams rendered natively in GitHub, GitLab, Obsidian, and Markdown viewers. Ideal for **inline RFCs, ADRs, and repository `README.md` docs** where zero build toolchain is desired. Limitation: Mermaid focuses on visualization rather than full physical DDL generation (partial indexes, triggers, check expressions).

### DBML (Database Markup Language)
Open-source, database-agnostic DSL (`dbml.dbdiagram.io`) purpose-built to define full logical/physical schemas (`Table`, `Enum`, `Ref`, composite `indexes`, `check` constraints, `TablePartial` reuse, `note:` dictionary comments, and `Records` sample data). Compiles cleanly to/from SQL DDL (`dbml2sql` / `sql2dbml`) and renders interactive Crow's Foot ERDs—ideal as a Git-versioned schema design source.

### Objective Selection Matrix
| Need / Audience | Best Notation | Why |
|---|---|---|
| Early conceptual discovery / academic MER | **Chen** | Highlights relationship semantics & weak entities without SQL noise |
| Inline PR/RFC/Markdown ER docs (zero tooling) | **Mermaid `erDiagram`** | Native Crow's Foot rendering in Git platforms & Markdown |
| Reviewable logical+physical schema design + DDL export | **DBML** | Full column types, checks, composite indexes, notes, and SQL round-tripping |
| Object-oriented / DDD aggregate + lifecycle modeling | **UML Class Diagram** | Composition, value objects, and subtype hierarchies |

**Worked Example (unexecuted Mermaid `erDiagram` + equivalent DBML snippet):**

```mermaid
%% Unexecuted example — Mermaid Crow's Foot ER diagram
erDiagram
  TENANT ||--o{ INVOICE : issues
  INVOICE ||--|{ INVOICE_LINE : contains
  INVOICE {
    uuid id PK
    uuid tenant_id FK
    bigint total_cents
    text status
  }
```

```dbml
// Unexecuted example — DBML logical/physical schema with check & composite index
Table invoices {
  id uuid [pk]
  tenant_id uuid [not null, ref: > tenants.id]
  total_cents bigint [not null, check: `total_cents >= 0`]
  status text [not null]
  created_at timestamptz [not null, default: `now()`]
  indexes {
    (tenant_id, created_at) [name: 'idx_invoices_tenant_created']
  }
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Near-zero for Mermaid (plain Markdown); Low for DBML (`@dbml/cli` in CI).
- **Maintenance impact**: To prevent diagram rot, either generate DBML/Mermaid automatically from authoritative SQL migrations (`sql2dbml` / `tbls`) or require updating the text diagram in the same PR as every migration.
- **Testing strategy**: Validate DBML syntax (`dbml2sql`) and Mermaid syntax (`mmdc` / Markdown linter) in CI so malformed diagrams never land on `staging`.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Using Chen notation to diagram 60 physical tables (unreadable spiderweb); keeping un-versioned Lucidchart/PNG exports that diverge from production DDL; confusing optionality (`0..1` vs. `1..1`) on Crow's Foot lines leading to wrong `NOT NULL` constraints.
- **Multi-agent guidance**: Prefer Mermaid `erDiagram` or DBML when asking agents to propose or review schemas—agents read and diff plain-text schema DSLs with far higher precision than visual images.
- **Compatible approaches**: Pair with [Conceptual, Logical, and Physical Data Modeling](./modeling-levels-and-dictionary.md) and [Migrations and Seeds](./migrations-and-seeds.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Mermaid `erDiagram` embedded in architecture docs + authoritative SQL DDL migrations.
- **Migration path**: Inline Mermaid for small schemas -> DBML for rich multi-table physical reviews + SQL generation -> automated schema-doc extraction (`tbls`) from live test DB in CI.
- **Validation checklist**:
  - [ ] Diagram sources live as plain text in Git (no orphaned binary-only diagrams).
  - [ ] Optionality (`0..` vs. `1..`) matches `NULL` / `NOT NULL` constraints accurately.
  - [ ] Large schemas are partitioned into focused bounded-context views (<= 20 tables per diagram).

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://dl.acm.org/doi/10.1145/320434.320440 | Peter Pin-Shan Chen | The Entity-Relationship Model, ACM TODS (1976) | 2026-12-21 | Original Chen ER notation (entities, relationships, attributes, weak entities) |
| https://www.omg.org/spec/UML/2.5.1/ | Object Management Group (OMG) | Unified Modeling Language (UML) Specification v2.5.1 | 2026-12-21 | Standardized class diagram multiplicities, composition, and generalization |
| https://mermaid.js.org/syntax/entityRelationshipDiagram.html | Mermaid.js Maintainers | Mermaid Entity Relationship Diagram Syntax (current) | 2026-12-21 | Crow's Foot text notation for Markdown/Git docs-as-code |
| https://dbml.dbdiagram.io/docs/ | Holistics / DBML | DBML Core Database Markup Specification (current) | 2026-12-21 | Table, Ref, Enum, Check, Index, TablePartial, and Records schema syntax |
