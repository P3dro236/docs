---
id: root.changelog
title: Changelog
kind: root
status: active
version: 0.1.0
aliases: [changelog]
tags: [release, versioning, history]
depends_on: []
related: [root.readme, maintenance.versioning, maintenance.migration-and-deprecation]
updated: 2026-12-21
---

# Changelog

All notable changes to the `docs` shared engineering library are documented in this file.

This project adheres to [Semantic Versioning](maintenance/versioning.md).

## [Unreleased]

### Added

- 151 knowledge articles and extensions to the first 11, indexed in [knowledge/README.md](knowledge/README.md) with a quickstart and a glossary.
- [Review triggers](maintenance/review-triggers.csv) for 135 volatile topics.
- Regression tests that run the published retrieval, restore and split examples.
- Checks for damaged text, duplicate covered topics, article size and source lists; content digests in the catalog; `audit.py --strict-release`.

### Fixed

- Worked examples in more than 60 articles, among them tenant isolation in hybrid retrieval, Next.js cache invalidation and Electron sandboxed preload.
- Three worked examples after an independent audit: hybrid retrieval checks current grants before each candidate limit, the restore drill accepts only a verified server and a database that it created, and the dataset split check finds shared groups and repeated inputs.
- Skills link the articles they need. They no longer say that existing articles are deferred.

## [0.1.0] - 2026-12-21

### Added

- **Root entry points**:
  - `VERSION` pinned to `0.1.0` as the initial Phase 1 foundation release.
  - [README.md](README.md) with repository overview, installation path, directory map, and optional Obsidian usage.
  - [AGENTS.md](AGENTS.md) thin always-loaded bootstrap entry point compliant with context-engineering limits.
- **Core policies (`core/`)**:
  - [Operating Constitution](core/constitution.md), [Portable Routing](core/routing.md), [Approval Gates](core/approvals.md), and [Language Policy](core/language.md).
  - [Context Engineering](core/context-engineering.md), [Memory Policy](core/memory-policy.md), [Git Policy](core/git-policy.md), [Quality Policy](core/quality-policy.md), [Security Policy](core/security-policy.md), [Design Policy](core/design-policy.md), [Grill Me Policy](core/grill-me-policy.md), and [Orchestration Policy](core/orchestration-policy.md).
- **Reusable templates (`templates/`)**:
  - All 14 canonical project and authoring templates (`START-HERE`, `INTERVIEW`, `ADR`, `OVERRIDE`, `TASK`, `CHECKPOINT`, `FINDING`, `PLAN`, `SKILL`, `KNOWLEDGE`, `PROJECT-CONSTITUTION`, `SOURCE`, `WORKFLOW`, `ROLE`) with clean frontmatter and zero user content.
- **Harness prompts (`prompts/`)**:
  - Working [Harness Installation Prompt](prompts/INSTALL-HARNESS.md) covering adapter discovery, managed-block merging, optional Python helpers, manual Markdown fallback, and verification.
  - [Session Recovery and Handoff Prompt](prompts/RECOVERY.md) for reconciling checkpoints, Git state, and active ownership across sessions.
- **Maintenance procedures (`maintenance/`)**:
  - [Versioning](maintenance/versioning.md), [Update Procedure](maintenance/update-procedure.md), [Migration and Deprecation](maintenance/migration-and-deprecation.md), and [Validation Checklist](maintenance/validation-checklist.md).
- **Optional integrations (`integrations/`)**:
  - Capability contracts, least-access rules, and honest fallbacks for [Obsidian](integrations/obsidian.md), [GitHub](integrations/github.md), [MCP and External Tools](integrations/mcp.md), and [CI/CD](integrations/ci-cd.md).
- **Operational catalog and tooling (Phase 1 foundation)**:
  - Role cards (`agents/`), user-facing command mappings (`commands/`), ordered workflows (`workflows/`), host adapters (`adapters/`), deterministic stdlib Python helpers (`scripts/`), curated skills and knowledge (`skills/`, `knowledge/`), and generated registry artifacts (`registry/`).

### Changed

- Established the canonical YAML frontmatter schema (`id`, `title`, `kind`, `status`, `version`, `aliases`, `tags`, `depends_on`, `related`, `updated`) across the shared library.

### Security

- Enforced repository hygiene rules prohibiting personal profiles, local project memory, absolute local filesystem paths, credentials, and comparative benchmark artifacts inside the shared clone.
