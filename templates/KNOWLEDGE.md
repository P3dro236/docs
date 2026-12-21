---
id: template.knowledge
title: Knowledge Article Template
kind: template
status: active
version: 0.1.0
aliases: [knowledge-template, reference-template]
tags: [template, authoring, knowledge, reference]
depends_on: []
related: [core.context-engineering, area.knowledge, template.source]
updated: 2026-12-21
---

# Knowledge Article Template

Use this template when creating a canonical reference article under `knowledge/<domain>/<topic>.md`. One canonical article may satisfy multiple coverage IDs. Cite versioned primary sources and avoid inventing unverified domain claims.

---

```markdown
---
id: knowledge.<domain>.<topic>
title: <Article Title>
kind: knowledge
domain: <domain>
status: draft
version: 0.1.0
aliases: [<search-aliases>]
tags: [<domain>, <keywords>]
depends_on: []
related: [<related-canonical-ids>]
sources: [<source-ids-or-official-docs>]
updated: <YYYY-MM-DD>
---

# <Article Title>

## Problem, Applicability, and Counterexamples

- **Problem solved**: <what engineering decision or constraint this addresses>
- **When it applies**: <concrete conditions and product stages>
- **Counterexamples (when NOT to use it)**: <cases where this approach adds unnecessary cost or fails>

## Mechanism and Worked Example

<Explain how the pattern, protocol, or standard works with a concise, realistic, version-accurate worked example.>

## Implementation Cost and Maintenance

- **Initial setup cost**: <complexity, tooling, learning curve>
- **Ongoing maintenance**: <upgrades, monitoring, operational overhead>

## Risks, Anti-Patterns, and Compatible Approaches

- **Common failure modes and anti-patterns**: <what goes wrong in practice>
- **Compatible complementary approaches**: <related patterns or controls>

## Simpler Alternatives and Migration Path

- **Simpler default**: <minimal approach for smaller scale>
- **Migration path**: <how to evolve cleanly when constraints grow>

## Versioned Primary References

| Reference | Version / Edition | Date Checked | Notes |
|---|---|---|---|
| <Official specification or vendor doc URL> | <version> | <YYYY-MM-DD> | <relevant section> |
```
