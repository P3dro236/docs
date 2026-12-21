---
id: skill.gap-analysis
title: Canonical Coverage Mapping and Gap Analysis
kind: skill
status: active
version: 0.1.0
owner: role.maintainer
aliases: [skill-gap-analysis, coverage-mapping]
tags: [maintenance, coverage, gap-analysis, cataloging, research]
depends_on: [core.context-engineering, maintenance.validation-checklist, role.maintainer]
related: [workflow.research-import, skill.improve, skill.source-review, skill.import-validation]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Canonical Coverage Mapping and Gap Analysis

## Trigger and Exclusions

- **Trigger**: Mapping existing local material or library contents against canonical `docs` IDs (`workflow.research-import`, `skill.improve`), scoping a Phase 2 research backlog, or verifying whether a proposed new topic already exists under another ID or alias.
- **Exclusions**:
  - Do NOT fabricate placeholder articles or thin stubs merely to mark a missing topic as `covered`; honest `missing` and `partial` classifications are mandatory.
  - Do NOT import or copy raw third-party or private files during gap analysis; classify provenance first via [skill.source-review](../source-review/SKILL.md).

## Read Only These Prerequisites

- [core/context-engineering.md](../../core/context-engineering.md)
- [maintenance/validation-checklist.md](../../maintenance/validation-checklist.md)
- Current library catalog (`registry/catalog.json` / `registry/catalog.md` when generated) and baseline coverage ledger (`COVERAGE.csv` or target domain inventory)

## Inputs and Permissions

- **Required inputs**: Target canonical ID inventory and current library files (plus optional sanitized source inventory).
- **Host permissions needed**: Strictly `read-only` (file inspection plus optional `scripts/audit.py` / `scripts/duplicates.py`).

## Ordered Procedure and Decision Points

1. **Inventory existing canonical IDs and aliases**: Load all active IDs, `covers` lists, and aliases across `core/`, `agents/`, `commands/`, `workflows/`, `skills/`, `knowledge/`, `templates/`, `adapters/`, `integrations/`, `prompts/`, `maintenance/`, and `vendor/`.
2. **Classify every baseline ID honestly**:
   - **`covered`**: Complete, validated canonical artifact exists on disk satisfying its template and policy criteria.
   - **`partial`**: Real evidenced artifact exists on disk, but specific sections, references, or platform verifications remain incomplete and explicitly documented.
   - **`missing`**: Zero evidenced canonical artifact exists yet; queued cleanly for primary-source research or future authoring.
   - **`deferred` / `out-of-scope`**: Explicitly excluded by policy with recorded rationale.
3. **Identify evidenced additions outside the baseline**: Flag high-value owned local patterns or recurring operational needs absent from the baseline inventory and propose stable canonical IDs without colliding with existing IDs or aliases.
4. **Prioritize real gaps by impact**: Rank `missing` and `partial` items by reuse frequency, risk criticality (security/data/architecture before niche aesthetics), and dependency order, producing a clean handoff list for [skill.source-review](../source-review/SKILL.md) and research.

## Fallback When Tools Are Unavailable

- **No generated `registry/catalog.json` yet**: Scan YAML frontmatter across library directories directly (or run `python scripts/index.py --dry-run`) to build the live ID map before classifying gaps.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Reconciled coverage breakdown (`covered`, `partial`, `missing`, plus evidenced additions) citing exact verified file paths for every `covered`/`partial` row and prioritized research targets for `missing` rows.
- **Failure / stagnation behavior**: If an artifact claims `covered` in a ledger but does not exist or fails `scripts/validate.py`, downgrade it immediately to `missing` or `partial` and report the discrepancy.

## Local State Updates

- Updates coverage tracking records only when explicitly authorized inside a curation task.

## Related Knowledge and Sources

- Workflow & Maintenance: [workflows/research-import.md](../../workflows/research-import.md), [maintenance/validation-checklist.md](../../maintenance/validation-checklist.md)
- Skills: [skill.source-review](../source-review/SKILL.md), [skill.import-validation](../import-validation/SKILL.md), [skill.improve](../improve/SKILL.md)
- Provenance: `phase-0-spec` (`WORKFLOWS-INVENTORY.md`, `SKILLS-INVENTORY.md`, `MAINTENANCE.md`).
