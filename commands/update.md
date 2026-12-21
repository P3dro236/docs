---
id: command.update
title: "Command: /update"
kind: command
status: active
version: 0.1.0
owner: role.maintainer
target_skill: skill.update
aliases:
  - "/update"
depends_on:
  - area.core
  - role.maintainer
related:
  - skill.update
  - skill.doctor
  - workflow.maintenance
tags:
  - update
  - versioning
  - pins
  - maintenance
---

# /update

## Command & Aliases

- **Canonical Command**: `/update`
- **Aliases**: None
- **Plain-English Invocation**: "Check for compatible docs library updates", "Resolve project pin and update safely", or "Update the shared docs checkout without overwriting local work."

## Primary Owner & Target Skill

- **Primary Owner**: [Maintainer](../agents/maintainer.md) (`role.maintainer`)
- **Target Skill**: `skill.update`

## Preconditions & Scope Filter

- **Preconditions**: Local `docs` library checkout (or pinned cache), optional project pin file, and optional network access to the configured trusted upstream remote.
- **Scope Filter**: Always resolve the **project pin first** (see [Maintenance](../maintenance/README.md)). A pin always wins over automatic advancement; keep pinned releases in a separate checkout/cache so the shared default remains free to advance.

## Execution Steps

1. Announce `skill.update` and read the current library `VERSION`, Git working-tree status, configured trusted upstream origin, and any active project pin.
2. Verify the working tree is clean before any fast-forward operation; never overwrite dirty local files or silently change approved project decisions.
3. Resolve the target release:
   - If a project pin is set, verify the pinned revision/tag without advancing past the pin.
   - If unpinned, fetch metadata from the trusted upstream without modifying the working tree, verify origin and release identity, and select the latest compatible SemVer release (reviewing `CHANGELOG.md`, migration notes, and any changes to executable hooks or permissions).
4. Validate candidate changes in isolation (running `scripts/validate.py` and `scripts/doctor.py` when Python is available) before fast-forwarding a clean managed checkout.
5. Record the resolved revision in project state and never automatically execute newly fetched code simply because it arrived in an update.

## Approval Gates

- Invoking `/update` **never grants host permissions**, bypasses a project pin, overwrites local edits, or auto-executes new hooks/scripts.
- Advancing past a project pin, accepting a major-version contract change, or adopting modified executable hooks/permissions requires explicit user approval.

## Exit Evidence

- **Selected Revision or Fallback Reason**: Resolved library version/commit hash, pin status, validation result, rollback revision (previous validated release), or exact fallback reason if preserved unchanged.

## Fallback Behavior

- **Offline, Network Failure, Dirty Clone, Diverged History, or Failed Validation**: Preserve the last known good library state completely untouched, report the exact reason (distinguishing offline/unavailable from validation failure), and document the rollback revision if an update was staged.
- **No Automatic Session Hook in Host**: Instruct the harness to run this check as the first bootstrap step and report honestly that automatic enforcement depends on the host harness.
