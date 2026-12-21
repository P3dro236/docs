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

**Worked Example (PostgreSQL restore drill that creates its own database):**

```bash
#!/usr/bin/env bash
# Tested on PostgreSQL 17 — restore-drill.sh DUMP LAST_SOURCE_COMMIT
# LAST_SOURCE_COMMIT: time of the last committed ledger entry in production before the simulated failure.
# Take it from monitoring, never from the backup.
set -euo pipefail
started=$SECONDS
fail() { echo "restore drill failed: $*" >&2; exit 1; }
dump=${1:?dump file is required}
last_commit=${2:?time of the last source commit is required}
[[ -f $dump ]] || fail "no dump file at $dump"

# The caller cannot name a destination. Inherited settings are dropped (PGHOSTADDR would override the host),
# and the target comes from a file that root owns and the job cannot write. It sets DRILL_HOST, DRILL_PORT,
# DRILL_USER, DRILL_SYSTEM_ID, DRILL_RPO_SECONDS, DRILL_RTO_SECONDS and DRILL_SMOKE_TEST.
unset ${!PG*} ${!DRILL_*}
. /etc/restore-drill.conf
for name in HOST PORT USER SYSTEM_ID RPO_SECONDS RTO_SECONDS SMOKE_TEST; do
  name=DRILL_$name; [[ -n ${!name:-} ]] || fail "$name is not configured"
done
export PGHOST=$DRILL_HOST PGPORT=$DRILL_PORT PGUSER=$DRILL_USER PGCONNECT_TIMEOUT=10
sql() { psql -XAtq -v ON_ERROR_STOP=1 "$@"; }

# initdb gives every cluster its own identifier, so a wrong DNS record or tunnel cannot pass as the drill server.
cluster=$(sql -d postgres -c "SELECT system_identifier FROM pg_control_system()") || fail "cannot identify the server"
[[ $cluster == "$DRILL_SYSTEM_ID" ]] || fail "server is '$cluster', expected '$DRILL_SYSTEM_ID'"

database=drill_$(date -u +%Y%m%d%H%M%S)_$$
createdb "$database" || fail "cannot create $database" # an existing database is never reused
trap 'dropdb --if-exists --force "$database"' EXIT      # drops only what this run created
target=$(sql -d "$database" -c "SELECT current_database(), (SELECT system_identifier FROM pg_control_system()),
  (SELECT count(*) FROM pg_class WHERE relnamespace = 'public'::regnamespace)") || fail "cannot verify the target"
[[ $target == "$database|$DRILL_SYSTEM_ID|0" ]] || fail "unexpected target '$target'"

pg_restore --exit-on-error --no-owner --no-privileges --dbname="$database" "$dump" || fail "pg_restore"

# Business invariants. Each entry needs at least two lines that add up to zero.
broken=$(sql -d "$database" <<'SQL'
SELECT concat_ws(', ',
  CASE WHEN NOT EXISTS (SELECT FROM users) THEN 'no users' END,
  CASE WHEN NOT EXISTS (SELECT FROM ledger_entries) THEN 'no ledger entries' END,
  CASE WHEN EXISTS (SELECT FROM ledger_entries e LEFT JOIN ledger_lines l ON l.entry_id = e.id
                    GROUP BY e.id HAVING count(l.entry_id) < 2 OR sum(l.amount_cents) <> 0)
       THEN 'unbalanced ledger entry' END,
  CASE WHEN EXISTS (SELECT FROM ledger_lines l WHERE NOT EXISTS (SELECT FROM ledger_entries e WHERE e.id = l.entry_id))
       THEN 'ledger line without an entry' END);
SQL
) || fail "cannot run the invariants"
[[ -z $broken ]] || fail "$broken"

# Measured loss: what production had committed minus what came back. Negative or unknown means a wrong reference.
loss=$(sql -d "$database" -v last_commit="$last_commit" <<'SQL'
SELECT ceil(extract(epoch FROM :'last_commit'::timestamptz - max(created_at))) FROM ledger_entries;
SQL
) || fail "cannot measure the loss"
[[ $loss =~ ^[0-9]+$ ]] || fail "reference $last_commit does not fit the restored data (loss '$loss')"
(( loss <= DRILL_RPO_SECONDS )) || fail "lost $loss s of data, target is $DRILL_RPO_SECONDS s"

"$DRILL_SMOKE_TEST" "$database" || fail "application smoke test" # start the application on the restored data
elapsed=$((SECONDS - started))
(( elapsed <= DRILL_RTO_SECONDS )) || fail "took $elapsed s, target is $DRILL_RTO_SECONDS s"
echo "restore drill passed: server=$cluster last_source_commit=$last_commit loss_seconds=$loss restore_to_verified_seconds=$elapsed"
```

Create the drill server with `initdb` or as a new instance, not from a physical backup or replica of production: those copies keep the production identifier. Give the job a role with `CREATEDB` only, a password file that knows only the drill server, and no network route to production. Connect directly, because a pooler can send two connections to different servers. If your provider hides `pg_control_system()`, use a server that you control instead of removing the check.

**What a drill must prove.** Row counts pass on a backup that is stale or internally inconsistent. Record four results for each drill:

| Question | Evidence | What does not answer it |
|---|---|---|
| Is the target isolated? | Server identifier matches the trusted file, and the database was created by this run | A variable named "isolated", or a URL that is not empty |
| How much data was lost (RPO)? | Last commit in production, recorded outside the backup, minus the newest restored record | The age of the newest row. That is a freshness check: it looks bad on a quiet night, and good if you compare the backup with itself |
| How long did it take (RTO)? | From the decision to restore until the application smoke test passes. The script measures from its own start, so add detection, decision, provisioning, and traffic switch | The `pg_restore` time alone |
| Is the data correct? | Business invariants, such as every ledger entry adding up to zero | Row counts |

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
  - [ ] Recent restore drill verified the target server, the business invariants, the measured data loss, and the time to a working application.
  - [ ] IR playbook includes forensic preservation before teardown and rapid credential revocation.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://csrc.nist.gov/pubs/sp/800/61/r3/final | NIST | NIST SP 800-61 Rev. 3 (Final, April 3, 2025) | 2026-12-21 | Incident response lifecycle and CSF 2.0 community profile recommendations |
| https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final | NIST | NIST SP 800-34 Rev. 1: Contingency Planning Guide | 2026-12-21 | RPO, RTO, backup testing, and disaster recovery planning fundamentals |
| https://www.postgresql.org/docs/release/ | PostgreSQL Global Development Group | PostgreSQL 19 (Released Nov 19, 2026) — Continuous Archiving & PITR | 2026-12-21 | Current major PostgreSQL release and WAL/base-backup PITR recovery model |
