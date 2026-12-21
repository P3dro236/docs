---
id: vendor.unslop
title: "Source Attribution: heydamir/unslop"
kind: vendor
status: active
version: 0.1.0
owner: role.maintainer
aliases: [vendor-unslop, unslop-source]
tags: [vendor, unslop, attribution, cc-by-4.0, provenance]
depends_on: [area.vendor, core.design-policy]
related: [skill.unslop, template.source, skill.source-review]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Source Attribution — heydamir/unslop

## Origin and Exact Revision

- **Origin URL**: `https://github.com/heydamir/unslop`
- **Author / Maintainer**: Damir Sokolovsky (`@heydamir`, `https://x.com/heydamir`)
- **Exact revision / release**: `pending-upstream-fetch` (upstream maintains commits on its default branch without formal versioned GitHub releases; pin exact commit SHA upon direct authorized fetch)
- **Retrieval / verification date**: `2026-12-21` (upstream repository identity and license verified; untouched upstream files not yet downloaded into `vendor/unslop/upstream/`)

## License and Redistribution Decision

- **SPDX license identifier**: `CC-BY-4.0` (`https://creativecommons.org/licenses/by/4.0/`)
- **Redistribution decision**: `vendor-original-plus-wrapper` (staged: attribution record active now; untouched upstream files deferred until direct network fetch is executed and commit-pinned)
- **Required notices**: Credit Damir Sokolovsky (`@heydamir`), link to `https://github.com/heydamir/unslop`, link to `https://creativecommons.org/licenses/by/4.0/`, and state explicitly that local adaptations live separately in the wrapper ([ATTRIBUTION.md](ATTRIBUTION.md)).

## Local Storage and Wrapper Mapping

- **Untouched original path**: `vendor/unslop/upstream/` *(not yet populated — awaiting direct upstream fetch)*
- **Original SHA-256 checksum**: `N/A` *(populate exact file digests once upstream files are fetched)*
- **Local integration wrapper**: [skills/unslop/SKILL.md](../../skills/unslop/SKILL.md)

## Verification Status and Restrictions

- **Verification status**: `unverified` (`pending-upstream-fetch` for raw upstream file checksums; license `CC-BY-4.0` verified)
- **Local derivatives excluded**: Local machine distillations containing project-specific hardware rules, blanket aesthetic bans, and missing CC BY 4.0 notices were intentionally excluded and NOT vendored here.
- **Usage restrictions / policy precedence**:
  - Local project constraints, approved brand direction, accessibility targets (WCAG 2.2 AA), and [core/design-policy.md](../../core/design-policy.md) always prevail over generic upstream aesthetic heuristics.
  - Upstream automated Playwright screenshot/mockup-comparison extras are disabled by [core/design-policy.md](../../core/design-policy.md).
- **Local modifications to original**: `none` (when upstream files are acquired under `vendor/unslop/upstream/`, they must remain untouched; all `docs` adaptations remain strictly inside [skills/unslop/SKILL.md](../../skills/unslop/SKILL.md)).

## Acquisition Checklist (When Fetching Upstream)

1. Fetch `https://github.com/heydamir/unslop` into an isolated temporary checkout.
2. Record exact commit SHA (`git rev-parse HEAD`) and retrieval date in this file.
3. Copy unmodified upstream `LICENSE` and `SKILL.md` (excluding unnecessary media/binaries) into `vendor/unslop/upstream/`.
4. Compute and record SHA-256 checksums for every copied upstream file.
5. Run `scripts/validate.py` and `scripts/audit.py` to confirm clean notices and wrapper separation.
