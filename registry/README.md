---
id: area.registry
title: Registry and Control Mapping Area
kind: area
status: active
version: 0.1.0
aliases: [registry, catalog, control-registry]
tags: [area, registry, catalog, aliases, backlinks, controls]
depends_on: []
related:
  - control.core-routing
  - control.language
  - control.approvals
  - control.versioning
  - control.changelog
  - control.provenance
  - control.unslop-wrapper
  - control.installer-prompt
  - core.context-engineering
  - area.scripts
updated: 2026-12-21
---

# Registry and Control Mapping

`registry/` is the canonical discovery index and control verification directory for the `docs` shared engineering library.

It combines two complementary layers:

1. **Deterministic generated catalog artifacts** produced by [scripts/index.py](../scripts/index.py) from YAML frontmatter across the repository.
2. **Canonical control records** (`control.*`) mapping mandatory architectural guarantees to their live implementation files, automated checks, and manual verification criteria.

## Generated Catalog Artifacts

Run `python scripts/index.py --root .` after adding, renaming, or updating library documents to regenerate deterministic, sorted registry files:

| Artifact | Purpose |
|---|---|
| `registry/catalog.json` | Machine-readable catalog of every canonical `id`, `title`, `kind`, `status`, `version`, `aliases`, `relative_path`, `depends_on`, and `related` fields |
| `registry/catalog.md` | Human- and Markdown-harness-readable index organized by `kind` and canonical `id` |
| `registry/aliases.json` | Deterministic lookup table mapping command aliases and search aliases to canonical IDs |
| `registry/backlinks.json` | Generated reverse-link graph derived from canonical forward relations (`depends_on`, `related`, and relative Markdown links) |

Validate catalog invariants with [scripts/validate.py](../scripts/validate.py):

- Every canonical `id` is unique across the repository.
- Every relative Markdown link resolves to a real file inside the repository.
- `depends_on` forms a strict directed acyclic graph (DAG); mutual cycles in `related` remain valid.
- Zero personal paths, credentials, or non-UTF-8 files enter the shared library.

## Source Attribution and Provenance

Third-party upstream assets are never mixed with local wrappers:

- Licensed untouched originals and notices live isolated under [vendor/README.md](../vendor/README.md), documented with [templates/SOURCE.md](../templates/SOURCE.md).
- Provenance enforcement and wrapper boundaries are tracked in [provenance.md](provenance.md) (`control.provenance`) and [unslop-wrapper.md](unslop-wrapper.md) (`control.unslop-wrapper`).

## Control Records Index

| Control File | Canonical ID | Verified Guarantee |
|---|---|---|
| [core-routing.md](core-routing.md) | `control.core-routing` | Thin bootstrap, portable Markdown-only routing, alias resolution, skill announcement, and precedence |
| [language.md](language.md) | `control.language` | English shared library/code/commits, localized conversation, and verbatim-plus-English interview records |
| [approvals.md](approvals.md) | `control.approvals` | Explicit user approval gates bound to exact revisions; commands grant no permissions or gate bypasses |
| [versioning.md](versioning.md) | `control.versioning` | Semantic Versioning (`VERSION`), project pin precedence, safe updates, and rollback |
| [changelog.md](changelog.md) | `control.changelog` | Dated release changelog (`CHANGELOG.md`), deprecation mapping, and migration notes |
| [provenance.md](provenance.md) | `control.provenance` | Third-party licensing, attribution notices, vendor isolation, and exclusion of uncertain-rights copies |
| [unslop-wrapper.md](unslop-wrapper.md) | `control.unslop-wrapper` | Task-first Unslop wrapper separated from CC BY 4.0 upstream attribution; no blanket bans or screenshot diffing |
| [installer-prompt.md](installer-prompt.md) | `control.installer-prompt` | Harness-first installation, managed-block idempotency, external backups, manual fallback, and `/doctor` checks |
