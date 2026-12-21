---
id: control.language
title: Language Policy Control Record
kind: control
status: active
version: 0.1.0
aliases: [language-control]
tags: [control, language, english, localization, validation]
depends_on: [core.language, core.constitution]
related: [root.agents, core.git-policy, core.grill-me-policy, template.interview, area.scripts]
updated: 2026-12-21
---

# Control: Language Discipline (`control.language`)

Verifies that shared library files, source code, technical comments, and Conventional Commits remain portable English while agent conversations match the user's language and local interview logs preserve verbatim answers alongside English summaries.

## Canonical Implementation Map

| Responsibility | Canonical File | Section / Anchor |
|---|---|---|
| Always-loaded language directive | [AGENTS.md](../AGENTS.md) | `Language Rule` |
| Artifact language matrix and interview handling | [core/language.md](../core/language.md) | `Artifact Language Matrix`, `Handling Quoted Interview Answers`, `Approval Prompts and Diagnostics` |
| Constitutional rule | [core/constitution.md](../core/constitution.md) | `6. Language Discipline` |
| English Conventional Commits rule | [core/git-policy.md](../core/git-policy.md) | `Staging, Validation, and Atomic Commits` |
| Resumable verbatim + English interview record | [templates/INTERVIEW.md](../templates/INTERVIEW.md) | `Question and Answer Ledger` |
| Automated UTF-8 and English prose validation | [scripts/validate.py](../scripts/validate.py) | `encoding.utf8` and English-language heuristic checks |

## Verification Criteria

1. **Shared clone in English**: Every Markdown file in the shared `docs` repository is clean UTF-8 (no BOM) written in idiomatic English (`python scripts/validate.py --root .`).
2. **Localized user interaction**: Prompts and runtime policies (`prompts/INSTALL-HARNESS.md`, `prompts/RECOVERY.md`, `core/grill-me-policy.md`) instruct agents to respond in the user's language while preserving untranslated canonical IDs, command names, and technical control codes.
3. **Verbatim interview preservation**: Local project interview logs keep redacted verbatim user answers in the user's language paired with normalized English interpretations in `.agents/` only—never inside the shared `docs` clone.
4. **English commits**: Git commit messages follow English Conventional Commits.
