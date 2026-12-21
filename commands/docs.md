---
id: command.docs
title: "Command: /docs"
kind: command
status: active
version: 0.1.0
owner: role.maintainer
target_skill: skill.docs
aliases:
  - "/docs"
depends_on:
  - area.core
  - role.maintainer
related:
  - skill.docs
  - role.architect
  - role.tech-lead
  - workflow.maintenance
  - workflow.research-import
tags:
  - documentation
  - links
  - maintenance
---

# /docs

## Command & Aliases

- **Canonical Command**: `/docs`
- **Aliases**: None
- **Plain-English Invocation**: "Reconcile documentation with the implementation", "Update project docs, links, and decisions", or "Sync README and ADRs with code."

## Primary Owner & Target Skill

- **Primary Owner**: [Maintainer](../agents/maintainer.md) (`role.maintainer`)
- **Target Skill**: `skill.docs`

## Preconditions & Scope Filter

- **Preconditions**: Implemented changes, updated ADRs/decisions, or stale documentation paths in the repository.
- **Scope Filter**: Reconcile documentation strictly against verified actual behavior and files in the repository. Keep all shared documentation in English, portable across platforms, and free of local filesystem paths, secrets, or personal material.

## Execution Steps

1. Announce `skill.docs` and inspect recent diffs, ADRs, `.agents/decisions/index.md`, `README.md`, `CHANGELOG.md`, and affected reference docs.
2. Identify documentation drift: outdated behavior descriptions, changed interfaces/CLI flags, superseded decisions not linked to replacements, broken relative links, or missing migration/deprecation notes.
3. Update affected Markdown files cleanly in English, keeping root entry files (`README.md`, `AGENTS.md`) concise and free of bulk reference material.
4. Refresh decision summaries while preserving superseded ADRs with explicit links to their replacements (see [Memory Policy](../core/memory-policy.md)).
5. Validate all relative Markdown links, canonical IDs, and registry indices (running `scripts/validate.py` and `scripts/index.py` when operating in the `docs` library and Python is available).
6. Confirm zero private paths, credentials, or unverified claims entered the updated documentation.

## Approval Gates

- Invoking `/docs` **never grants host permissions** or authorizes silent policy/contract changes—documentation must reflect approved decisions, not invent new ones.
- Deleting obsolete or deprecated documents requires explicit user approval and a deprecation note (see [Approvals](../core/approvals.md)).

## Exit Evidence

- **Current Links & Decisions**: Updated documentation diffs, verified link/validation check results, refreshed decision index/changelog entries, and list of any remaining unverified references.

## Fallback Behavior

- **Validation Script Unavailable (No Python)**: Manually verify every modified relative link, frontmatter block, and cross-reference, and disclose that automated validation was not executed.
- **Undocumented Behavioral Ambiguity**: Inspect the actual implementation first; if code and approved specs conflict, flag the discrepancy to the [Tech Lead](../agents/tech-lead.md) instead of guessing in docs.
