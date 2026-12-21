---
id: control.versioning
title: Versioning and Pinning Control Record
kind: control
status: active
version: 0.1.0
aliases: [versioning-control, pinning-control]
tags: [control, versioning, semver, pinning, updates, rollback]
depends_on: [maintenance.versioning, maintenance.update-procedure]
related: [root.agents, area.maintenance, area.scripts]
updated: 2026-12-21
---

# Control: Versioning and Pinning (`control.versioning`)

Verifies that `docs` releases follow Semantic Versioning, that pinned projects keep their selected release isolated from automatic advancement, and that session-start updates never overwrite dirty work or execute unreviewed code.

## Canonical Implementation Map

| Responsibility | Canonical File | Section / Anchor |
|---|---|---|
| Machine-readable current release | [VERSION](../VERSION) | Single bare SemVer string (`0.1.0`) |
| SemVer policy and project pinning contract | [maintenance/versioning.md](../maintenance/versioning.md) | `Version Number Semantics`, `Release Recording Rules`, `Project Pinning` |
| Session-start check, safe fast-forward, and rollback | [maintenance/update-procedure.md](../maintenance/update-procedure.md) | `Session-Start Check Policy`, `Safe Update Steps`, `Failure and Offline Behavior`, `Rollback Procedure` |
| Bootstrap session-start instruction | [AGENTS.md](../AGENTS.md) | `Session Start Order` |
| Deterministic pin/update helper | [scripts/update.py](../scripts/update.py) | Pin inspection, dry-run default, offline/dirty clone preservation |

## Verification Criteria

1. **Valid SemVer baseline**: [VERSION](../VERSION) contains a valid bare SemVer value (`0.1.0`) matching the latest section in [CHANGELOG.md](../CHANGELOG.md) and frontmatter `version` metadata.
2. **Pin precedence**: A pinned project (via `.agents/docs-pin.json` or `.agents/START-HERE.md`) retains its pinned release in an isolated checkout or cache while allowing the central default clone to advance independently.
3. **Safe failure modes**: Offline sessions, diverged branches, dirty working trees, and failed checks preserve the last known good checkout and report exact status without destructive resets (`scripts/update.py`).
4. **No unreviewed execution**: Incoming updates touching `scripts/`, `adapters/`, or executable hooks are inspected before applying and never executed automatically merely upon arrival.
5. **Reversible rollback**: Switching back to the prior validated release tag/SHA followed by `/doctor` restores a known good state.
