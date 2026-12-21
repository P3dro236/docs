---
id: skill.doctor
title: Library, Adapter, and Registry Diagnostics
kind: skill
status: active
version: 0.1.0
owner: role.maintainer
aliases: [skill-doctor, health-diagnostics]
tags: [maintenance, diagnostics, validation, adapters, registry, security-hygiene]
depends_on: [core.constitution, maintenance.validation-checklist, role.maintainer]
related: [command.doctor, workflow.installation, workflow.maintenance, skill.install-discovery, skill.update, area.scripts, area.adapters]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Library, Adapter, and Registry Diagnostics

## Trigger and Exclusions

- **Trigger**: Explicit `/doctor`, immediately after installation (`workflow.installation`), after library updates (`workflow.maintenance`), or whenever suspecting broken links, malformed managed blocks, adapter drift, duplicate IDs, dependency cycles, or registry staleness.
- **Exclusions**:
  - Strictly read-only diagnostic pass: NEVER auto-modify files, delete duplicates, or overwrite configs inside `/doctor`; report exact findings and minimal remediation steps instead.
  - NEVER print raw secrets, tokens, `.env` contents, or unredacted credential URLs in diagnostic output.

## Read Only These Prerequisites

- [maintenance/validation-checklist.md](../../maintenance/validation-checklist.md)
- [scripts/README.md](../../scripts/README.md)
- [adapters/README.md](../../adapters/README.md)

## Inputs and Permissions

- **Required inputs**: Target `docs` library root and optional project workspace / host adapter targets to inspect.
- **Host permissions needed**: Strictly `read-only` (file checks plus running deterministic read-only helpers `scripts/doctor.py`, `scripts/validate.py`, `scripts/duplicates.py`, `scripts/graph.py`, `scripts/budget.py`, `scripts/audit.py`).

## Ordered Procedure and Decision Points

1. **Run deterministic diagnostic helpers** (when Python 3 is available):
   - `python scripts/doctor.py --root .` — check library structure, `VERSION`, adapter templates, managed-block health, and detected host CLIs without mutating anything.
   - `python scripts/validate.py --root .` — verify UTF-8 encoding, YAML frontmatter keys, unique canonical IDs, directory-to-kind contracts, relative Markdown links, acyclic `depends_on` graph, `vendor/` notices, English prose heuristic, and zero leaked secrets/local paths/`.env` files.
   - `python scripts/duplicates.py --root .` and `python scripts/graph.py --root .` — spot exact duplicates, high-overlap topics, or dangling/cyclic graph edges.
   - `python scripts/index.py --root . --dry-run --strict` — verify registry artifacts (`registry/catalog.json`, `aliases.json`, `backlinks.json`, `catalog.md`) are fresh with zero alias collisions.
2. **Audit adapter and binding health**: Check installed host entry files (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursor/rules/docs.mdc`, `.github/copilot-instructions.md`) for intact managed-block delimiters, valid relative paths, and preserved user instructions outside managed blocks.
3. **Classify diagnostic findings cleanly**: Group output into `pass`, `warning`, `error`, and `unverified` (for undetected harnesses or unavailable tools), citing exact file paths, line numbers, rule IDs, and concrete repair commands.
4. **Sanitize all output**: Redact any credentials in remote URLs and never echo matched secret strings.

## Fallback When Tools Are Unavailable

- **Python unavailable**: Perform manual checklist verification against [maintenance/validation-checklist.md](../../maintenance/validation-checklist.md) (check `VERSION`, `AGENTS.md`, managed blocks, sample links, `vendor/` notices, absence of `.env`) and mark automated full-graph/encoding scans explicitly as `unverified`.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Complete sanitized diagnostic report covering structure, validator results, adapter/managed-block health, registry freshness, detected vs. unverified harnesses, and exact repair steps for any failure.
- **Failure / stagnation behavior**: Exit non-zero/failed on any `error` (broken links, duplicate IDs, cycles, missing vendor notices, leaked local paths/secrets, malformed managed blocks) and block release/update completion until fixed and re-run cleanly.

## Local State Updates

- None (strictly read-only).

## Related Knowledge and Sources

- Maintenance & Scripts: [maintenance/validation-checklist.md](../../maintenance/validation-checklist.md), [scripts/README.md](../../scripts/README.md), [adapters/README.md](../../adapters/README.md)
- Workflows & Skills: [workflows/installation.md](../../workflows/installation.md), [workflows/maintenance.md](../../workflows/maintenance.md), [skill.update](../update/SKILL.md)
- Provenance: `phase-0-spec` (`INSTALLATION.md`, `MAINTENANCE.md`, `SKILLS-INVENTORY.md`).
