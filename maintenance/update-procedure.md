---
id: maintenance.update-procedure
title: Safe Update and Rollback Procedure
kind: maintenance
status: active
version: 0.1.0
aliases: [update-procedure, library-update, rollback]
tags: [maintenance, update, rollback, pin, hooks, safety]
depends_on: [core.constitution, core.git-policy, maintenance.versioning]
related: [prompt.install-harness, maintenance.validation-checklist, area.scripts]
updated: 2026-12-21
---

# Safe Update and Rollback Procedure

This procedure defines how harnesses and maintainers check for compatible `docs` releases at session start or on `/update` without overwriting local work or executing unreviewed code.

## Session-Start Check Policy

1. At the start of each session, automatically check the configured trusted upstream for compatible updates.
2. **Resolve any project pin first**. If the current workspace pins a specific `docs` release, resolve that pinned release from its separate checkout or cache and do **not** advance the project automatically.
3. Record the resolved release version and Git revision in the project's `.agents/state.md` (or `.agents/START-HERE.md`).
4. **Harnesses without session-start hooks**: Place this update check as the first bootstrap instruction in [AGENTS.md](../AGENTS.md) and report honestly that automatic enforcement depends on the host harness.

## Safe Update Steps

Run [scripts/update.py](../scripts/update.py) (defaulting to `--dry-run` inspection) or follow the equivalent manual Git steps:

1. **Pre-flight cleanliness check**: Inspect `git status` on the managed `docs` checkout. If uncommitted local modifications or untracked library edits exist, **stop and preserve the dirty checkout**; report the reason clearly instead of overwriting or stashing destructively.
2. **Fetch without overwriting**: Fetch refs from the configured trusted origin without touching the working tree. Verify remote origin URL and release tag/commit identity.
3. **Inspect executable and permission diffs**: Before fast-forwarding, inspect incoming changes to `scripts/`, `adapters/`, executable hooks, or permission-sensitive files. **Never execute newly arrived code or hooks merely because they arrived in an update.**
4. **Validate in isolation**: Verify frontmatter, links, IDs, and schema checks against the candidate revision (or an isolated temporary checkout) before applying.
5. **Fast-forward only**: Advance a clean managed checkout using fast-forward (`git merge --ff-only`) only when compatible with SemVer rules and the resolved pin.
6. **Check volatile topics**: Compare tool and standard releases since the article's `updated` date with [review-triggers.csv](review-triggers.csv). For each change event that happened, run the listed retest and update the article, its `updated` date and the row together. The version basis was recorded during research on 2026-12-21; confirm it at the source before you rely on it.
7. **Re-index if needed**: Confirm `registry/` matches the updated revision.

## Failure and Offline Behavior

On any of the following conditions, **preserve the last known good local checkout** and report the exact status without failing destructively:

- Network unavailable or upstream unreachable (offline session).
- Diverged local branch history (never force-reset or overwrite).
- Dirty working tree in the `docs` clone.
- Failed validation checks or unreviewed changes to executable scripts/hooks.
- Incompatible major version bump requiring explicit migration review.

## Rollback Procedure

To roll back a problematic `docs` update:

1. Identify the last known good release tag or commit SHA from `.agents/state.md` or Git reflog/tags.
2. Switch the managed checkout (or project pin) back to that validated release revision.
3. Re-run `/doctor` (or [scripts/doctor.py](../scripts/doctor.py)) to confirm adapters, registry, and bindings are healthy.
4. Record the rollback reason in local project state (and open a library issue or fix branch if the regression is general).
