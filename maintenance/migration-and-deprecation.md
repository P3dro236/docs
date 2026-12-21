---
id: maintenance.migration-and-deprecation
title: Migration, Deprecation, and Continuous Improvement
kind: maintenance
status: active
version: 0.1.0
aliases: [migration, deprecation, improve-policy]
tags: [maintenance, migration, deprecation, improve, vendor, benchmarks]
depends_on: [core.constitution, core.approvals, core.memory-policy, maintenance.versioning]
related: [root.changelog, area.vendor, template.source, maintenance.validation-checklist]
updated: 2026-12-21
---

# Migration, Deprecation, and Continuous Improvement

This document governs how `docs` evolves across versions, retires superseded identifiers, runs `/improve`, and handles third-party material and comparative skill evaluations.

## Deprecation Policy and Map

Before removing or renaming any canonical ID, command, template, or frontmatter field:

1. Mark the outgoing item `status: deprecated` in its YAML frontmatter for at least one minor release whenever practical.
2. Add an entry to the deprecation map below naming the deprecated ID, replacement ID, version deprecated, and planned removal version.
3. Document step-by-step migration instructions in [CHANGELOG.md](../CHANGELOG.md) and in this file under **Migration Notes**.
4. Never silently break or delete an approved local project override referencing an older ID; surface a clear warning in `/doctor` or `scripts/audit.py`.

### Active Deprecation Map

| Deprecated ID / Path | Replacement | Deprecated In | Planned Removal | Notes |
|---|---|---|---|---|
| *(none in `0.1.0`)* | — | — | — | Initial Phase 1 baseline |

## Migration Notes

### `0.1.0` (Initial Foundation)

- Canonical YAML frontmatter uses `kind` (replacing draft `type`) and `depends_on` (replacing draft `requires`) across all shared Markdown documents so `scripts/index.py` and `scripts/validate.py` enforce acyclic prerequisites deterministically.

## Continuous Improvement (`/improve`)

When running `/improve` on the shared `docs` library:

1. **Audit for defects and bloat**: Check for missing domains, duplicate or overlapping articles (`scripts/duplicates.py`), contradictory rules, stale official references, recurring engineering mistakes, and bloated startup context (`scripts/budget.py`).
2. **Apply general fixes on purpose branches**: Improve general, reusable library content directly under normal purpose-branch Git rules ([core/git-policy.md](../core/git-policy.md)).
3. **Research missing domains safely**: For absent topics, consult primary official sources using generic, sanitized queries and propose additions separately—never invent unverified claims.
4. **Protect store boundaries**: Keep project-specific lessons inside the project's `.agents/` directory until explicit user approval authorizes promoting a sanitized generalization into `docs`.
5. **Respect third-party licenses**:
   - Preserve intact licensed upstream originals under `vendor/` with full copyright and license notices ([templates/SOURCE.md](../templates/SOURCE.md)), keeping `docs`-specific behavior in a separate wrapper skill.
   - When redistribution rights are unavailable or uncertain, retain links and original guidance only rather than copying third-party text.

## Comparative Skill Evaluations (Private Only)

Comparative evaluations of skill effectiveness **must stay completely outside the shipped `docs` repository**:

- Run matched-task A/B evaluations (with and without a skill) only in isolated, private test workspaces.
- Measure acceptance pass rate, defects introduced, solution complexity, token consumption, elapsed time, and maintenance clarity.
- **Never ship** benchmark commands, evaluation harnesses, test fixtures, or comparative reports inside `docs`.
