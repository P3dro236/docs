---
id: skill.docs
title: Documentation and Decision Reconciliation
kind: skill
status: active
version: 0.1.0
owner: role.maintainer
aliases: [skill-docs, docs-reconciliation]
tags: [documentation, links, adr, changelog, obsidian, maintenance]
depends_on: [core.language, core.memory-policy, maintenance.validation-checklist, role.maintainer]
related: [command.docs, workflow.maintenance, workflow.research-import, integration.obsidian, skill.doctor, skill.improve]
source_ids: [phase-0-spec, SRC-035]
updated: 2026-12-21
---

# Documentation and Decision Reconciliation

## Trigger and Exclusions

- **Trigger**: Explicit `/docs`, reconciling READMEs/guides/ADRs/CHANGELOG/inline public API docs with completed code changes, verifying relative links and frontmatter, or updating optional Obsidian project navigation after major milestones.
- **Exclusions**:
  - Do NOT fabricate undocumented runtime behavior or claim features that do not exist in the inspected revision.
  - Do NOT treat Obsidian Vault updates as mandatory for portable `docs` usage; Obsidian remains strictly optional per [integrations/obsidian.md](../../integrations/obsidian.md) (resolving `CNF-04`).
  - Do NOT leak secrets, credentials, `.env` dumps, or personal local filesystem paths into documentation.

## Read Only These Prerequisites

- [core/language.md](../../core/language.md)
- [maintenance/validation-checklist.md](../../maintenance/validation-checklist.md)
- [integrations/obsidian.md](../../integrations/obsidian.md) (only if optional Obsidian navigation is configured)
- Recent `git diff`, affected documentation files, ADRs, and `.agents/decisions/index.md`

## Inputs and Permissions

- **Required inputs**: Target code/library changes, affected documentation paths, and current decision/ADR log.
- **Host permissions needed**: `workspace-write` (to update documentation files) and optional local validator execution (`scripts/validate.py`, `scripts/index.py`).

## Ordered Procedure and Decision Points

1. **Audit doc-to-implementation drift**: Compare actual code, CLI flags, API contracts, schemas, directory layout, and approved ADRs against existing READMEs, architecture docs, and `CHANGELOG.md`.
2. **Reconcile documentation cleanly**:
   - Update only files materially affected by observed changes; write shared repository docs and public API explanations in crisp English per [core/language.md](../../core/language.md).
   - Preserve superseded ADRs with explicit bidirectional status/supersession links rather than erasing historical rationale.
   - Ensure all repository cross-references use portable relative Markdown links (never absolute filesystem paths or Obsidian-only syntax inside shared repos).
3. **Optional Obsidian navigation sync** (ONLY when user/project explicitly configures an Obsidian vault outside the shared clone, generalized from `SRC-035` per `CNF-04`):
   - Keep `.agents/` as canonical portable project state.
   - If optional Obsidian notes are maintained for the project, update only the relevant concise atomic topic note (`01-Core/`) and central Map of Content (`00 - MOC`) using clean YAML frontmatter and zero secrets or hardcoded shared-repo assumptions.
4. **Validate links, encoding, and registry**: Run `scripts/validate.py` (when working inside `docs`) or repository link/markdown checks to prove UTF-8 cleanliness, zero broken relative links, zero duplicate IDs, and zero leaked local paths/secrets.

## Fallback When Tools Are Unavailable

- **No automated link validator**: Manually inspect every added or edited relative link target against the filesystem and record that automated link scanning was unavailable.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: List of reconciled docs/ADRs/changelog entries verified against the actual revision, clean link/frontmatter validation output, and zero leaked secrets or personal paths.
- **Failure / stagnation behavior**: If documentation contradicts implementation and it is unclear which one is intended, do NOT guess—flag the mismatch to the Tech Lead or user before rewriting specs.

## Local State Updates

- Updates `.agents/decisions/index.md` if ADR links changed; optional external Obsidian notes updated only when configured.

## Related Knowledge and Sources

- Policies & Integrations: [core/language.md](../../core/language.md), [integrations/obsidian.md](../../integrations/obsidian.md), [maintenance/validation-checklist.md](../../maintenance/validation-checklist.md)
- Skills: [skill.doctor](../doctor/SKILL.md), [skill.improve](../improve/SKILL.md), [skill.learn](../learn/SKILL.md)
- Provenance: `phase-0-spec` (`SKILLS-INVENTORY.md`, `MAINTENANCE.md`, `MEMORY-POLICY.md`) + optional MOC/atomic-note hygiene normalized from owned `SRC-035` (`CNF-04`).
