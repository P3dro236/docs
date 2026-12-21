---
id: area.integrations
title: Optional Integrations Area
kind: area
status: active
version: 0.1.0
aliases: [integrations, optional-tools]
tags: [area, integrations, fallback, least-privilege, tools]
depends_on: []
related:
  - integration.obsidian
  - integration.github
  - integration.mcp
  - integration.ci-cd
  - core.constitution
  - area.adapters
updated: 2026-12-21
---

# Optional Integrations

`integrations/` documents optional external tools and platforms that enhance engineering workflows when already available and authorized.

## Core Principles

1. **No integration is compulsory**: Every `docs` workflow must degrade cleanly with an honest fallback when an integration is unavailable, offline, or unauthorized.
2. **Least access**: Discover available capabilities first and request only the minimum read or write scope required for the current task.
3. **Zero unsolicited spend or permissions**: Never install a paid service, create external accounts, or expand external permissions merely because a skill references an optional tool ([core/approvals.md](../core/approvals.md)).
4. **Honest evidence recording**: Whenever an optional tool is unavailable, record affected verification items as `unavailable` or `unverified` rather than guessing or fabricating results.

## Integration Specifications

| Integration | Canonical ID | Purpose | Honest Fallback |
|---|---|---|---|
| [Obsidian](obsidian.md) | `integration.obsidian` | Graph exploration, backlinks, and visual navigation of Markdown notes | Standard relative Markdown links and generated `registry/` backlinks |
| [GitHub](github.md) | `integration.github` | Repository metadata, authorized remotes, branch protection checks, and user-requested PRs | Local Git workflow and pending remote action list |
| [MCP and External Tools](mcp.md) | `integration.mcp` | Documentation MCP/Context7, Playwright/browser tools, Figma, Database/Docker, and Sentry | Official versioned docs, local tests/manual checklists, supplied assets, config/migrations, and redacted local logs |
| [CI/CD](ci-cd.md) | `integration.ci-cd` | Automated validation pipelines, auto-deploy detection before pushes, and release checks | Local validation scripts, manual pre-push config inspection, and explicit release gates |
