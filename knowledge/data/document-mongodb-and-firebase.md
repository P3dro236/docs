---
id: knowledge.data.document
title: "Document Databases: Aggregate Modeling, MongoDB 9.0, and Firebase Firestore"
kind: knowledge
domain: data
status: active
version: 0.1.0
aliases: [document-db, nosql, mongodb, firebase, firestore, bson, knowledge.data.mongodb, knowledge.data.firebase]
covers: [knowledge.data.document, knowledge.data.mongodb, knowledge.data.firebase]
tags: [data, document, mongodb, firebase, nosql]
depends_on: [knowledge.data.relational]
related: [knowledge.data.postgres, knowledge.security.authorization]
sources: ["https://www.mongodb.com/resources/products/mongodb-version-history", "https://www.mongodb.com/docs/manual/core/schema-validation/", "https://docs.cloud.google.com/firestore/mongodb-compatibility/docs/release-notes", "https://firebase.google.com/docs/rules"]
updated: 2026-12-21
---

# Document Databases: Aggregate Modeling, MongoDB 9.0, and Firebase Firestore

## Problem, Applicability, and Counterexamples

Stores self-contained hierarchical aggregates (product catalogs with heterogeneous specs, CMS pages, form definitions, user-configured JSON documents) with high locality and schema evolution flexibility—while preventing the classic NoSQL trap of modeling relational many-to-many graphs inside documents.

**When to use**: Document-centric aggregates almost always read and written as one self-contained unit, polymorphic catalog items, or mobile/web apps leveraging Firestore's built-in offline realtime listeners.

**When to avoid / Counterexamples**:
- Strongly relational domains with heavy ad-hoc joins, many-to-many graphs, complex reporting aggregations, and strict multi-table foreign keys—choose [PostgreSQL](./postgres.md) (which also provides `JSONB` + GIN for hybrid semi-structured columns inside a relational schema!).
- Never assume "schemaless" means "zero schema discipline"—implicit schemas in application code rot faster than explicit database schemas.

## Mechanism and Worked Example

### Document Data Model: Embedding vs. Referencing
Design document schemas around **known read/write access patterns** rather than abstract normalization:
- **Embed** sub-documents when the relationship is 1:1 or **bounded** 1:few (e.g., <= 50–100 order line items or addresses), child data is owned exclusively by the parent, and parent+children are always loaded together.
- **Reference** (store IDs in separate collections) when the child array is **unbounded** (comments, audit events, followers—unbounded arrays hit document size limits like 16 MiB in MongoDB and 1 MiB in Firestore Standard and cause massive document rewrites!), when child records are shared across many parents, or when child updates happen far more frequently than parent reads.
- **Schema versioning**: Include an explicit `schemaVersion: 1` integer in every document so readers can upcast legacy documents lazily during rolling upgrades.

### MongoDB (9.0) Engineering and Schema Governance
**Verified release baseline**: **MongoDB 9.0** (GA September 29, 2026; follows 8.0 and 7.0 LTS lines; note SSPL license for self-hosted Server vs. managed Atlas).
- **Enforce `$jsonSchema` validation** at the collection level (`validationLevel: "strict"`, `validationAction: "error"`) so corrupt documents cannot slip past scripts or stale workers.
- **Indexing & ESR rule**: Follow **Equality -> Sort -> Range** for compound indexes (identical principle to SQL B-trees); verify every production query with `.explain("executionStats")` confirming `IXSCAN` (zero unintended `COLLSCAN`) and low `totalDocsExamined / nReturned`.
- **Transactions**: MongoDB supports multi-document ACID transactions on replica sets/sharded clusters, but they carry higher overhead than single-document atomic writes—model aggregates so ~90% of writes stay atomic within a single document.

### Firebase Firestore (Standard Realtime & Enterprise MongoDB-Compat)
Firestore now spans **two distinct editions** (verified Dec 2026):
1. **Firestore Standard Edition**: Serverless hierarchical collections/documents (1 MiB max doc size, ~1 write/sec sustained hot-document ceiling), native **offline-first mobile/web SDKs** with realtime snapshot listeners, and declarative server-enforced **Firebase Security Rules** (`firestore.rules`). Billed per document read/write/delete—watch out for accidental listener fan-out or full-collection scans causing runaway bills!
2. **Firestore Enterprise Edition (with MongoDB compatibility — GA Aug 26, 2025; dual Firestore + MongoDB API support Dec 14, 2026)**: Supports standard MongoDB wire protocol/drivers, up to **16 MiB** document size, richer aggregation pipelines (`$facet`, `$unionWith`, text/geospatial search), and serverless scaling on Google Cloud.
- **Security invariant**: Never deploy Firestore in open test mode (`allow read, write: if true;`); write least-privilege Security Rules (or backend-only Admin SDK access) and verify rules with the local Firebase Emulator Suite in CI!

**Worked Example (unexecuted MongoDB `$jsonSchema` validator + Firestore Security Rule):**

```javascript
// Unexecuted example — MongoDB 9.0 collection-level $jsonSchema governance
db.createCollection("catalog_items", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["tenantId", "sku", "schemaVersion", "priceCents"],
      additionalProperties: false,
      properties: {
        _id: { bsonType: "objectId" },
        tenantId: { bsonType: "string" },
        sku: { bsonType: "string", minLength: 1 },
        schemaVersion: { bsonType: "int", minimum: 1 },
        priceCents: { bsonType: ["int", "long"], minimum: 0 }, // drivers send 4900 as int32, so "long" alone rejects it
        specs: { bsonType: "object" }
      }
    }
  }
});
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low initial setup for managed Atlas / Firestore; Medium–High long-term cost if relational queries emerge later (application-side joins, manual fan-out updates on denormalized embedded copies).
- **Performance & scalability**: Single-document reads are ultra-fast and shard horizontally cleanly on well-chosen shard keys (`tenantId + entityId`); monitor Firestore read counts closely because chatty realtime listeners multiply billing linearly with connected clients.
- **Testing strategy**: Run collection `$jsonSchema` negative tests and `.explain("executionStats")` index checks in CI; test every Firestore Security Rule (allow + deny cross-tenant cases) against the Firebase Emulator.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Growing unbounded arrays inside a single document (`comments[]`, `logs[]`); skipping `$jsonSchema` validation ("anything goes" JSON entropy); querying unindexed fields (`COLLSCAN`) in production; updating a hot counter document > 1/sec in Firestore Standard (use distributed counters or aggregation queries); leaving Firestore Security Rules permissive; choosing MongoDB solely to avoid writing SQL migrations (PostgreSQL `JSONB` often solves polymorphic fields without sacrificing relational integrity).
- **Multi-agent guidance**: When an agent proposes MongoDB or Firestore, require explicit justification over PostgreSQL + `JSONB`, an explicit `schemaVersion` field, bounded array proofs, and verified security rules / `$jsonSchema` validators.
- **Compatible approaches**: Pair with [Authorization and Access Control](../security/authorization-and-access-control.md) and [Relational Design and Constraints](./relational-normalization-and-constraints.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: PostgreSQL 19 with relational core tables + `JSONB` (GIN-indexed) for polymorphic attributes—gives 90% of document flexibility without adding a second database engine.
- **Migration path**: Postgres `JSONB` -> dedicated MongoDB 9.0 or Firestore Enterprise when pure document aggregate throughput, sharding, or native Firestore realtime mobile offline sync is a primary product driver.
- **Validation checklist**:
  - [ ] Document schema enforces bounded arrays (no unbounded child arrays inside documents).
  - [ ] Collection-level `$jsonSchema` (MongoDB) or strict Security Rules + server validation (Firestore) are active.
  - [ ] Every document carries `schemaVersion` for safe rolling evolution.
  - [ ] Production queries verified indexed (`IXSCAN` / composite indexes defined in Git) with read-cost bounds.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.mongodb.com/resources/products/mongodb-version-history | MongoDB Inc. | MongoDB Release History — MongoDB 9.0 (GA Sept 29, 2026) | 2026-12-21 | Current MongoDB 9.0 major release and document database architecture |
| https://www.mongodb.com/docs/manual/core/schema-validation/ | MongoDB Inc. | MongoDB Manual: Schema Validation & ESR Indexing (current) | 2026-12-21 | Collection-level $jsonSchema enforcement and Equality-Sort-Range compound index order |
| https://docs.cloud.google.com/firestore/mongodb-compatibility/docs/release-notes | Google Cloud / Firebase | Firestore Standard & Enterprise (MongoDB Compatibility) Release Notes (Dec 2026) | 2026-12-21 | Firestore Enterprise dual API support, 16 MiB doc limit, and Standard vs. Enterprise trade-offs |
| https://firebase.google.com/docs/rules | Google Firebase | Firebase Security Rules & Emulator Testing Documentation (current) | 2026-12-21 | Server-enforced declarative document authorization rules |
