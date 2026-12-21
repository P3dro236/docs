---
id: control.unslop-wrapper
title: Unslop Integration Boundary Control Record
kind: control
status: active
version: 0.1.0
aliases: [unslop-control, unslop-wrapper-control]
tags: [control, unslop, design, ux, vendor, attribution, cc-by-4.0]
depends_on: [core.design-policy, control.provenance]
related: [template.source, area.vendor, area.skills]
updated: 2026-12-21
---

# Control: Unslop Integration Boundary (`control.unslop-wrapper`)

Verifies that the `heydamir/unslop` methodology is properly attributed under **CC BY 4.0**, isolated cleanly between upstream attribution in `vendor/unslop/` and local `docs` behavior in `skills/unslop/SKILL.md`, and aligned with task-first UX rules in [core/design-policy.md](../core/design-policy.md).

## Canonical Implementation Map

| Responsibility | Canonical File | Scope & Boundary |
|---|---|---|
| Governing UX and Unslop policy | [core/design-policy.md](../core/design-policy.md) | `Unslop Integration and Anti-Slop Judgment`, `Independent Visual Review and Final Polish` |
| Upstream attribution and fetch status | [vendor/unslop/SOURCE.md](../vendor/unslop/SOURCE.md) | Upstream `https://github.com/heydamir/unslop` by Damir Sokolovsky (`@heydamir`), license `CC-BY-4.0` (`https://creativecommons.org/licenses/by/4.0/`), status `pending-upstream-fetch` until exact commit SHA is fetched directly from upstream |
| Local `docs` wrapper skill | [skills/unslop/SKILL.md](../skills/unslop/SKILL.md) | Task-first anti-slop evaluation adapted to `docs` policies with CC BY 4.0 credit and explicit modification notice |

## Mandatory Policy Boundaries

1. **No local derivative vendoring**: Local project-contaminated distillations are never copied into `vendor/unslop/`. Only an unmodified upstream fetch pinned to an exact Git commit SHA may populate `vendor/unslop/upstream/` with its upstream `LICENSE` notice; until fetched, `vendor/unslop/SOURCE.md` remains an honest `pending-upstream-fetch` attribution record.
2. **CC BY 4.0 compliance**: Both `vendor/unslop/SOURCE.md` and `skills/unslop/SKILL.md` credit Damir Sokolovsky (`@heydamir`), link to `https://github.com/heydamir/unslop` and CC BY 4.0, and explicitly state that local rules live in the separate wrapper.
3. **Project and task precedence over blanket bans**: Local brand identity, approved visual direction, WCAG 2.2 AA accessibility, and primary task efficiency always prevail. Gradients, card structures, high-density expert controls, icons, copy, and motion are evaluated by measurable task impact—never rejected via blanket stylistic bans.
4. **Scope proportionality**: Trivial scoped edits (such as a single theme-token color adjustment) bypass full multi-pass visual audits unless explicitly requested.
5. **No automated screenshot diffing**: Upstream automated screenshot/mockup-comparison extras are disabled per [core/design-policy.md](../core/design-policy.md). Use live inspection when available, record unobserved visual behavior as `unverified`, and route final visual verdicts to an independent visual reviewer (`role.visual-reviewer`).

## Verification Criteria

- `vendor/unslop/SOURCE.md` records `CC-BY-4.0`, creator credit, and honest `pending-upstream-fetch` (or pinned commit SHA + SHA-256 checksum once fetched).
- `skills/unslop/SKILL.md` contains zero project-specific contamination, zero blanket aesthetic bans, zero automated screenshot diffing, and explicit CC BY 4.0 attribution.
- `scripts/validate.py` reports zero broken links, zero provenance violations, and zero local filesystem paths across `vendor/unslop/` and `skills/unslop/`.
