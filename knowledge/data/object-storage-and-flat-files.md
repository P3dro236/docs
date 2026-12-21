---
id: knowledge.data.object-storage
title: "Object Storage (S3-Compatible) and Structured Flat Files (Parquet, JSONL, CSV, SQLite)"
kind: knowledge
domain: data
status: active
version: 0.1.0
aliases: [object-storage, s3, r2, minio, flat-files, knowledge.data.object-storage--parquet, jsonl, ndjson, csv, presigned-urls, knowledge.data.flat-files]
covers: [knowledge.data.object-storage, knowledge.data.flat-files]
tags: [data, object-storage, flat-files, storage, blobs]
depends_on: [core.security-policy, knowledge.security.cors]
related: [knowledge.data.columnar, knowledge.data.retention, knowledge.security.backups]
sources: ["https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html", "https://parquet.apache.org/docs/file-format/", "https://datatracker.ietf.org/doc/html/rfc4180", "https://owasp.org/www-community/attacks/CSV_Injection"]
updated: 2026-12-21
---

# Object Storage (S3-Compatible) and Structured Flat Files (Parquet, JSONL, CSV, SQLite)

## Problem, Applicability, and Counterexamples

Stores large binary objects (uploads, media, PDFs, model weights, backups, analytical snapshots) reliably at minimal cost per gigabyte—and structures portable flat-file datasets cleanly without corrupting files on partial writes or overloading relational databases with `BYTEA` blobs.

**When to use**: User file uploads, audio/video/image assets, database backups, cold Parquet archives, static builds, and lightweight Git-versioned configs or CLI data interchange.

**When to avoid / Counterexamples**:
- Never store multi-megabyte media blobs, PDFs, or backups inside PostgreSQL `BYTEA` columns—blobs bloat WAL logs, slow `pg_dump`/replication, and inflate expensive SSD DB costs 10x–50x over object storage.
- Never use mutable local flat JSON/CSV files as a concurrent multi-process write store for a web backend—concurrent overwrites cause lost updates and torn files (use [SQLite](./sqlite-and-embedded.md) or [PostgreSQL](./postgres.md) instead).

## Mechanism and Worked Example

### S3-Compatible Object Storage Architecture and Security
Target the de-facto **S3 API** (Amazon S3, Cloudflare R2, Google Cloud Storage S3-interop, Backblaze B2, self-hosted Garage/MinIO) to keep storage portable across clouds and home/VPS setups:
- **Database metadata + Object payload split**: Store only object metadata (`object_key`, `tenant_id`, `sha256`, `size_bytes`, `mime_type`, `status`) in SQL; store actual bytes in Object Storage under opaque non-guessable keys (`tenants/{tenant_id}/uploads/{uuid}`). Never trust user filenames in keys.
- **Direct browser uploads via Presigned URLs**: Generate short-lived (e.g., 5–15 min) presigned `PUT`/`POST` URLs enforcing exact `Content-Length` bounds, `Content-Type`, and `x-amz-checksum-sha256`—keeps large binary streams completely off API server RAM/bandwidth! Verify upload completion via callback/object-event before marking the DB record `ready` (garbage-collect orphaned `pending` uploads via bucket lifecycle rules).
- **Security & lifecycle defaults**: Block public bucket access by default; serve private assets via short-lived presigned `GET` URLs or an authenticated CDN worker; enable server-side encryption, **Versioning + Object Lock (WORM)** on backup buckets, and **Lifecycle Rules** transitioning aged archives to Glacier/Coldline and expiring incomplete multipart uploads after 7 days (hidden billing leak!).

### Structured Flat Files (Parquet, NDJSON/JSONL, CSV, Atomic Writes)
Pick the flat-file format deliberately by use case:
| Format | Schema & Typing | Streaming / Append | Best Fit |
|---|---|---|---|
| **Apache Parquet** | Strong typed columnar schema + compression | Batch/row-group writes | Analytics snapshots, DuckDB/Spark/data lakes, cold archival (5x–15x smaller than JSON/CSV) |
| **NDJSON / JSONL** | Self-describing semi-structured lines | Excellent line-by-line streaming & append | Log exports, LLM eval datasets, bulk ingestion pipelines |
| **CSV (RFC 4180)** | Untyped text (escaping/locale/encoding traps) | Good streaming | Human spreadsheet interchange only—always UTF-8, explicit quoting, guard against spreadsheet formula injection (`=`, `+`, `-`, `@` prefix neutralization on export!) |
| **TOML / YAML / JSON** | Human-readable config | Full-file read/write | Git-versioned small configuration & manifests |

**Atomic local flat-file writes (crash-safe invariant)**: Never overwrite a live local config/state file in place (`open(path, 'w')` truncates immediately—a crash midway leaves a 0-byte corrupt file!). Always write to a sibling temp file in the **same filesystem/directory**, call `fsync()` on the file, execute atomic `rename(tmp, target)`, and `fsync()` the parent directory.

**Worked Example (crash-safe atomic write + S3 presigned upload contract in Python):**

```python
# Tested on Linux — crash-safe atomic flat-file replacement (same-directory rename)
import os, stat, tempfile

def atomic_write_bytes(target_path: str, data: bytes) -> None:
    parent = os.path.dirname(os.path.abspath(target_path))
    fd, tmp_path = tempfile.mkstemp(dir=parent, prefix=".tmp-")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        if os.path.exists(target_path):  # mkstemp creates 0600; keep the mode other readers depend on
            os.chmod(tmp_path, stat.S_IMODE(os.stat(target_path).st_mode))
        os.replace(tmp_path, target_path)  # Atomic rename within same filesystem
        if os.name == "posix":  # without this, a power loss can undo the rename itself
            dir_fd = os.open(parent, os.O_RDONLY)
            try:
                os.fsync(dir_fd)
            finally:
                os.close(dir_fd)
    except Exception:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Very low; S3-compatible object storage costs pennies per GB/month with 11-nines durability on managed clouds. Watch **egress fees** closely (Cloudflare R2 / Backblaze + CDN or same-region compute avoid punitive AWS S3 internet egress bills!).
- **Performance & scalability**: Presigned direct uploads/downloads offload 100% of binary I/O from app servers; use multipart uploads for objects > 100 MB and parallel range requests for large downloads.
- **Testing strategy**: Test presigned URL expiration, oversized payload rejection, SHA-256 checksum verification, orphan-upload cleanup, CSV formula-injection escaping, and atomic write crash safety.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Storing user uploads on ephemeral container local disk (lost on every deploy/restart!); making buckets `public-read` accidentally; forgetting lifecycle cleanup for aborted multipart uploads (invisible recurring storage bill); storing binary blobs in PostgreSQL `BYTEA`; serving user-uploaded HTML/SVG directly from the app's primary origin (XSS); exporting unescaped CSV cells starting with `=CMD|...` (CSV/Excel formula injection).
- **Multi-agent guidance**: Whenever a feature accepts user files or generates reports, instruct agents to split SQL metadata from S3-compatible object keys, use presigned URLs, and enforce upload magic-byte + sandboxed-domain rules ([CORS, Input, Output, and Uploads](../security/web-input-output-and-cors.md)).
- **Compatible approaches**: Pair with [Backups, DR, and Incident Response](../security/backups-dr-and-incident-response.md) and [Analytical, Time-Series, Graph, and Vector](./analytical-time-series-graph-and-vector.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: S3-compatible private bucket (R2 / S3 / B2) + SQL metadata table + presigned URLs + lifecycle rules for incomplete multiparts; NDJSON/Parquet for bulk exports.
- **Migration path**: Local mounted volume (single-VPS prototype only) -> S3-compatible bucket via thin storage port -> CDN edge caching + Parquet archival tiering + cross-account Object Lock backups.
- **Validation checklist**:
  - [ ] Buckets block public access by default; private files use short-lived presigned URLs.
  - [ ] Object keys use opaque UUIDs (zero raw user filenames or path traversals).
  - [ ] Lifecycle rules expire incomplete multipart uploads and respect retention/erasure policies.
  - [ ] Local flat-file mutations use atomic temp-file + `fsync` + `os.replace` writes; CSV exports neutralize formula prefixes.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html | Amazon Web Services | Amazon S3 Security Best Practices & Presigned URLs (current) | 2026-12-21 | Block Public Access, presigned URL constraints, Object Lock WORM, and lifecycle rules |
| https://parquet.apache.org/docs/file-format/ | Apache Software Foundation | Apache Parquet Format Specification (current) | 2026-12-21 | Typed columnar flat-file encoding, compression, and analytical interchange |
| https://datatracker.ietf.org/doc/html/rfc4180 | IETF | RFC 4180: Common Format and MIME Type for CSV Files | 2026-12-21 | Normative CSV quoting and escaping specification |
| https://owasp.org/www-community/attacks/CSV_Injection | OWASP Foundation | OWASP CSV / Formula Injection Guidance (current) | 2026-12-21 | Neutralizing spreadsheet formula execution prefixes on CSV export |
