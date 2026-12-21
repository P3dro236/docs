---
id: skill.import-validation
title: External Content Staging and Validation Gate
kind: skill
status: active
version: 0.1.0
owner: role.maintainer
aliases: [skill-import-validation, import-gate]
tags: [maintenance, validation, import, sanitization, quality-gate]
depends_on: [core.language, maintenance.validation-checklist, area.vendor, role.maintainer, skill.source-review]
related: [workflow.research-import, skill.gap-analysis, skill.improve, skill.doctor, skill.docs]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# External Content Staging and Validation Gate

## Trigger and Exclusions

- **Trigger**: Staging and validating normalized owned documents, primary-source research articles, or newly fetched licensed `vendor/` packages BEFORE accepting them into the `docs` repository (`workflow.research-import`, `skill.improve`).
- **Exclusions**:
  - NEVER accept external or researched files directly into `main` or bypass `scripts/validate.py`.
  - NEVER skip [skill.source-review](../source-review/SKILL.md) provenance/license verification prior to staging.
  - NEVER ship local personal paths, credentials, non-English prose in shared library files, or unverified claims disguised as official facts.

## Read Only These Prerequisites

- [maintenance/validation-checklist.md](../../maintenance/validation-checklist.md)
- [core/language.md](../../core/language.md)
- Approved provenance record from [skill.source-review](../source-review/SKILL.md) and staged candidate files

## Inputs and Permissions

- **Required inputs**: Candidate files staged for import (normalized Markdown or untouched licensed upstream package + `SOURCE.md` + notice file) and target `docs` paths.
- **Host permissions needed**: `workspace-write` on an isolated working branch (`docs/` or `chore/`) plus deterministic local validator execution (`scripts/validate.py`, `scripts/duplicates.py`, `scripts/graph.py`, `scripts/index.py`).

## Ordered Procedure and Decision Points

1. **Verify sanitization and schema compliance**:
   - Confirm clean UTF-8 without BOM and LF line endings.
   - Confirm complete YAML frontmatter (`id`, `title`, `kind`, `status`, `version`, `aliases`, `tags`, `depends_on`, `related`, `updated`) matching directory-to-kind contracts and unique canonical IDs.
   - Confirm zero raw local filesystem paths, zero secrets/tokens/keys, zero client/personal private data, and crisp idiomatic English prose per [core/language.md](../../core/language.md).
2. **Verify technical accuracy and conflict resolution**:
   - Confirm claims against official version-specific primary docs where applicable, marking incomplete sections honestly as `partial` or deferred rather than fabricating details.
   - Confirm every semantic conflict logged by [skill.source-review](../source-review/SKILL.md) is cleanly resolved in favor of `docs` `core/` policies.
   - For `vendor/` imports, verify untouched upstream checksums, exact pinned commit SHA, `SOURCE.md`, and intact `LICENSE`/`NOTICE`/`ATTRIBUTION.md`.
3. **Run deterministic automated gates**:
   - `python scripts/validate.py --root .` -> MUST report `0` errors across staged files (encoding, frontmatter, IDs, links, cycles, secrets, local paths, vendor notices, English prose).
   - `python scripts/duplicates.py --root .` -> MUST report `0` exact duplicates and reconcile any unintended topic overlap.
   - `python scripts/graph.py --root .` -> MUST report `0` cycles in `depends_on` and valid edges.
   - `python scripts/index.py --root . --dry-run --strict` -> MUST report `0` duplicate IDs or alias collisions.
4. **Accept or reject cleanly**: Merge validated files into the target curation branch and regenerate registry outputs (`scripts/index.py`) via [skill.docs](../docs/SKILL.md); reject or quarantine any candidate failing any gate with exact offending file, line, and rule.

## Fallback When Tools Are Unavailable

- **Python validators unavailable**: Perform manual line-by-line check against every item in [maintenance/validation-checklist.md](../../maintenance/validation-checklist.md), mark automated validator execution explicitly as `unverified`, and require automated validation before final release.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Literal passing outputs from `scripts/validate.py`, `scripts/duplicates.py`, `scripts/graph.py`, and `scripts/index.py --dry-run --strict`, confirmed sanitization & provenance linkage, and clear accepted vs. rejected file manifest.
- **Failure / stagnation behavior**: Reject any file with unresolved validation errors, broken relative links, duplicate IDs/aliases, cycles, leaked paths/secrets, or missing vendor notices; fix every error before re-running the gate.

## Local State Updates

- Updates target library files on the curation branch and refreshes `registry/` when integrated.

## Related Knowledge and Sources

- Maintenance & Workflow: [maintenance/validation-checklist.md](../../maintenance/validation-checklist.md), [workflows/research-import.md](../../workflows/research-import.md)
- Skills: [skill.source-review](../source-review/SKILL.md), [skill.gap-analysis](../gap-analysis/SKILL.md), [skill.doctor](../doctor/SKILL.md)
- Provenance: `phase-0-spec` (`WORKFLOWS-INVENTORY.md`, `MAINTENANCE.md`, `SKILLS-INVENTORY.md`).
