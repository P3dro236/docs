---
id: area.scripts
title: Deterministic Python Helpers
kind: area
status: active
version: 0.1.0
depends_on: []
related:
  - area.core
  - area.adapters
  - area.registry
  - area.maintenance
---

# Deterministic Python Helpers

Optional, zero-dependency Python 3 standard-library helpers that automate deterministic library operations.

The `docs` library never requires Python at runtime: every workflow and installation procedure has a pure Markdown fallback. Use these helpers when Python 3 is available to guarantee repeatable, audited results.

## Shared Contracts

- **Runtime**: Python 3 standard library only (zero third-party packages).
- **Encoding & Paths**: UTF-8 everywhere (`encoding="utf-8"`), cross-platform `pathlib.Path`, explicit `--root` arguments.
- **Safety for modifying helpers** (`install.py`, `index.py`, `update.py`):
  - Validate destinations after symlink resolution (`resolve()`), rejecting path traversal and symlink escapes.
  - Back up affected files outside the target repository (or to an explicit `--backup-dir`).
  - Write files atomically (temporary file in target directory + `os.replace`) and report exact rollback steps.
  - Idempotent: a second identical run produces zero diff and zero duplicate managed blocks.
- **Output**: Human-readable summaries by default, plus `--json` for machine-readable output and `--dry-run` for previewing modifications.
- **Exit codes**:
  - `0`: Verified success.
  - `1`: Failed validation, check, or policy violation.
  - `2`: Blocked operation or invalid inputs (missing root, path traversal, malformed delimiters).
- **Privacy**: Helpers never print secrets, credentials, or environment tokens.

## Helper Inventory

| Helper | Canonical ID | Purpose | Modifies Files |
|---|---|---|---|
| [install.py](install.py) | `helper.install` | Merge managed adapter blocks without overwriting user instructions; prints manual Markdown fallback | Yes (`--dry-run` supported) |
| [index.py](index.py) | `helper.index` | Parse YAML frontmatter, derive forward/reverse links, resolve `covers` topics, record a content digest per entry, emit deterministic `registry/` files | Yes (`--dry-run` supported) |
| [validate.py](validate.py) | `helper.validate` | Validate frontmatter keys, unique IDs, relative links, contracts, vendor notices, `depends_on` cycles, secrets/paths, English prose, control characters, broken code spans, and LaTeX commands damaged by escape decoding | No |
| [duplicates.py](duplicates.py) | `helper.duplicates` | Group identical normalized SHA-256 hashes and suggest overlapping topics via Jaccard similarity (never deletes) | No |
| [graph.py](graph.py) | `helper.graph` | Derive topic dependency/link graph (Mermaid and JSON) and list unreachable notes from root entrypoints | No |
| [audit.py](audit.py) | `helper.audit` | Check coverage CSV gaps, stale references, conflicting frontmatter/status, and missing vendor notices with evidence; `--strict-release` also fails on `partial` | No |
| [budget.py](budget.py) | `helper.budget` | Estimate context token/character/word budget for selected files or startup set with labeled assumptions | No |
| [update.py](update.py) | `helper.update` | Resolve local `VERSION`, project pin file, and Git status while preserving dirty and offline clones | Dry-run default |
| [doctor.py](doctor.py) | `helper.doctor` | Diagnose Python, Git, adapters, registry, bindings, and validation; distinguishes `unavailable` from `failed` | No |

## Tests

Regression tests use only the standard library. `test_repository_content.py` checks the knowledge index, article size, source lists and review triggers of this checkout. `test_published_examples.py` extracts the examples from the retrieval, restore and fine-tuning articles and runs them with stubs and temporary files, without a network or a database (it skips the restore cases where Bash is missing). The other files use synthetic data:

```bash
python3 -m unittest discover -s scripts/tests
```

`content_sha256` in `registry/catalog.json` shows that an article changed since the last index run. It says nothing about quality.
