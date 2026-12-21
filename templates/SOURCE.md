---
id: template.source
title: Third-Party Source Attribution Template
kind: template
status: active
version: 0.1.0
aliases: [source-template, attribution-template, vendor-source-template]
tags: [template, provenance, licensing, vendor, attribution]
depends_on: []
related: [area.vendor, core.design-policy, maintenance.validation-checklist]
updated: 2026-12-21
---

# Third-Party Source Attribution Template

Use this template to document provenance, exact revision, license verification, and redistribution handling for any third-party reference or vendored upstream artifact (for example, in `vendor/<package>/SOURCE.md` or registry attribution logs). Never redistribute third-party material without verified redistribution rights.

---

```markdown
# Source Attribution — <Upstream Project or Document Name>

## Origin and Exact Revision

- **Origin URL**: <canonical upstream repository or specification URL>
- **Author / Maintainer**: <copyright holder or organization>
- **Exact revision / release**: <commit SHA, tag, or spec edition>
- **Retrieval / verification date**: <YYYY-MM-DD>

## License and Redistribution Decision

- **SPDX license identifier**: <e.g., MIT, Apache-2.0, CC-BY-4.0, Proprietary / Unknown>
- **Redistribution decision**: `vendor-original-plus-wrapper` | `reference-only` | `excluded`
- **Required notices**: <exact license and copyright notice preserved under `vendor/`>

## Local Storage and Wrapper Mapping

- **Untouched original path**: `<vendor/<name>/...>` (or `none` if reference-only)
- **Original SHA-256 checksum**: `<hex-digest>` (or `N/A`)
- **Local integration wrapper**: `<skills/<name>/SKILL.md>` (or `none`)

## Verification Status and Restrictions

- **Verification status**: `verified` | `unverified` | `restricted`
- **Usage restrictions / notes**: <any attribution, non-modification, or project-precedence notes>
- **Local modifications to original**: `none` (always keep licensed originals untouched; put local adaptations in the wrapper only)
```
