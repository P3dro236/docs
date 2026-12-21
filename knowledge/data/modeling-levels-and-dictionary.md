---
id: knowledge.data.conceptual-model
title: "Conceptual, Logical, and Physical Data Modeling and Data Dictionaries"
kind: knowledge
domain: data
status: active
version: 0.1.0
aliases: [conceptual-model, logical-model, physical-model, data-dictionary, data-modeling, three-schema, knowledge.data.logical-model, knowledge.data.physical-model, knowledge.data.dictionary]
covers: [knowledge.data.conceptual-model, knowledge.data.logical-model, knowledge.data.physical-model, knowledge.data.dictionary]
tags: [data, conceptual-model, logical-model, physical-model, dictionary, modeling]
depends_on: [core.quality-policy]
related: [knowledge.data.relational, knowledge.data.chen, knowledge.data.migrations]
sources: ["https://www.postgresql.org/docs/current/sql-comment.html", "https://dl.acm.org/doi/10.1145/320434.320440", "https://en.wikipedia.org/wiki/ANSI-SPARC_Architecture"]
updated: 2026-12-21
---

# Conceptual, Logical, and Physical Data Modeling and Data Dictionaries

## Problem, Applicability, and Counterexamples

Prevents premature engine-specific compromises and domain-term ambiguity by separating *what the business concepts mean* (conceptual), *how attributes and invariants relate structurally* (logical), *how a specific database engine stores and indexes them* (physical), and *what every column means operationally* (data dictionary).

**When to use**: Greenfield systems, regulated/multi-tenant schemas, major domain refactors, cross-team data sharing, and any project where AI coding agents must generate migrations and queries without guessing column semantics.

**When to avoid / Counterexamples**:
- Do not produce a 40-page ceremonial three-tier CASE document for a 2-table personal script; for tiny prototypes, a concise logical+physical SQL/DBML file with column comments suffices.
- Never jump straight to ORM model classes without validating entity boundaries and cardinalities first—ORM defaults hide costly physical choices (unindexed foreign keys, unbounded `VARCHAR`, silent cascades).

**Prerequisites**: Domain terminology from stakeholders (`knowledge.product.prd` / `knowledge.architecture.ddd`) and target privacy classification ([Privacy Engineering, GDPR, and LGPD](../security/privacy-lgpd-and-gdpr.md)).

## Mechanism and Worked Example

### Conceptual Data Model
Captures business entities, core relationships, and high-level cardinalities (`Customer 1 -- 0..N Order`, `Order 1 -- 1..N LineItem`, `Product N -- M Category`) **independent of any storage technology**. Omits surrogate keys, join tables, data types, and indexes. Goal: verify shared vocabulary with product/domain owners before writing DDL.

### Logical Data Model
Refines the conceptual model into normalized relations, primary keys, foreign keys, associative/junction tables resolving M:N links, candidate unique keys, nullability, value domains, and business constraints (`status IN (...)`, `amount_cents >= 0`)—still portable across relational engines (PostgreSQL, SQLite, MySQL, SQL Server). Resolves subtype/supertype modeling explicitly (Single Table Inheritance vs. Class Table Inheritance vs. Concrete Table Inheritance).

### Physical Data Model
Maps the logical model to a concrete database engine and hardware/workload profile:
- Exact engine types (`TIMESTAMPTZ` vs. `TEXT` ISO-8601, `BIGINT`/`UUID`, `NUMERIC(19,4)`, `JSONB`), character sets/collations, and storage alignment.
- Concrete indexing strategy ([Indexing Strategies](./indexing.md)), partitioning/sharding keys, `FILLFACTOR`, foreign-key `ON DELETE` actions (`RESTRICT` default vs. `CASCADE`), and controlled denormalization justified by measured query plans.
- Explicit operational metadata: backup RPO/RTO, retention TTLs, and Row-Level Security (RLS) or tenant-isolation columns.

### Data Dictionary and Metadata Contracts
A versioned **Data Dictionary** living in Git (generated or co-located with SQL `COMMENT ON` / DBML `note:` metadata) documents every table and column: canonical name, physical type, nullability, allowed domain/enum, semantic definition, unit of measure (e.g., `total_cents` in minor currency units), PII/sensitivity tier (`public`, `internal`, `pii`, `sensitive_pii`), retention TTL, and authoritative owning module.

### Objective Decision Criteria & File Structure
| Project Scale | Recommended Artifacts |
|---|---|
| Small app (<= 15 tables) | 1 Mermaid/DBML logical diagram + physical SQL migrations + inline `COMMENT ON` / compact `DATA_DICTIONARY.md` |
| Multi-module / regulated system | Conceptual diagram (stakeholder sign-off) + Logical model (3NF) + Engine-specific Physical DDL + Automated Data Dictionary generated from migrations |

```text
docs/data/
  conceptual.mmd          # Stakeholder-facing entities & cardinalities
  schema.dbml             # Logical + physical reviewable source
  data-dictionary.md      # Column semantics, units, PII class, retention TTL
db/migrations/
  0001_initial_schema.sql # Authoritative physical DDL
```

**Worked Example (unexecuted logical-to-physical progression + PostgreSQL dictionary comments):**

```sql
-- Unexecuted example — Physical PostgreSQL 19 DDL with embedded Data Dictionary metadata
CREATE TABLE invoices (
  id UUID PRIMARY KEY,
  tenant_id UUID NOT NULL,
  currency CHAR(3) NOT NULL CHECK (currency ~ '^[A-Z]{3}$'),
  total_cents BIGINT NOT NULL CHECK (total_cents >= 0),
  status TEXT NOT NULL CHECK (status IN ('draft', 'open', 'paid', 'void')),
  issued_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE invoices IS 'Owner: billing module | Retention: 7y statutory fiscal hold';
COMMENT ON COLUMN invoices.total_cents IS 'Unit: minor currency units (integer) | PII: none | Authoritative invoice total';
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low when kept as plain text (Mermaid/DBML + SQL `COMMENT ON`) inside Git; High if maintained in disconnected proprietary GUI tools that drift immediately from production migrations.
- **Performance & scalability**: Separating logical design from physical tuning lets teams add composite indexes, partitioning, or materialized views later without rewriting domain semantics.
- **Testing strategy**: Run a CI check verifying every new table/column in migrations has an updated Data Dictionary entry (including PII classification and retention policy).

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Designing physical tables directly from UI screens (breaks on the second view); storing ambiguous money floats (`DOUBLE PRECISION`) without units; maintaining a wiki data dictionary manually divorced from migrations (guaranteed staleness); mixing unrelated bounded contexts into one shared "God `users` table" with 90 nullable columns.
- **Multi-agent guidance**: Give implementation agents the Data Dictionary and physical schema dump *before* writing queries or migrations—agents frequently invent duplicate columns or wrong units (`dollars` vs. `cents`) when column semantics are undocumented.
- **Compatible approaches**: Pair with [ER Notations and Schema Diagrams](./er-notations-and-schema-diagrams.md) and [Relational Design, Normalization, and Constraints](./relational-normalization-and-constraints.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: One versioned `schema.dbml` + SQL `COMMENT ON` statements in migrations + a Markdown table listing PII fields and retention windows.
- **Migration path**: SQL migrations with comments -> add Mermaid/DBML logical view -> automate Data Dictionary extraction in CI -> enforce PII/owner metadata lint on every schema PR.
- **Validation checklist**:
  - [ ] Conceptual entities and cardinalities match domain language before DDL is written.
  - [ ] Physical types specify explicit precision, time zones (`TIMESTAMPTZ`), and units (`_cents`, `_ms`).
  - [ ] Every table declares an owning module, PII classification, and retention rule in the Data Dictionary.
  - [ ] Diagram and dictionary stay versioned in Git alongside migrations.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.postgresql.org/docs/current/sql-comment.html | PostgreSQL Global Development Group | PostgreSQL 19 Documentation: COMMENT (Nov 2026) | 2026-12-21 | Embedding machine-queryable data dictionary metadata inside physical schemas |
| https://dl.acm.org/doi/10.1145/320434.320440 | Peter Pin-Shan Chen | The Entity-Relationship Model — Toward a Unified View of Data, ACM TODS (1976) | 2026-12-21 | Foundational separation of conceptual entity-relationship modeling from physical storage |
| https://en.wikipedia.org/wiki/ANSI-SPARC_Architecture | ANSI/X3/SPARC Study Group (1975) | Three-Schema Architecture | 2026-12-21 | Conceptual, logical/external, and internal/physical data independence layers |
