---
id: core.design-policy
title: Task-First UX, Visual Design, and Unslop Policy
kind: policy
status: active
version: 0.1.0
aliases: [design-policy, ux-policy, visual-review, unslop-policy]
tags: [core, design, ux, accessibility, wcag, unslop, visual-review]
depends_on: [core.constitution, core.approvals, core.quality-policy]
related: [core.grill-me-policy, area.vendor, integration.mcp]
updated: 2026-12-21
---

# Task-First UX, Visual Design, and Unslop Policy

This policy governs user experience architecture, visual direction exploration, accessibility baselines, Unslop integration, and independent visual review.

## Task-First UX Foundations

- Begin every interface design with the primary user journey, task frequency, and cost of user mistakes.
- Map realistic usage contexts: novice users, expert power users, limited connectivity, assistive technologies, and mobile or narrow viewports.
- Apply familiar navigation and interaction conventions; eliminate unnecessary steps where they add friction.
- Preserve dense, visible controls in professional or real-time tools whenever hiding controls behind wizards or menus would slow core workflows.
- Validate interaction structure against Gestalt grouping, Hick's Law, Fitts's Law, Jakob's Law, and Nielsen's usability heuristics grounded in real tasks.

## Branding and Three Materially Different Directions

- Inspect existing brand assets and visual constraints before proposing a palette or typography system.
- External visual references supplied by the user are permitted; decompose references into concrete hierarchy, grid, spacing, typography, contrast, and motion rules rather than copying blindly.
- For substantial new designs, present **three materially different directions** with rationale, mockups, navigable HTML previews, or isolated components as host capabilities allow.
- Obtain explicit approval before executing dedicated prototype work ([approvals.md](approvals.md)).
- If the user is undecided between approved candidates, offer a switchable prototype backed by shared data, and ship **only the single chosen direction** in production.

## Pre-Implementation Design Contract and Accessibility

Define the interface specification before building production views:

- Design tokens (color, spacing, radius, elevation, typography), core components, responsive breakpoints, interaction states, icon conventions, localization accommodations, and motion rules.
- Include a component gallery when project scale justifies it.
- Support mobile web viewports cleanly.
- Provide system-default theme detection plus explicit light and dark theme switches.
- Honor reduced-motion preferences in application settings and operating system signals; use restrained, functional transitions.
- Target **WCAG 2.2 AA** for web applications. Verify keyboard traversal, visible focus indicators, color contrast, accessible names, narrow viewports, low-end devices, and degraded networks.

## Unslop Integration and Anti-Slop Judgment

- Required upstream reference candidate: [heydamir/unslop](https://github.com/heydamir/unslop).
- At acquisition or update, verify the exact upstream revision and license terms. Preserve the untouched licensed original and attribution notices under `vendor/` when redistribution is permitted, or maintain a reference-only entry if redistribution rights are unavailable.
- Keep `docs`-specific behavior in a separate local wrapper skill (`skill.unslop`). Local project constraints always take precedence over generic style advice.
- Evaluate suspected visual slop (excessive card wrappers, decorative gradients, ornamental clutter, inconsistent spacing rhythm, vague copy, buried primary actions) by its measurable impact on user tasks rather than applying blanket stylistic bans.

## Independent Visual Review and Final Polish

- An independent visual reviewer may reject functionally passing work when it violates approved design, UX, or accessibility criteria.
- Review layout hierarchy, microcopy, interactive affordances, edge states (loading, empty, error, denied, narrow screen), and motion behavior.
- Inspect live rendered interfaces when host browser or preview tools are available.
- **Do not** run automated screenshot capture or automated pixel-comparison against mockups.
- Record any visual behavior that could not be inspected live as `unverified`.
- Require a dedicated final polish pass and recheck every outstanding visual finding before sign-off.
