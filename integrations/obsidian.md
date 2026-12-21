---
id: integration.obsidian
title: Obsidian Optional Navigation Integration
kind: integration
status: active
version: 0.1.0
aliases: [obsidian, obsidian-integration]
tags: [integration, obsidian, markdown, links, backlinks]
depends_on: [core.context-engineering, core.memory-policy]
related: [root.readme, area.registry, area.integrations]
updated: 2026-12-21
---

# Obsidian Integration (Optional)

Obsidian can optionally open the `docs` repository (or a project's `.agents/` folder) to visualize topic graphs, browse frontmatter properties, and traverse reverse links. Obsidian is never required to read, edit, or execute `docs`.

## Required Access

- **Access level**: Local read-only (or standard user file editing) inside the `docs` clone.
- **No network or paid sync required**: Works fully offline with standard local Markdown files.
- **Strict repository hygiene**: Never commit personal `.obsidian/` workspace state, plugin caches, hotkeys, or unrelated private Obsidian vault notes into the shared `docs` repository.

## Compatibility Conventions

To ensure `docs` works seamlessly both inside Obsidian and across plain Git hosts, IDEs, and CLI harnesses:

1. **Standard relative Markdown links**: Always use standard relative Markdown links (such as [core/README.md](../core/README.md)) rather than Obsidian-only `[[wikilinks]]`. Obsidian resolves standard relative Markdown links natively while preserving full portability outside Obsidian.
2. **Consistent YAML frontmatter**: Keep canonical metadata (`id`, `title`, `kind`, `status`, `version`, `aliases`, `tags`, `depends_on`, `related`, `updated`) at the top of every Markdown file so Obsidian Properties and `scripts/index.py` read the same structure.
3. **Generated backlinks**: Use `scripts/index.py` to generate deterministic reverse links in `registry/backlinks.json` so non-Obsidian harnesses have identical graph visibility.
4. **Separate personal vaults**: Keep personal notes, journals, and private project knowledge in separate personal Obsidian vaults outside the shared `docs` clone ([core/memory-policy.md](../core/memory-policy.md#three-separate-stores)).

## Honest Fallback When Unavailable

- Use standard relative Markdown links in any editor, terminal, or Git web viewer.
- Consult generated `registry/catalog.md`, `registry/backlinks.json`, and `scripts/graph.py` for topic maps and reverse-link traversal.
