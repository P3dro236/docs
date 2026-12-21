---
id: skill.update
title: Safe Pin-Aware Library Update and Rollback
kind: skill
status: active
version: 0.1.0
owner: role.maintainer
aliases: [skill-update, library-update-procedure]
tags: [maintenance, versioning, updates, pinning, rollback]
depends_on: [maintenance.versioning, maintenance.update-procedure, core.approvals, role.maintainer]
related: [command.update, workflow.maintenance, skill.doctor, skill.improve, area.scripts]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Safe Pin-Aware Library Update and Rollback

## Trigger and Exclusions

- **Trigger**: Explicit `/update`, session-start compatible update check (`maintenance/update-procedure.md`), or advancing a managed `docs` checkout to a newer verified release (`workflow.maintenance`).
- **Exclusions**:
  - NEVER silently overwrite dirty local work, unpushed local edits, or a project-pinned version (a project pin ALWAYS wins over automatic advancement).
  - NEVER execute newly fetched executable scripts or hooks blindly just because they arrived in an update—inspect executable/hook/permission diffs first.
  - NEVER silently modify approved local project decisions during a library update.

## Read Only These Prerequisites

- [maintenance/update-procedure.md](../../maintenance/update-procedure.md)
- [maintenance/versioning.md](../../maintenance/versioning.md)
- [maintenance/migration-and-deprecation.md](../../maintenance/migration-and-deprecation.md)
- Local `VERSION`, project pin in `.agents/state.md` (if any), and `scripts/update.py`

## Inputs and Permissions

- **Required inputs**: Managed `docs` clone path, optional project version pin, trusted upstream remote configuration, and current working-tree state.
- **Host permissions needed**: `read-only` + `local-git` fetch (requires network access only when querying a remote; offline mode falls back cleanly without failing work). Applying fast-forward requires `workspace-write` on a clean managed checkout.

## Ordered Procedure and Decision Points

1. **Resolve project pin first**: Inspect `.agents/state.md` for an explicit `docs` pin. If pinned, keep the selected version in a separate checkout/cache and do NOT advance the pinned project automatically; leave the shared default free to check compatible updates.
2. **Verify clean working tree and trusted origin**: Confirm the managed `docs` checkout has zero dirty files and points to the configured trusted upstream origin. On dirty files or branch divergence, preserve the last-known-good state and abort update safely.
3. **Fetch and inspect without mutating working copy**:
   - Run `python scripts/update.py --dry-run` (or read-only `git fetch` + semantic version/tag inspection).
   - Check `CHANGELOG.md` and `maintenance/migration-and-deprecation.md`: allow compatible patch/minor candidates cleanly; flag major breaking changes for explicit user review.
   - Explicitly inspect diffs to executable scripts (`scripts/`), hooks (`.agents/hooks.json`), and permissions before applying.
4. **Validate in isolation and fast-forward**:
   - Validate candidate integrity (`scripts/validate.py`) before switching.
   - Fast-forward the clean managed checkout only if validation passes; record the resolved revision/version in `.agents/state.md`.
5. **Preserve rollback path**: Record the exact previous validated tag/commit SHA so rollback is a single deterministic checkout/reset to the prior validated release if any post-update check via [skill.doctor](../doctor/SKILL.md) fails.

## Fallback When Tools Are Unavailable

- **Offline / network blocked / no remote configured**: Preserve last-known-good local `docs` checkout, record `update_check: offline-or-unavailable`, and report the exact reason without blocking normal work.
- **No session-start hooks available**: Run the check as the first bootstrap step and explicitly note that automatic enforcement depends on the host harness.
- **Python unavailable**: Perform read-only `git fetch --tags` and `git log`/`git diff` inspection manually per [maintenance/update-procedure.md](../../maintenance/update-procedure.md).

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Pin resolution result, verified upstream origin/release identity, hook/script diff inspection note, validation status, applied (or preserved) exact version/SHA, and explicit rollback revision.
- **Failure / stagnation behavior**: On network error, divergence, dirty tree, unverified origin, or failed validation, preserve last-known-good files untouched and report the exact failure reason.

## Local State Updates

- Records resolved `docs` version/SHA (or pin status) in `.agents/state.md`.

## Related Knowledge and Sources

- Maintenance: [maintenance/update-procedure.md](../../maintenance/update-procedure.md), [maintenance/versioning.md](../../maintenance/versioning.md), [maintenance/migration-and-deprecation.md](../../maintenance/migration-and-deprecation.md)
- Workflow & Skills: [workflows/maintenance.md](../../workflows/maintenance.md), [skill.doctor](../doctor/SKILL.md)
- Provenance: `phase-0-spec` (`MAINTENANCE.md`, `SKILLS-INVENTORY.md`).
