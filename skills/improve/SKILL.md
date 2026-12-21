---
id: skill.improve
title: Library Continuous Improvement and Coverage Audit
kind: skill
status: active
version: 0.1.0
owner: role.maintainer
aliases: [skill-improve, library-improvement]
tags: [maintenance, curation, quality, gap-analysis, research, governance]
depends_on: [maintenance.validation-checklist, core.approvals, core.memory-policy, role.maintainer, skill.gap-analysis, skill.source-review, skill.import-validation]
related: [command.improve, workflow.maintenance, workflow.research-import, skill.doctor, skill.docs, skill.learn]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Library Continuous Improvement and Coverage Audit

## Trigger and Exclusions

- **Trigger**: Explicit `/improve`, periodic library curation (`workflow.maintenance`), auditing `docs` for missing domains, duplicates, contradictions, stale official references, recurring mistakes, or unnecessary context bloat.
- **Exclusions**:
  - NEVER export private user data, client names, credentials, or local project specifics into external research queries or shared `docs` commits.
  - NEVER promote project-specific lessons into shared `docs` without explicit user promotion approval ([skill.learn](../learn/SKILL.md)).
  - NEVER ship comparative skill evaluation benchmarks, fixtures, or benchmark reports inside the shipped `docs` library per [core/constitution.md](../../core/constitution.md) and `MAINTENANCE.md` (keep evaluation harnesses strictly in isolated external test workspaces).
  - NEVER commit unverified third-party prose without verified license and attribution ([skill.source-review](../source-review/SKILL.md)).

## Read Only These Prerequisites

- [maintenance/validation-checklist.md](../../maintenance/validation-checklist.md)
- [maintenance/versioning.md](../../maintenance/versioning.md)
- [workflows/maintenance.md](../../workflows/maintenance.md)
- Output of [skill.doctor](../doctor/SKILL.md), `scripts/duplicates.py`, `scripts/budget.py`, and `scripts/audit.py`

## Inputs and Permissions

- **Required inputs**: Target `docs` library root, optional focus area (coverage gaps, staleness, duplication, context bloat, or approved promoted lessons).
- **Host permissions needed**: `read-only` during audit; `workspace-write` + `local-git` on a `chore/` or `docs/` branch from `staging` for safe general library improvements; optional authorized network access only for sanitized primary-source official documentation checks.

## Ordered Procedure and Decision Points

1. **Audit library health systematically**:
   - Run [skill.doctor](../doctor/SKILL.md), `scripts/duplicates.py`, `scripts/budget.py`, and `scripts/audit.py` to surface broken links, duplicate/overlapping content, oversized startup context, stale references, and unverified vendor notices.
   - Run [skill.gap-analysis](../gap-analysis/SKILL.md) to identify missing or partial canonical topics.
   - Check for semantic contradictions across `core/`, `agents/`, `commands/`, `workflows/`, `skills/`, and `knowledge/`.
2. **Partition findings into safe direct improvements vs. gated proposals**:
   - **Direct general library fixes** (normal branch rules): Fix broken relative links, eliminate real contradictions/duplication, trim unnecessary startup context, clarify ambiguous procedures, and refresh stale verified official citations.
   - **Research-backed new additions**: For absent domain knowledge, research primary official sources using strictly sanitized queries, verify provenance/licensing via [skill.source-review](../source-review/SKILL.md), stage and validate via [skill.import-validation](../import-validation/SKILL.md), and propose new additions clearly.
   - **Breaking contract / precedence / project-promotion changes**: Pause and obtain explicit user approval before modifying core precedence, removing public IDs, or importing project-local lessons.
3. **Preserve third-party licensing boundaries**: Retain licensed originals untouched under `vendor/` with attribution and separate wrappers under `skills/`; use official links + original synthesis whenever redistribution is unavailable.
4. **Validate and update metadata**: Re-run `scripts/validate.py`, `scripts/duplicates.py`, and `scripts/index.py` (when regenerating registry), update `CHANGELOG.md` and semantic `VERSION` if releasing, and reconcile docs via [skill.docs](../docs/SKILL.md).

## Fallback When Tools Are Unavailable

- **Offline / no network access**: Complete internal contradiction, duplicate, link, and context-budget improvements locally, and log absent domain topics cleanly in the gap backlog for later primary-source research rather than fabricating domain prose.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Summary separating applied validated general improvements (with green `scripts/validate.py` / `scripts/doctor.py` proof) from remaining research proposals or gated items awaiting approval, with zero benchmark fixtures shipped inside the repo.
- **Failure / stagnation behavior**: Never force unverified external content into `docs` to inflate coverage numbers; leave unverified gaps honestly recorded as `missing` or `partial`.

## Local State Updates

- Updates `CHANGELOG.md` (when material), registry outputs (when refreshed), and `.agents/state.md` if tracked inside a maintenance branch.

## Related Knowledge and Sources

- Maintenance & Workflows: [maintenance/validation-checklist.md](../../maintenance/validation-checklist.md), [workflows/maintenance.md](../../workflows/maintenance.md), [workflows/research-import.md](../../workflows/research-import.md)
- Skills: [skill.gap-analysis](../gap-analysis/SKILL.md), [skill.source-review](../source-review/SKILL.md), [skill.import-validation](../import-validation/SKILL.md), [skill.doctor](../doctor/SKILL.md)
- Provenance: `phase-0-spec` (`MAINTENANCE.md`, `SKILLS-INVENTORY.md`, `WORKFLOWS-INVENTORY.md`).
