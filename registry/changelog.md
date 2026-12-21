---
id: control.changelog
title: Changelog and Migration Control Record
kind: control
status: active
version: 0.1.0
aliases: [changelog-control, migration-control]
tags: [control, changelog, migration, deprecation, releases]
depends_on: [maintenance.versioning, maintenance.migration-and-deprecation]
related: [root.changelog, maintenance.validation-checklist]
updated: 2026-12-21
---

# Control: Changelog and Migration (`control.changelog`)

Verifies that released library changes, schema migrations, and identifier deprecations are recorded transparently without silently invalidating approved decisions in consumer projects.

## Canonical Implementation Map

| Responsibility | Canonical File | Section / Anchor |
|---|---|---|
| Release history ledger | [CHANGELOG.md](../CHANGELOG.md) | Dated SemVer entries (`Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Security`) |
| Deprecation lifecycle, active map, and migration notes | [maintenance/migration-and-deprecation.md](../maintenance/migration-and-deprecation.md) | `Deprecation Policy and Map`, `Active Deprecation Map`, `Migration Notes`, `Continuous Improvement (/improve)`, `Comparative Skill Evaluations` |
| Release recording rules | [maintenance/versioning.md](../maintenance/versioning.md) | `Release Recording Rules` |
| Pre-release sign-off gate | [maintenance/validation-checklist.md](../maintenance/validation-checklist.md) | `4. Release Sign-Off` |

## Verification Criteria

1. **Synchronized release record**: Every release version in [VERSION](../VERSION) has a matching dated section in [CHANGELOG.md](../CHANGELOG.md).
2. **Explicit deprecation window**: Outgoing canonical IDs, commands, or frontmatter contracts are marked `status: deprecated` and mapped to replacements in [maintenance/migration-and-deprecation.md](../maintenance/migration-and-deprecation.md) before major-version removal.
3. **Consumer override protection**: Library releases document breaking changes cleanly and warn when local `.agents/decisions/overrides.md` entries reference deprecated IDs rather than silently altering local project decisions.
4. **Benchmark exclusion**: Comparative skill evaluation fixtures and reports remain strictly outside `CHANGELOG.md` and the shipped `docs` repository.
