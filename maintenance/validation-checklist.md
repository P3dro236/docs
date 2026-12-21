---
id: maintenance.validation-checklist
title: Library Validation and Release Checklist
kind: maintenance
status: active
version: 0.1.0
aliases: [validation-checklist, release-checklist, verification-gates]
tags: [maintenance, validation, checklist, verification, hygiene, release]
depends_on: [core.constitution, core.quality-policy, core.security-policy, maintenance.versioning]
related: [area.scripts, area.registry, maintenance.update-procedure, prompt.install-harness]
updated: 2026-12-21
---

# Library Validation and Release Checklist

Run this checklist before promoting changes to `staging` or requesting approval to release a new version of `docs` to `main`. Never mark an unchecked item as verified.

## 1. Automated Static Checks (`scripts/`)

Run the optional deterministic Python 3 stdlib helpers (or perform the equivalent manual audit when Python is unavailable):

- [ ] **Catalog generation**: `scripts/index.py` runs cleanly with deterministic sorted output across `registry/` (`catalog.json`, `catalog.md`, `aliases.json`, `backlinks.json`).
- [ ] **Schema, ID, link, and cycle validation**: `scripts/validate.py` exits `0` with:
  - Required YAML frontmatter keys (`id`, `title`, `kind`, `status`) present on shared Markdown files.
  - Zero duplicate canonical IDs.
  - Zero dangling relative Markdown links and zero local absolute filesystem paths.
  - Zero dependency cycles in `depends_on` (`related` cycles remain allowed).
  - Directory contracts respected across all top-level folders.
- [ ] **Duplicate & overlap review**: `scripts/duplicates.py` reports no unintended duplicate content without justified canonical distinction.
- [ ] **Graph reachability**: `scripts/graph.py` confirms core entry points (`README.md`, `AGENTS.md`, `core/README.md`) reach active library sections without orphaned documents.
- [ ] **Context budget check**: `scripts/budget.py` verifies `AGENTS.md` remains thin, with no embedded code examples or full registry dumps.
- [ ] **Diagnostics**: `scripts/doctor.py` distinguishes `ok`, `unavailable`, and `failed` cleanly without printing secrets.

## 2. Hygiene, Language, and Provenance Gates

- [ ] **English portability**: All shared library files, code, comments, and commits are written in clear English.
- [ ] **Zero private or sensitive data**: Diff inspection confirms zero credentials, API tokens, private keys, environment secret files, personal profiles, real project memory, raw local discovery inventories, or local user home paths.
- [ ] **Third-party provenance**: Every vendored asset under `vendor/` has a verified upstream revision, verified redistribution license, untouched original content, and preserved notices ([templates/SOURCE.md](../templates/SOURCE.md)). Restricted or uncertain-license sources are reference-only.
- [ ] **No shipped benchmarks**: Zero internal comparative evaluation scripts, benchmark fixtures, or benchmark results appear in the repository.

## 3. Master Acceptance Scenarios (Disposable Fixtures)

Verify these end-to-end behaviors in isolated temporary fixtures before claiming a working library release:

- [ ] **Idempotent init**: Both a fresh clone and an existing project initialize cleanly; a second identical run preserves manual edits and creates zero duplicate managed blocks.
- [ ] **Adaptive Grill Me routing**: A bounded edit (such as a theme token color change) bypasses discovery; a new public product asks about audience, languages, budget, and scope before any code; reopening a session does not repeat answered questions.
- [ ] **Overrides and pinning**: A local architecture override in `.agents/decisions/overrides.md` survives a library update; a pinned project retains its selected release while the central clone advances.
- [ ] **Honest fallbacks**: A missing optional integration produces an honest fallback without fabricating evidence; a single session never claims an independent review.
- [ ] **Ownership and release gates**: Two tasks with intersecting write paths are sequenced; a production release with an unresolved finding remains blocked unless explicitly excepted by the user.
- [ ] **Catalog integrity**: Inventories and registry resolve without dangling identifiers, duplicate canonical targets, restricted originals, or personal material; uncovered coverage items are reported separately.

## 4. Release Sign-Off

- [ ] `VERSION` and `CHANGELOG.md` reflect the candidate release accurately.
- [ ] Combined checks pass on `staging`.
- [ ] Explicit user approval is obtained for the exact revision before merging `staging` into `main` or publishing release tags.
