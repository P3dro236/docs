---
id: command.improve
title: "Command: /improve"
kind: command
status: active
version: 0.1.0
owner: role.maintainer
target_skill: skill.improve
aliases:
  - "/improve"
depends_on:
  - area.core
  - role.maintainer
related:
  - skill.improve
  - skill.docs
  - skill.gap-analysis
  - skill.source-review
  - role.code-reviewer
  - workflow.maintenance
  - workflow.research-import
  - template.source
tags:
  - improvement
  - curation
  - library-maintenance
---

# /improve

## Command & Aliases

- **Canonical Command**: `/improve`
- **Aliases**: None
- **Plain-English Invocation**: "Audit and improve the docs library", "Find gaps, duplicates, or contradictions in docs", or "Propose general library improvements."

## Primary Owner & Target Skill

- **Primary Owner**: [Maintainer](../agents/maintainer.md) (`role.maintainer`)
- **Target Skill**: `skill.improve`

## Preconditions & Scope Filter

- **Preconditions**: Active `docs` library repository (clean branch or dedicated improvement purpose branch) and read access to catalog/coverage inventories.
- **Scope Filter**: Apply general library improvements directly ONLY under normal Git branch and validation rules (see [Maintenance](../maintenance/README.md) and [Memory Policy](../core/memory-policy.md)). Keep project-specific lessons local until explicitly approved for promotion. Never export private user material into research queries.

## Execution Steps

1. Announce `skill.improve` and inspect the `docs` library for:
   - Missing or uncovered domains (`skill.gap-analysis`).
   - Exact or semantic duplicates (`scripts/duplicates.py` when available).
   - Contradictions across policies, roles, commands, workflows, or knowledge notes (`scripts/audit.py`).
   - Stale official references, broken links, or bloated always-loaded context (`scripts/validate.py`, `scripts/budget.py`).
2. For absent general knowledge, research official primary sources using **sanitized, generic queries** (zero private user/project data), verifying provenance and redistribution rights (`skill.source-review`).
3. On a dedicated purpose branch (`chore/` or `docs/`), apply safe, validated improvements to general library content, preserving original licensed third-party material untouched under `vendor/` with attribution and separate wrappers (or using links + original guidance when redistribution is restricted).
4. Reconcile registry indices and docs ([/docs](./docs.md)), run full validation checks, and submit changes for independent [/review](./review.md).
5. Keep any comparative skill evaluation fixtures or benchmark results strictly outside the shipped library.
6. Separate applied validated improvements from remaining proposals requiring user decisions (such as project-lesson promotions, breaking contract updates, or deprecations).

## Approval Gates

- Invoking `/improve` **never grants host permissions**, bypasses Git branch/main-merge approvals, auto-promotes project-local lessons, or deletes deprecated files without explicit user approval (see [Approvals](../core/approvals.md)).

## Exit Evidence

- **Validated Changes & Remaining Proposals**: Summary of audited defects/gaps, validated improvement diffs on a purpose branch, validation/review evidence, and explicit list of remaining proposals awaiting user approval.

## Fallback Behavior

- **Offline Environment**: Complete all local structural, duplication, link, budget, and contradiction audits; mark external primary-source checks `unverified (offline)` and queue research proposals for an online session.
- **Restricted Third-Party License**: Never copy restricted text into the library; document cited official links and original guidance instead.
