---
id: area.vendor
title: Vendored Upstream Materials and Attribution
kind: area
status: active
version: 0.1.0
owner: role.maintainer
aliases: [vendor-area, third-party-vendor]
tags: [area, vendor, licensing, provenance, attribution]
depends_on: [core.constitution, core.design-policy, maintenance.validation-checklist]
related: [template.source, skill.source-review, skill.import-validation, skill.unslop]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Vendored Upstream Materials

`vendor/` isolates strictly permitted, untouched third-party upstream materials and their mandatory attribution records from locally authored `docs` wrappers and policies.

## Isolation and Licensing Rules

1. **Verify license before vendoring**: Never copy third-party prose, scripts, or skill definitions into `vendor/` unless redistribution is explicitly permitted by a verified open license (for example, `MIT`, `Apache-2.0`, or `CC-BY-4.0`) and required notices can be preserved intact.
2. **Preserve originals untouched**: Every vendored upstream package lives under `vendor/<package>/upstream/` without local edits. Any policy adaptation, scope filter, or project override belongs in a separate local wrapper under `skills/<name>/SKILL.md`, never inside `vendor/`.
3. **Mandatory provenance and notices**: Every `vendor/<package>/` directory MUST include:
   - `SOURCE.md` (following [templates/SOURCE.md](../templates/SOURCE.md)) recording upstream URL, copyright holder, SPDX license identifier, exact pinned commit SHA or release tag, SHA-256 checksums, acquisition date, and wrapper mapping.
   - A preserved license/notice file (`LICENSE`, `NOTICE`, or `ATTRIBUTION.md`) satisfying upstream attribution obligations and `scripts/validate.py` checks.
4. **Reference-only handling for unvendored third-party packs**: Third-party skill packs whose redistribution rights are uncertain, whose upstream copies lack local `LICENSE`/`NOTICE` files, or whose scope overlaps `docs` core are tracked as `reference-only` outside `vendor/` and are never bulk-copied into this repository.
5. **No local contaminated derivatives**: Locally modified or project-specific derivatives of upstream works must NEVER be placed in `vendor/` as if they were upstream originals.

## Current Vendor Inventory

| Package | Upstream Origin | License | Pin Status | Local Wrapper | Record |
|---|---|---|---|---|---|
| `unslop` | `https://github.com/heydamir/unslop` (Damir Sokolovsky `@heydamir`) | `CC-BY-4.0` | `pending-upstream-fetch` (attribution recorded; awaiting direct upstream commit pin) | [skills/unslop/SKILL.md](../skills/unslop/SKILL.md) | [unslop/SOURCE.md](unslop/SOURCE.md), [unslop/ATTRIBUTION.md](unslop/ATTRIBUTION.md) |

## Related Procedures

- [Design Policy](../core/design-policy.md)
- [Source Attribution Template](../templates/SOURCE.md)
- [Source Review Skill](../skills/source-review/SKILL.md)
- [Import Validation Skill](../skills/import-validation/SKILL.md)
