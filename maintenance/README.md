---
id: area.maintenance
title: Maintenance Procedures Area
kind: area
status: active
version: 0.1.0
aliases: [maintenance, library-maintenance]
tags: [area, maintenance, versioning, updates, migration, validation]
depends_on: []
related:
  - maintenance.versioning
  - maintenance.update-procedure
  - maintenance.migration-and-deprecation
  - maintenance.validation-checklist
updated: 2026-12-21
---

# Maintenance Procedures

`maintenance/` defines how the `docs` library is versioned, safely updated across machines and pinned projects, migrated or deprecated without breaking local overrides, and validated before any release.

## Maintenance Documents

| File | Canonical ID | Responsibility |
|---|---|---|
| [versioning.md](versioning.md) | `maintenance.versioning` | Semantic Versioning rules, `VERSION` and `CHANGELOG.md` discipline, and per-project pinning |
| [update-procedure.md](update-procedure.md) | `maintenance.update-procedure` | Session-start update checks, pin resolution, safe fast-forward updates, offline/dirty preservation, and rollback |
| [migration-and-deprecation.md](migration-and-deprecation.md) | `maintenance.migration-and-deprecation` | Deprecation mapping, migration notes, `/improve` continuous refinement, and private benchmark separation |
| [validation-checklist.md](validation-checklist.md) | `maintenance.validation-checklist` | Pre-release automated and manual checks, fixture verification, hygiene gates, and honesty rules |
| [review-triggers.csv](review-triggers.csv) | (data file) | For 135 volatile topics: version basis, the event that makes the article stale, the assumption at risk, and the retest |
