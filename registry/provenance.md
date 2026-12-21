---
id: control.provenance
title: Provenance and Third-Party Licensing Control Record
kind: control
status: active
version: 0.1.0
aliases: [provenance-control, licensing-control, vendor-control]
tags: [control, provenance, licensing, vendor, attribution, hygiene]
depends_on: [core.constitution, maintenance.migration-and-deprecation]
related: [template.source, area.vendor, control.unslop-wrapper, area.scripts, maintenance.validation-checklist]
updated: 2026-12-21
---

# Control: Provenance and Third-Party Licensing (`control.provenance`)

Verifies that all third-party material is inventoried with verified revision and license metadata, that licensed upstream originals stay isolated and unmodified under `vendor/` with attribution notices, and that restricted or uncertain-rights content is never redistributed inside `docs`.

## Canonical Implementation Map

| Responsibility | Canonical File | Section / Anchor |
|---|---|---|
| Canonical attribution record format | [templates/SOURCE.md](../templates/SOURCE.md) | Origin, exact revision, SPDX license, redistribution decision, checksum, wrapper mapping |
| Vendor directory contract and isolation | [vendor/README.md](../vendor/README.md) | Untouched upstream preservation vs. local wrappers |
| Licensing and `/improve` rules | [maintenance/migration-and-deprecation.md](../maintenance/migration-and-deprecation.md) | `Continuous Improvement (/improve)` |
| Automated vendor notice and sensitive-path checks | [scripts/validate.py](../scripts/validate.py) | `vendor/` attribution/license checks and local-path/secret rejection |
| Coverage, conflict, and missing-notice audit | [scripts/audit.py](../scripts/audit.py) | Missing vendor notices and stale reference reporting |
| Pre-release provenance gate | [maintenance/validation-checklist.md](../maintenance/validation-checklist.md) | `2. Hygiene, Language, and Provenance Gates` |

## Verification Criteria

1. **Strict isolation**: Every redistributed third-party original resides unmodified under `vendor/<package>/` alongside its upstream license/copyright notices and a completed `SOURCE.md` record; local adaptations live only in separate wrapper skills.
2. **Reference-only on uncertain rights**: Sources with missing, proprietary, or unverified redistribution rights are never copied into `vendor/`, `skills/`, or `knowledge/`—only links and original guidance are retained.
3. **Zero raw private provenance in shared clone**: Local discovery inventories, absolute filesystem paths, personal usernames, and private vault notes remain outside the shared `docs` repository; shared records use sanitized source IDs and public upstream URLs only.
4. **Automated enforcement**: Both `scripts/validate.py` and `scripts/audit.py` pass with zero missing vendor notices and zero leaked local paths or secrets.
