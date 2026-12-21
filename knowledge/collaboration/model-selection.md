---
id: knowledge.collaboration.model-selection
title: "Capability-Tiered Model Selection for Multi-Agent Engineering Workflows"
kind: knowledge
domain: collaboration
status: active
version: 0.1.0
aliases: [model-selection, model-tiering, agent-model-routing]
covers: [knowledge.collaboration.model-selection]
tags: [collaboration, model-selection, ai, cost, quality]
depends_on: [core.orchestration-policy]
related: [knowledge.collaboration.task-graph, knowledge.collaboration.conflict-resolution, knowledge.ai.prompting]
sources: ["https://www.anthropic.com/engineering/building-effective-agents", "https://platform.openai.com/docs/guides/evals", "https://ai.google.dev/gemini-api/docs/models"]
updated: 2026-12-21
---

# Capability-Tiered Model Selection for Multi-Agent Engineering Workflows

## Problem, Applicability, and Counterexamples

Matches each engineering role (architecture, security review, scoped implementation, parallel subagents, mechanical extraction) to an appropriate capability tier so high-stakes reasoning gets sufficient depth without burning latency, tokens, or rate quotas on routine work.

**When to use**: Multi-agent orchestrators, CI-assisted engineering pipelines, or multi-tier model subscriptions with bounded budgets or quota windows.

**When to avoid / Counterexamples**:
- Never invoke *any* LLM for deterministic tasks solved faster and with 100% accuracy by CLI tools (formatting via Prettier/Ruff, static type-checking, AST codemods via `ast-grep`, schema validation, checksum generation).

## Mechanism and Worked Example

### Capability-Tiered Model Selection and Independence
Assign models through **logical capability aliases** (`frontier`, `balanced`, `economy`, `none/tool`)—never hardcode dated vendor snapshot IDs across role cards or scripts—and select tiers along three objective criteria: **ambiguity & reasoning depth**, **blast radius**, and **context/tool volume**.

| Logical Tier | Typical Roles | Objective Selection Criteria | Operational Guardrail |
|---|---|---|---|
| **Deterministic Tool (`none`)** | Formatters, linters, typecheckers, AST rewrites, validators | 100% deterministic rule-based transformation or check | Zero LLM tokens; run as mandatory CI gate |
| **Frontier / High-Reasoning** | `role.architect`, `role.security-architect`, `role.security-auditor`, `role.arbiter`, gnarly concurrency/root-cause bugs | Multi-file design synthesis, subtle threat modeling, high blast radius, complex arbitration | Feed focused curated context; reserve for planning, audits, and hard escalations |
| **Balanced / Fast Everyday** | `role.backend`, `role.frontend`, scoped refactoring, test authoring, parallel subagents | Clear frozen contract, bounded `owned_paths`, high tool-call throughput, economical output tokens | Require runnable acceptance tests; escalate to `frontier` after 2 failed attempts |
| **Economy / Local** | Log triage, classification, boilerplate extraction, structured tagging | High volume, strict schema output, tight latency or offline privacy constraints | Enforce strict JSON Schema validation + confidence fallback |

**Cross-check independence invariant**: Run `role.code-reviewer` and `role.security-auditor` in a fresh context window—and ideally on a distinct model family or equal/higher reasoning tier than the producer—to reduce correlated blind spots and confirmation bias.

**Worked Example (unexecuted logical tier routing configuration):**

```yaml
# model-routing.yaml (unexecuted example — decoupled logical tiers)
tiers:
  frontier: "${MODEL_FRONTIER}"
  balanced: "${MODEL_BALANCED}"
  economy:  "${MODEL_ECONOMY}"

role_defaults:
  role.architect:          { tier: frontier }
  role.security-auditor:   { tier: frontier, fresh_context: true }
  role.arbiter:            { tier: frontier, fresh_context: true }
  role.backend:            { tier: balanced, escalate_after_failures: 2, escalate_to: frontier }
  role.frontend:           { tier: balanced, escalate_after_failures: 2, escalate_to: frontier }
  deterministic_checks:    { tier: none, tools: ["eslint", "tsc", "pytest", "trivy"] }
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low (one central alias configuration file); dramatically lowers total spend and rate-limit exhaustion compared to sending every subagent task to frontier reasoning tiers.
- **Performance & scalability**: Balanced/fast models reduce wall-clock iteration time by 2x–5x on scoped parallel subtasks while preserving frontier quality at planning and audit gates.
- **Testing strategy**: Evaluate candidate tier changes against a local repository benchmark (`knowledge.ai.model-evaluation`: 20–50 representative coding, review, and schema tasks) rather than relying on public marketing leaderboards.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Hardcoding ephemeral vendor model strings across dozens of prompts; using frontier reasoning models to sort JSON or format Markdown; downgrading security audit models to cheap tiers without empirical recall verification; running producer and reviewer in the same polluted conversation thread.
- **Multi-agent guidance**: Pair logical tier routing with automatic escalation (`balanced -> frontier` after 2 failed verification attempts) so subagents neither over-spend nor stall indefinitely.
- **Compatible approaches**: Pair with `knowledge.ai.routing`, `knowledge.ai.fallback`, `knowledge.ai.token-cost`, and [Task Graphs, Safe Parallelism, and File Ownership](./task-graph-and-parallelism.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Two logical aliases only (`strong` for planning, security audits, and tough debugging; `fast` for scoped implementation and parallel subagents) plus deterministic local CLI tools.
- **Migration path**: Single default model -> 2-tier (`strong`/`fast`) split -> eval-backed 3-tier routing with quota tracking and automatic failure escalation.
- **Validation checklist**:
  - [ ] Roles reference logical capability aliases rather than hardcoded snapshot model IDs.
  - [ ] Deterministic CLI checks handle formatting, typing, linting, and schema validation (zero LLM tokens).
  - [ ] Reviewers/auditors run in a fresh context on equal or higher capability tier.
  - [ ] Tier downgrades are validated against local task evals before rollout.

> **Verification note (Stage 3C):** Distinguish **model-tier routing** (switching between smaller/larger models for capability or cost) from **operational escalation** (halting and requesting human approval or intervention on policy/risk boundaries).

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.anthropic.com/engineering/building-effective-agents | Anthropic Engineering | Building Effective Agents (Dec 2024) | 2026-12-21 | Routing tasks to specialized workflows/models by complexity and blast radius |
| https://platform.openai.com/docs/guides/evals | OpenAI | Working with Evals Guide (current) | 2026-12-21 | Empirical task-specific evaluation before switching or downgrading model tiers |
| https://ai.google.dev/gemini-api/docs/models | Google | Gemini API Models Documentation (current) | 2026-12-21 | Matching model capability tiers to reasoning depth, latency, and cost profiles |
