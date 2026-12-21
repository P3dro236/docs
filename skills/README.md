---
id: area.skills
title: Canonical Skills Catalog
kind: area
status: active
version: 0.1.0
owner: role.maintainer
aliases: [skills-area, skill-catalog]
tags: [area, skills, procedures, routing, gates]
depends_on: [area.core, area.agents]
related: [area.commands, area.workflows, area.vendor, template.skill]
source_ids: [phase-0-spec]
updated: 2026-12-21
---

# Canonical Skills Catalog

`skills/` contains repeatable, executable engineering procedures (`skills/<name>/SKILL.md`). Each skill defines explicit triggers, exclusions, minimal read prerequisites, host permission boundaries, ordered decision steps, honest fallbacks, acceptance evidence, and failure/stagnation behavior.

Skills never grant host permissions or bypass explicit approval gates in [core/approvals.md](../core/approvals.md). Skills link the [knowledge articles](../knowledge/README.md) they may need. Load only the one the task calls for; if none covers it, say so instead of filling the gap from memory.

## Discovery and Grill Me

| Skill ID | Owner | Purpose | Spec |
|---|---|---|---|
| `skill.init` | `role.tech-lead` | Discover roots, reconcile existing context, and initialize `.agents/` | [init/SKILL.md](init/SKILL.md) |
| `skill.grill-me` | `role.product-manager` | Adaptive discovery interview preserving verbatim answers and resolving trade-offs | [grill-me/SKILL.md](grill-me/SKILL.md) |
| `skill.scope-filter` | `role.product-manager` | Filter out settled, redundant, and trivial discovery questions | [scope-filter/SKILL.md](scope-filter/SKILL.md) |
| `skill.question-filter` | `role.product-manager` | Classify candidate questions into ask, infer, inspect, or defer | [question-filter/SKILL.md](question-filter/SKILL.md) |
| `skill.install-discovery` | `role.maintainer` | Inspect host harnesses, existing configs, and safe managed-block targets | [install-discovery/SKILL.md](install-discovery/SKILL.md) |
| `skill.context-recovery` | `role.tech-lead` | Compare live Git state and codebase against the last saved checkpoint | [context-recovery/SKILL.md](context-recovery/SKILL.md) |

## Architecture and Planning

| Skill ID | Owner | Purpose | Spec |
|---|---|---|---|
| `skill.plan` | `role.tech-lead` | Sequence foundations, dependencies, risks, checks, and approval closing | [plan/SKILL.md](plan/SKILL.md) |
| `skill.plan-critique` | `role.critic` | Adversarially find contradictions, blind spots, and overengineering in plans | [plan-critique/SKILL.md](plan-critique/SKILL.md) |
| `skill.architect` | `role.architect` | Compare viable architecture options, proportionality, migration effort, and ADRs | [architect/SKILL.md](architect/SKILL.md) |
| `skill.contract-design` | `role.architect` | Freeze schemas, interfaces, error semantics, and fixtures before parallel work | [contract-design/SKILL.md](contract-design/SKILL.md) |
| `skill.impact-analysis` | `role.architect` | Map downstream consumers, transitive dependencies, and compatibility blast radius | [impact-analysis/SKILL.md](impact-analysis/SKILL.md) |
| `skill.migration-plan` | `role.data` | Sequence backward-compatible schema/data transitions and rollback steps | [migration-plan/SKILL.md](migration-plan/SKILL.md) |
| `skill.cost-estimate` | `role.operations` | Model baseline, post-credit, and growth-tier operating costs with assumptions | [cost-estimate/SKILL.md](cost-estimate/SKILL.md) |
| `skill.data-model` | `role.data` | Map entities, ownership, integrity invariants, retention, and migration boundaries | [data-model/SKILL.md](data-model/SKILL.md) |
| `skill.provider-selection` | `role.ai-engineer` | Compare AI models/providers on capability, latency, spend, fallback, and portability | [provider-selection/SKILL.md](provider-selection/SKILL.md) |
| `skill.reuse-review` | `role.code-reviewer` | Separate genuine shared domain rules from accidental structural similarity | [reuse-review/SKILL.md](reuse-review/SKILL.md) |

## UX and Visual Design

| Skill ID | Owner | Purpose | Spec |
|---|---|---|---|
| `skill.design` | `role.ux-designer` | Map users, tasks, and branding to three materially distinct design directions | [design/SKILL.md](design/SKILL.md) |
| `skill.prototype` | `role.ux-designer` | Build approved isolated interactive previews with shared realistic data | [prototype/SKILL.md](prototype/SKILL.md) |
| `skill.design-system` | `role.ux-designer` | Define tokens, components, breakpoints, edge states, dual themes, and reduced motion | [design-system/SKILL.md](design-system/SKILL.md) |
| `skill.ux-audit` | `role.visual-reviewer` | Evaluate live or static journeys against user tasks, heuristics, and WCAG 2.2 AA | [ux-audit/SKILL.md](ux-audit/SKILL.md) |
| `skill.unslop` | `role.visual-reviewer` | Task-first visual slop review wrapper aligned with Design Policy and CC BY 4.0 credit | [unslop/SKILL.md](unslop/SKILL.md) |
| `skill.polish` | `role.visual-reviewer` | Final alignment, state-completeness, theme, and restrained-motion sign-off pass | [polish/SKILL.md](polish/SKILL.md) |

## Multi-Agent Coordination and Execution

| Skill ID | Owner | Purpose | Spec |
|---|---|---|---|
| `skill.implement` | `role.tech-lead` | Verify approved plan revision, enforce file ownership, and coordinate delivery | [implement/SKILL.md](implement/SKILL.md) |
| `skill.feature` | `role.product-manager` | Scope an incremental feature delta, acceptance scenarios, and compatibility impact | [feature/SKILL.md](feature/SKILL.md) |
| `skill.fix` | `role.remediation` | Confirm expected behavior, apply minimal root-cause fix, and lock regression tests | [fix/SKILL.md](fix/SKILL.md) |
| `skill.debug` | `role.qa` | Isolate reproducible symptoms, discriminate hypotheses, and pinpoint root cause | [debug/SKILL.md](debug/SKILL.md) |
| `skill.refactor` | `role.architect` | On-demand behavior-preserving 8-phase refactoring with characterization and audit gates | [refactor/SKILL.md](refactor/SKILL.md) |
| `skill.task-split` | `role.tech-lead` | Decompose approved plans into acyclic specialist DAG tasks | [task-split/SKILL.md](task-split/SKILL.md) |
| `skill.file-ownership` | `role.tech-lead` | Partition exclusive write paths and assign single owners for shared files | [file-ownership/SKILL.md](file-ownership/SKILL.md) |
| `skill.integration` | `role.tech-lead` | Merge completed branches in dependency order and revalidate shared contracts | [integration/SKILL.md](integration/SKILL.md) |
| `skill.model-routing` | `role.tech-lead` | Match subtasks to capable models within Economy/Balanced/Quality/Maximum budgets | [model-routing/SKILL.md](model-routing/SKILL.md) |
| `skill.dispute-resolution` | `role.arbiter` | Arbitrate competing technical conclusions from evidence or escalate commitments | [dispute-resolution/SKILL.md](dispute-resolution/SKILL.md) |
| `skill.unslop-code` | `role.code-reviewer` | Remove speculative wrappers and needless abstraction while preserving behavior | [unslop-code/SKILL.md](unslop-code/SKILL.md) |

## Quality, Review, and Production Checks

| Skill ID | Owner | Purpose | Spec |
|---|---|---|---|
| `skill.review` | `role.code-reviewer` | Independent 4-pillar diff review separating real defects from preferences | [review/SKILL.md](review/SKILL.md) |
| `skill.audit` | `role.qa` | Select applicable risk domains and orchestrate reviewer-fixer-verifier audit loops | [audit/SKILL.md](audit/SKILL.md) |
| `skill.security` | `role.security-auditor` | Map attack surfaces, OWASP ASVS / NIST SSDF controls, and release verdict | [security/SKILL.md](security/SKILL.md) |
| `skill.finding-triage` | `role.qa` | Assign stable IDs, evidence-backed severities, and deduplicated remediation owners | [finding-triage/SKILL.md](finding-triage/SKILL.md) |
| `skill.remediation` | `role.remediation` | Resolve assigned findings at root cause with regression protection | [remediation/SKILL.md](remediation/SKILL.md) |
| `skill.independent-recheck` | `role.verifier` | Independently retest fixes, probe adjacent regressions, and reopen failures | [independent-recheck/SKILL.md](independent-recheck/SKILL.md) |
| `skill.test` | `role.qa` | Execute risk-selected test suites, critical TDD, and characterization coverage | [test/SKILL.md](test/SKILL.md) |
| `skill.backup-check` | `role.operations` | Verify real backup integrity, restore drills, and RPO/RTO evidence | [backup-check/SKILL.md](backup-check/SKILL.md) |
| `skill.rollback-plan` | `role.operations` | Document verified release reversal steps, compatibility limits, and health signals | [rollback-plan/SKILL.md](rollback-plan/SKILL.md) |
| `skill.release` | `role.operations` | Assemble release-candidate evidence while preserving `main` and deploy approval gates | [release/SKILL.md](release/SKILL.md) |

## Lifecycle, Maintenance, and Prompt Engineering

| Skill ID | Owner | Purpose | Spec |
|---|---|---|---|
| `skill.docs` | `role.maintainer` | Reconcile repository docs, relative links, ADRs, and optional Obsidian sync | [docs/SKILL.md](docs/SKILL.md) |
| `skill.status` | `role.tech-lead` | Report live Git, task, blocker, and approval status verified against disk | [status/SKILL.md](status/SKILL.md) |
| `skill.checkpoint` | `role.tech-lead` | Freeze active work into a portable `.agents/` restart packet | [checkpoint/SKILL.md](checkpoint/SKILL.md) |
| `skill.resume` | `role.tech-lead` | Reconcile the latest checkpoint against live Git revision before resuming | [resume/SKILL.md](resume/SKILL.md) |
| `skill.handoff` | `role.tech-lead` | Transfer ownership, branch/worktree boundaries, and exclusions across agents/tools | [handoff/SKILL.md](handoff/SKILL.md) |
| `skill.learn` | `role.maintainer` | Record project-local lessons and keep shared-library promotion gated | [learn/SKILL.md](learn/SKILL.md) |
| `skill.update` | `role.maintainer` | Resolve project pins and safely update the `docs` library with rollback | [update/SKILL.md](update/SKILL.md) |
| `skill.doctor` | `role.maintainer` | Diagnose adapters, bindings, validators, and registry health without leaking secrets | [doctor/SKILL.md](doctor/SKILL.md) |
| `skill.help` | `role.maintainer` | Explain supported commands, aliases, plain-English equivalents, and host limits | [help/SKILL.md](help/SKILL.md) |
| `skill.improve` | `role.maintainer` | Audit library coverage, drift, and contradictions to apply safe general improvements | [improve/SKILL.md](improve/SKILL.md) |
| `skill.gap-analysis` | `role.maintainer` | Map discovered material to canonical IDs and expose unaddressed coverage gaps | [gap-analysis/SKILL.md](gap-analysis/SKILL.md) |
| `skill.source-review` | `role.maintainer` | Verify provenance, scope, conflicts, and redistribution rights before import | [source-review/SKILL.md](source-review/SKILL.md) |
| `skill.import-validation` | `role.maintainer` | Stage, sanitize, and validate external or researched files before library inclusion | [import-validation/SKILL.md](import-validation/SKILL.md) |
| `skill.prompt-engineering` | `role.ai-engineer` | Audit, structure, rewrite, adapt, or split prompts for verifiable execution | [prompt-engineering/SKILL.md](prompt-engineering/SKILL.md) |
