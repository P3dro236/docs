---
id: workflow.maintenance
title: Library Update, Diagnostics & Continuous Improvement Workflow
kind: workflow
status: active
version: 0.1.0
owner: role.maintainer
skills:
  - skill.update
  - skill.doctor
  - skill.improve
  - skill.docs
depends_on:
  - area.core
  - role.maintainer
  - role.code-reviewer
  - command.update
  - command.doctor
  - command.improve
  - command.docs
related:
  - skill.update
  - skill.doctor
  - skill.improve
  - skill.docs
  - skill.learn
  - workflow.research-import
  - template.source
tags:
  - maintenance
  - updates
  - pins
  - versioning
  - curation
---

# Library Update, Diagnostics & Continuous Improvement Workflow

## Trigger & Scope

- **Trigger**: Session-start update check, periodic maintenance of the shared `docs` library, dependency/reference refresh, catalog audit, or applying approved improvements and version releases.
- **Expected Outcome**: Safe compatible update resolution honoring project pins, clean `/doctor` diagnostics, validated general library improvements on a purpose branch, and synchronized docs/registries/changelog.
- **Key Control**: **Honor project pins and original third-party licenses**; never overwrite dirty local work, never silently alter approved project decisions, and never promote project-local lessons without explicit approval.
- **Recorded Skips**: Skip `skill.improve` during routine read-only session-start update checks—run only `update -> doctor` unless maintenance improvement was requested.

## Entry Preconditions

- Local `docs` library checkout (and optional project pin configuration).
- Known Git status (clean checkout required before fast-forwarding updates; dedicated purpose branch required before authoring library improvements).
- **Blockers**: Dirty managed checkout blocks fast-forward updates; unverified upstream origin or modified executable hooks block automatic advancement.

## Ordered Stages with Owners & Skills

| Stage | Skill | Owner | Action & Output |
|---|---|---|---|
| 1 | `skill.update` ([/update](../commands/update.md)) | [Maintainer](../agents/maintainer.md) | Resolve project pin first (pin always wins, isolated in its own checkout/cache). If unpinned and online, fetch trusted upstream without overwriting local work, inspect `CHANGELOG.md`, hooks, and permissions, validate in isolation, and fast-forward only a clean managed checkout. |
| 2 | `skill.doctor` ([/doctor](../commands/doctor.md)) | [Maintainer](../agents/maintainer.md) | Verify adapters, registry indices, bindings, link integrity, and helper availability without printing secrets; distinguish `ok`, `unavailable`, and `failed`. |
| 3 | `skill.improve` ([/improve](../commands/improve.md)) | [Maintainer](../agents/maintainer.md) | Audit for missing domains, duplicates, contradictions, stale official references, recurring mistakes, and context bloat. Apply validated general improvements on a dedicated purpose branch; keep project-local lessons local until promotion approval; keep comparative evaluation fixtures outside the shipped library. |
| 4 | `skill.docs` ([/docs](../commands/docs.md)) | [Maintainer](../agents/maintainer.md) | Reconcile `README.md`, `CHANGELOG.md`, `VERSION` (SemVer), migration/deprecation notes, relative links, and deterministic registry outputs (`scripts/index.py` & `scripts/validate.py` when available), followed by independent [Code Reviewer](../agents/code-reviewer.md) inspection. |

## Explicit Approval Gates

- **Pin Override & Major Releases**: Advancing a pinned project or accepting a SemVer major contract/precedence change requires explicit user approval (see [Maintenance](../maintenance/README.md) and [Approvals](../core/approvals.md)).
- **Executable Hooks / Permissions**: Any upstream change touching executable hooks, scripts, or host permissions requires explicit review and approval—never run new code automatically just because it arrived in an update.
- **Project-Lesson Promotion**: Promoting a project-derived lesson from `/learn` into the shared `docs` clone requires explicit user approval and sanitization.
- **Main Merge & Deletion**: Merging maintenance branches to `main` and deleting deprecated files require explicit user approval.

## File Ownership & Parallelism Rules

- [Maintainer](../agents/maintainer.md) owns catalog indices, `VERSION`, `CHANGELOG.md`, `maintenance/`, and general library curation on dedicated `chore/` or `docs/` purpose branches.
- Third-party originals in `vendor/` remain untouched with full license/copyright notices; local guidance lives strictly in separate wrappers.

## Fallback Conditions

- **Offline, Network Error, Dirty Clone, or Validation Failure**: Preserve the last known good library state completely untouched and report the exact fallback reason cleanly.
- **No Session-Start Hooks in Host**: Make the update check the first bootstrap instruction and state honestly that automatic execution depends on the harness.
- **Python Unavailable**: Perform manual Markdown validation and registry checks, marking Python helpers `unavailable`.

## Exit Criteria & Evidence

- Recorded resolved library revision/pin status (or fallback reason) and rollback revision.
- Sanitized `/doctor` report showing zero `failed` checks and zero leaked secrets.
- Validated purpose-branch diff for any improvements, updated `CHANGELOG.md`/registry/links, independent review verdict, and separate list of remaining proposals awaiting user approval.

## Rollback & Recovery Path

- **Failed Update**: Keep the previous validated release active; roll back simply by checking out or selecting the previous validated release tag/commit.
- **Broken Maintenance Edit**: Fix or revert on the purpose branch without touching `main` or local project overrides (local overrides always survive library updates per [Memory Policy](../core/memory-policy.md)).
