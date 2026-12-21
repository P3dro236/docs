---
id: knowledge.security.backups
title: "Backups (3-2-1-1-0), Disaster Recovery (RPO/RTO), and Incident Response (NIST SP 800-61r3)"
kind: knowledge
domain: security
status: active
version: 0.1.0
aliases: [backups, 3-2-1-1-0, disaster-recovery, dr, rpo, rto, incident-response, nist-800-61, knowledge.security.disaster-recovery, knowledge.security.incident-response]
covers: [knowledge.security.backups, knowledge.security.disaster-recovery, knowledge.security.incident-response]
tags: [security, backups, disaster-recovery, incident-response, resilience]
depends_on: [core.security-policy, knowledge.security.secrets]
related: [knowledge.security.privacy, knowledge.security.threat-modeling]
sources: ["https://csrc.nist.gov/pubs/sp/800/61/r3/final", "https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final", "https://www.postgresql.org/docs/release/"]
updated: 2026-12-21
---

# Backups (3-2-1-1-0), Disaster Recovery (RPO/RTO), and Incident Response (NIST SP 800-61r3)

## Problem, Applicability, and Counterexamples

Guarantees data durability and bounded recovery time after ransomware, accidental destructive migrations, cloud-region outages, or credential compromise.

**When to use**: Every stateful production database, object store, configuration store, and user-facing service.

**When to avoid / Counterexamples**:
- Fully derivable caches (Redis query caches) and reproducible build artifacts should be rebuilt from authoritative sources rather than backed up independently.

## Mechanism and Worked Example

### Backup Strategy and the 3-2-1-1-0 Rule
Implement **3-2-1-1-0**: **3** copies of data, on **2** distinct media/providers, **1** offsite region/account, **1** **immutable/WORM** (e.g., S3 Object Lock in an isolated security/backup cloud account so compromised production admin credentials cannot delete backups), and **0** unverified restore errors. Encrypt backups with keys isolated from the primary database host.

### Disaster Recovery (RPO, RTO, and Restore Drills)
Define explicit targets per service before choosing infrastructure:
- **RPO (Recovery Point Objective)**: Max tolerable data loss—24h (daily snapshot) vs. <= 1–5 min (continuous WAL archiving / PostgreSQL 19 PITR) vs. ~0 (synchronous multi-AZ replication).
- **RTO (Recovery Time Objective)**: Max tolerable outage—hours (cold restore from backup) vs. minutes (warm standby replica) vs. seconds (multi-region active-active, high cost).
Maintain executable recovery runbooks in Git and run scheduled **automated restore drills** into an isolated disposable environment; an untested backup is an assumption, not a recovery control.

### Security Incident Response (NIST SP 800-61 Rev. 3)
Follow **NIST SP 800-61 Rev. 3** (Final, April 3, 2025—a NIST CSF 2.0 Community Profile):
1. **Govern & Prepare**: Centralize tamper-evident audit logs, pre-build emergency revocation scripts (sessions, API keys, IAM roles), maintain on-call/legal/communications contacts.
2. **Detect & Analyze**: Confirm blast radius and initial access vector; **capture forensic logs and host snapshots before wiping/rebuilding compromised containers** so root-cause evidence is preserved.
3. **Contain, Eradicate & Recover**: Isolate compromised workloads, rotate all potentially exposed credentials/keys, patch the root cause, restore from verified clean artifacts/backups, and monitor closely for persistence.
4. **Post-Incident Improvement**: Conduct a blameless postmortem turning findings into automated tests/guardrails, and trigger legal review for statutory breach notifications (GDPR/LGPD).

**Worked Example (isolated PostgreSQL restore verification script):**

```bash
# Tested on PostgreSQL 17 — monthly automated restore drill into a disposable DB
set -euo pipefail
: "${ISOLATED_DRILL_DB_URL:?ISOLATED_DRILL_DB_URL must be set to a verified isolated restore target}"
# WARNING: --clean emits DROP commands. Verify target DB identity/host before executing.
pg_restore --exit-on-error --clean --if-exists --no-owner --dbname="$ISOLATED_DRILL_DB_URL" latest.dump
psql "$ISOLATED_DRILL_DB_URL" -v ON_ERROR_STOP=1 -c "
  SELECT 'users' AS table_name, count(*) FROM users
  UNION ALL
  SELECT 'ledger_entries', count(*) FROM ledger_entries;
"
# Printing counts proves nothing by itself. Fail when the data is missing or older than the promised RPO.
psql "$ISOLATED_DRILL_DB_URL" -v ON_ERROR_STOP=1 -c "
  DO \$\$ BEGIN
    IF (SELECT count(*) FROM users) = 0
       OR (SELECT coalesce(max(created_at), '-infinity') FROM ledger_entries) < now() - interval '26 hours'
    THEN RAISE EXCEPTION 'restore drill failed: empty or stale data'; END IF;
  END \$\$;
"
```

**What a drill must prove.** Row counts pass on a backup that is stale or internally inconsistent. Record four results for each drill:

| Question | Evidence |
|---|---|
| Is the target isolated? | Host and database name checked against an allowlist before `--clean`; production credentials absent from the job |
| How much data was lost (RPO)? | Backup time minus the newest business record |
| How long did it take (RTO)? | From "decision to restore" to "application smoke test passes", not only the `pg_restore` time |
| Is the data correct? | Business invariants, such as `SELECT entry_id FROM ledger_lines GROUP BY entry_id HAVING sum(amount_cents) <> 0` returning no row |

If a drill misses a target, open an incident-grade ticket or change the promise. Do not keep an RTO that no drill has met.

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for managed automated PITR + encrypted cross-account Object-Lock copy + monthly restore script; High for multi-region warm/active-active failover.
- **Performance impact**: Continuous WAL archiving incurs minimal I/O overhead on PostgreSQL 19; run logical `pg_dump` jobs against read replicas or off-peak windows for large databases.
- **Testing strategy**: Automated monthly staging restore drill verifying schema/row integrity, decryption key availability, erasure-tombstone replay, and measured wall-clock RTO.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Storing backups inside the same IAM account as production; backing up encrypted volumes without verifying key recovery; destroying compromised hosts before preserving logs; confusing read replication with backups (replication propagates accidental `DELETE`/`DROP` in milliseconds).
- **Multi-agent guidance**: Per `core/approvals.md`, agents must never run destructive backup deletions, retention purges, or production `DROP`/`TRUNCATE` statements without explicit user approval.
- **Compatible approaches**: Pair with [Privacy Engineering, GDPR, and LGPD](./privacy-lgpd-and-gdpr.md), `knowledge.operations.rollback`, and `knowledge.data.postgres`.

## Simpler Alternatives and Migration Path

- **Minimal default**: Managed DB daily snapshots + continuous WAL PITR + secondary encrypted cross-account Object-Lock copy + quarterly staging restore drill + 1-page IR playbook.
- **Migration path**: Nightly dumps -> continuous WAL PITR + immutable offsite bucket -> automated monthly restore verification -> warm cross-region standby only when SLA risk justifies cost.
- **Validation checklist**:
  - [ ] RPO and RTO targets are documented for every stateful production store.
  - [ ] Encrypted, immutable offsite backups sit outside production admin IAM credentials.
  - [ ] Recent restore drill succeeded with verified row counts and measured RTO.
  - [ ] IR playbook includes forensic preservation before teardown and rapid credential revocation.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://csrc.nist.gov/pubs/sp/800/61/r3/final | NIST | NIST SP 800-61 Rev. 3 (Final, April 3, 2025) | 2026-12-21 | Incident response lifecycle and CSF 2.0 community profile recommendations |
| https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final | NIST | NIST SP 800-34 Rev. 1: Contingency Planning Guide | 2026-12-21 | RPO, RTO, backup testing, and disaster recovery planning fundamentals |
| https://www.postgresql.org/docs/release/ | PostgreSQL Global Development Group | PostgreSQL 19 (Released Nov 19, 2026) — Continuous Archiving & PITR | 2026-12-21 | Current major PostgreSQL release and WAL/base-backup PITR recovery model |
