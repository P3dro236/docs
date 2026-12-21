---
id: maintenance.versioning
title: Semantic Versioning and Project Pinning
kind: maintenance
status: active
version: 0.1.0
aliases: [versioning, semver, pinning]
tags: [maintenance, versioning, semver, pins, releases]
depends_on: [core.constitution, core.memory-policy, core.git-policy]
related: [root.changelog, maintenance.update-procedure, maintenance.migration-and-deprecation]
updated: 2026-12-21
---

# Semantic Versioning and Project Pinning

The `docs` repository tracks released behavior using [Semantic Versioning (SemVer)](https://semver.org/) recorded in [VERSION](../VERSION) and documented in [CHANGELOG.md](../CHANGELOG.md).

## Version Number Semantics (`MAJOR.MINOR.PATCH`)

| Bump Type | When to Increment | Compatibility Guarantee |
|---|---|---|
| `PATCH` (`0.1.x`) | Clarifications, typo fixes, bug fixes in scripts/adapters, corrected official documentation citations, or non-breaking wording refinements | Fully compatible with existing project overrides, adapters, and command invocations |
| `MINOR` (`0.x.0`) | New compatible knowledge articles, skills, optional adapters, non-breaking commands, templates, or additive frontmatter fields | Existing contracts, canonical IDs, and precedence rules remain valid |
| `MAJOR` (`x.0.0`) | Breaking changes to canonical IDs, frontmatter schema, authority precedence, approval gates, or adapter contracts | Requires explicit migration notes and deprecation map entries in [migration-and-deprecation.md](migration-and-deprecation.md) |

The initial Phase 1 foundation release is standardized at `0.1.0`.

## Release Recording Rules

1. Update [VERSION](../VERSION) with the exact bare SemVer string (for example, `0.1.0`).
2. Add a dated release entry to [CHANGELOG.md](../CHANGELOG.md) summarizing added, changed, deprecated, removed, fixed, and security-relevant updates.
3. Regenerate the catalog via `scripts/index.py` and run full validation (`scripts/validate.py` and [validation-checklist.md](validation-checklist.md)) before promoting to `staging` or requesting `main` merge approval.
4. Never silently alter approved decisions inside consumer projects when releasing a new library version.

## Project Pinning

Projects may float on the developer's central `docs` clone or pin an exact release version or commit revision (for example, in `.agents/docs-pin.json` or `.agents/START-HERE.md`):

- **Pin precedence**: A project pin always wins over automatic advancement during session start or `/update`.
- **Isolated pinned checkout**: Keep pinned releases in a separate checkout or local cache directory so the developer's central default `docs` clone remains free to advance for unpinned projects.
- **State tracking**: Record the resolved `docs` version and revision SHA inside the project's `.agents/state.md` or `.agents/START-HERE.md`.
- **Override survival**: Local overrides in `.agents/decisions/overrides.md` persist across library updates; revisit an override only when its recorded `library version at creation` or revisit trigger indicates review is needed.
