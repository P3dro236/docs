---
id: knowledge.security.privacy
title: "Privacy Engineering, GDPR, LGPD, Consent Ledger, and Data Deletion"
kind: knowledge
domain: security
status: active
version: 0.1.0
aliases: [privacy, gdpr, lgpd, anpd, consent, deletion, rtbf, crypto-shredding, pii, knowledge.security.gdpr, knowledge.security.lgpd, knowledge.security.consent, knowledge.security.deletion]
covers: [knowledge.security.privacy, knowledge.security.gdpr, knowledge.security.lgpd, knowledge.security.consent, knowledge.security.deletion]
tags: [security, privacy, gdpr, lgpd, consent, deletion, compliance]
depends_on: [core.security-policy, knowledge.security.secrets]
related: [knowledge.security.backups, knowledge.security.authorization]
sources: ["https://eur-lex.europa.eu/eli/reg/2016/679/oj", "https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm", "https://www.gov.br/anpd/pt-br", "https://csrc.nist.gov/projects/privacy-framework"]
updated: 2026-12-21
---

# Privacy Engineering, GDPR, LGPD, Consent Ledger, and Data Deletion

## Problem, Applicability, and Counterexamples

Embeds verifiable data-minimization, subject-rights, consent-provenance, and irreversible-erasure controls directly into schemas, loggers, AI pipelines, and backups.

> **Legal Advisory Notice**: This article documents **technical engineering patterns only** and does **not** constitute legal advice. Determining lawful bases, appointing a DPO / Encarregado, structuring international data transfers, interpreting statutory breach-notification deadlines, and fulfilling regulatory obligations under **LGPD** and **GDPR** require review by qualified legal counsel.

**When to use**: Every product collecting, storing, logging, or transmitting personal data of natural persons (names, emails, IPs, device IDs, location, audio/images, user content, behavioral analytics).

**When to avoid / Counterexamples**:
- Irreversibly aggregated, non-re-identifiable statistical counters (note: **pseudonymized** identifiers such as hashed emails or user UUIDs remain personal data under both GDPR and LGPD).

## Mechanism and Worked Example

### Privacy by Design and Data Minimization
Collect only attributes strictly necessary for the stated purpose. Maintain a Git-versioned **Data Inventory** mapping every personal-data store/column to: purpose, counsel-approved lawful basis, retention TTL (`knowledge.data.retention`), encryption controls, and external subprocessors. Enforce automated PII redaction across structured logs, error trackers, traces, and LLM prompts.

### GDPR Technical Controls (EU)
Under **Regulation (EU) 2016/679 (GDPR)**, build engineering hooks for:
- **Data-subject rights (Arts. 15–22)**: Machine-readable export (JSON/CSV portability), rectification, erasure, processing restriction, and objection workflows.
- **Privacy by design & default (Art. 25)** and **Security of processing (Art. 32)**: Restrictive sharing defaults, minimization, access control, encryption, and auditability.
- **Breach readiness (Art. 33)**: Audit logs and anomaly telemetry sufficient to scope affected records quickly (verify statutory notification timelines with legal counsel).

### LGPD Technical Controls (Brazil)
Under **Lei nº 13.709/2018 (LGPD)** overseen by **ANPD**:
- Distinguish **dados pessoais**, **dados pessoais sensíveis** (Art. 5º II — stricter legal bases and heightened isolation/encryption), and **dados anonimizados** (outside scope only when anonymization is irreversible using reasonable technical means).
- Engineer verifiable workflows for **Art. 18** holder rights (confirmation, access, correction, anonymization/blocking/elimination of unnecessary data, portability, sharing disclosure, consent revocation) and incident logging aligned with ANPD regulations (verify current ANPD resolutions and deadlines with legal counsel).

### Consent Capture, Granularity, and Withdrawal
Do not default to "consent" when another legal basis governs processing (confirm with counsel); where consent *is* used, collect granular, unbundled, opt-in consent (zero pre-checked boxes), make withdrawal as effortless as granting, and store an immutable append-only ledger: `(subject_id, purpose, policy_version, action, recorded_at, channel)`.

### Cascading Erasure, Legal Holds, and Crypto-Shredding
A `deleted_at` soft-delete flag does **not** fulfill erasure. Implement an idempotent erasure orchestrator that:
1. Deletes or irreversibly anonymizes subject records across primary DB, caches, search/vector indexes, object storage, and third-party APIs.
2. Segregates statutory records (e.g., fiscal/tax invoices) under a counsel-approved legal-hold schema decoupled from profile/marketing tables.
3. Handles immutable backups via bounded retention + **erasure-tombstone replay on restore**, or **crypto-shredding** (destroying a per-subject DEK so archived ciphertexts become permanently unreadable).

**Worked Example (unexecuted SQL consent ledger + erasure workflow table):**

```sql
-- Unexecuted example — auditable consent provenance and cascading erasure state
CREATE TABLE consent_events (
  id UUID PRIMARY KEY,
  subject_id UUID NOT NULL,
  purpose TEXT NOT NULL,
  policy_version TEXT NOT NULL,
  action TEXT NOT NULL CHECK (action IN ('granted', 'revoked')),
  recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE erasure_jobs (
  id UUID PRIMARY KEY,
  subject_id UUID NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('queued', 'running', 'completed', 'partial_legal_hold')),
  systems_cleared JSONB NOT NULL DEFAULT '[]'::jsonb,
  requested_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  completed_at TIMESTAMPTZ
);
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low when PII boundaries, retention TTLs, and deletion hooks are designed early; Very High to retrofit into sprawling logs and uncatalogued data lakes.
- **Performance & scalability**: Execute bulk retention sweeps and cascading deletions asynchronously in bounded batches to avoid table lock contention; index `subject_id` and `expires_at` on PII tables.
- **Testing strategy**: End-to-end integration test populating a synthetic user across DB + cache + vector/search + object storage, executing export and erasure, and asserting zero residual personal attributes remain.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Logging full HTTP request bodies containing emails/CPFs/tokens; claiming unsalted SHA-256(email) is "anonymized"; forgetting to purge RAG embeddings or uploaded avatars on deletion; resurrecting erased users during a backup restore without replaying erasure tombstones; dark-pattern cookie banners (`knowledge.ux.dark-patterns`).
- **Multi-agent guidance**: Never place real personal data in test fixtures, prompts, or documentation; require any PR adding a PII column/table to declare its retention TTL and erasure handler simultaneously.
- **Compatible approaches**: Pair with [Backups, Disaster Recovery, and Incident Response](./backups-dr-and-incident-response.md) and [Secrets, Keys, and TLS](./secrets-keys-and-tls.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Collect minimal attributes, avoid unnecessary behavioral tracking SDKs, enforce PII-redacted structured logging, and ship self-service JSON export + hard-delete cascade.
- **Migration path**: Minimal schema + hard delete -> Git-versioned Data Inventory + automated retention TTL jobs -> backup tombstone replay / per-subject crypto-shredding.
- **Validation checklist**:
  - [ ] Data Inventory catalogs every personal-data store, retention TTL, and external processor.
  - [ ] Logs, traces, and AI prompts redact PII by default.
  - [ ] Data export and cascading erasure are verified end-to-end across all datastores.
  - [ ] Legal bases, privacy notices, and breach workflows reviewed by qualified legal counsel.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://eur-lex.europa.eu/eli/reg/2016/679/oj | European Parliament & Council | Regulation (EU) 2016/679 (GDPR) | 2026-12-21 | Data subject rights (Arts. 15-22), privacy by design/default (Art. 25), and security/breach obligations |
| https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm | Presidência da República (Brazil) | Lei nº 13.709/2018 (LGPD) | 2026-12-21 | Personal/sensitive/anonymized data categories and Art. 18 holder rights |
| https://www.gov.br/anpd/pt-br | Autoridade Nacional de Proteção de Dados (ANPD) | ANPD Official Portal & Regulatory Guides (current) | 2026-12-21 | Brazilian supervisory guidance and incident-reporting regulations |
| https://csrc.nist.gov/projects/privacy-framework | NIST | NIST Privacy Framework v1.0 | 2026-12-21 | Engineering risk-management structure for privacy by design |
