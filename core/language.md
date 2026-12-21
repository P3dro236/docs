---
id: core.language
title: Language and Localization Policy
kind: policy
status: active
version: 0.1.0
aliases: [language, localization-policy, i18n-policy]
tags: [core, language, english, localization, records]
depends_on: [core.constitution]
related: [core.grill-me-policy, core.git-policy, template.interview]
updated: 2026-12-21
---

# Language and Localization Policy

The `docs` library separates repository portability from conversational ergonomics so shared engineering artifacts stay uniform across collaborators and tools while users interact naturally in their preferred language.

## Artifact Language Matrix

| Artifact Category | Required Language | Rule |
|---|---|---|
| Shared `docs` library files (`core/`, `skills/`, `knowledge/`, `workflows/`, `agents/`, `commands/`, `templates/`, `adapters/`, `integrations/`, `maintenance/`, `prompts/`, `registry/`) | English | Clear, idiomatic, portable English Markdown with no regional idioms that obscure technical meaning |
| Source code, identifiers, schemas, and public API docs | English | Use clear English names, types, docstrings, and comments explaining intent or constraints |
| Git commit messages | English | Atomic English Conventional Commits ([git-policy.md](git-policy.md)) |
| Agent-to-user conversation | User's language | Match the language the user uses in the session, including questions, explanations, status summaries, and approval prompts |
| Local interview records (`.agents/` interview logs) | Verbatim user language + English summary | Preserve quoted user answers verbatim (redacted for secrets) when exact phrasing matters, and record a normalized English interpretation beside each answer |
| Project-specific end-user UI copy and product locales | Product's target languages | Confirm launch languages and future localization requirements during discovery ([grill-me-policy.md](grill-me-policy.md)) |

## Handling Quoted Interview Answers

When conducting discovery (`/grill-me`) in a language other than English:

1. Ask questions and explain trade-offs in the user's language.
2. Record the user's verbatim answer (redacted if it contains secrets or sensitive personal data) in the local project interview log ([templates/INTERVIEW.md](../templates/INTERVIEW.md)).
3. Add a concise English interpretation in the adjacent column so downstream agents, plans, and ADRs remain consistently readable in English without losing original nuance.
4. Keep raw local interview logs inside the project's `.agents/` directory, never inside the shared `docs` clone.

## Approval Prompts and Diagnostics

- Templates and policies provide canonical approval-prompt phrasing in English; localize that phrasing cleanly into the user's language at runtime without weakening revision IDs, scope exclusions, or explicit confirmation language.
- Technical identifiers (canonical IDs, filenames, command names, Git branches, error codes, and control IDs such as OWASP ASVS or NIST SSDF references) remain verbatim and untranslated.
