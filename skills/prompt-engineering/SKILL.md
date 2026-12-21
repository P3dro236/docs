---
id: skill.prompt-engineering
title: Structured Prompt Engineering and Optimization
kind: skill
status: active
version: 0.1.0
owner: role.ai-engineer
aliases: [skill-prompt-engineering, prompt-rewriter, prompt-audit]
tags: [ai, prompting, specification, agents, verification]
depends_on: [core.constitution, core.language, core.security-policy, role.ai-engineer]
related: [skill.provider-selection, skill.model-routing, skill.grill-me, skill.plan]
source_ids: [SRC-100]
updated: 2026-12-21
---

# Structured Prompt Engineering and Optimization

## Trigger and Exclusions

- **Trigger**: When the user asks to create, improve, optimize, audit, shorten, adapt, or split a prompt for any AI model, coding agent, IDE assistant, CLI harness, or LLM application.
- **Exclusions**:
  - Do NOT execute the task described inside the prompt unless the user explicitly asks to both craft the prompt and run it.
  - Do NOT inject credentials, API keys, private secrets, or unverified tool capabilities into generated prompts.
  - Do NOT turn the output into a generic lecture on prompt theory; the primary deliverable is the executable prompt (or targeted audit).

## Read Only These Prerequisites

- [core/language.md](../../core/language.md)
- [core/security-policy.md](../../core/security-policy.md)
- The user's draft prompt or task brief plus any conversation context already supplied

## Inputs and Permissions

- **Required inputs**: User objective, draft prompt (if improving/auditing/shortening/adapting/splitting), target executor (model/agent/tool if known), and known constraints/context.
- **Host permissions needed**: `read-only` (or `none` when operating purely on user-provided text).

## Mandatory Prompt Design Principles

1. **Preserve user intent**: Keep the user's goal, scope, and settled decisions intact; never add speculative features just because they sound appealing.
2. **Resolve material ambiguity**: Spot vague terms, hidden premises, and open decisions. Ask ONE direct question only for a truly blocking gap; otherwise state an explicit reasonable assumption and proceed.
3. **Be operational and verifiable**: Replace abstract advice ("do it well", "make it modern", "optimize") with concrete behaviors, constraints, and observable acceptance criteria.
4. **Order by priority**: Separate objective, context, scope (inclusions/exclusions), hard rules vs. preferences, execution order, deliverables, and verification proof.
5. **Anticipate failure modes**: Address relevant edge cases, regressions, security/privacy limits, compatibility, and validation steps without bloating simple tasks.
6. **Avoid instruction bloat**: Never repeat the same rule in multiple sections; do not mandate frameworks, tools, or ceremony without clear justification.
7. **Never fabricate context**: Never treat assumptions as facts or assume access to files, APIs, internet, credentials, or permissions not confirmed.
8. **Make prompts self-contained**: Carry forward relevant context already given in the conversation so the prompt can be pasted and run standalone.
9. **Distinguish planning from execution**: State explicitly whether the executor should only inspect/analyze, propose a plan, implement, test, document, or run end to end.
10. **Require concrete completion evidence**: For execution tasks, demand observed outputs (modified files, commands/tests actually run, failures, limitations, and open items)—never accept unsupported claims of completion.

## Operational Modes

Identify the requested mode automatically from user intent:

- **Improve**: Preserve original intent and content while fixing clarity, structure, constraints, and verifiability.
- **Create from scratch**: Author a minimal, self-contained prompt from goal and context.
- **Audit**: Diagnose defects, ambiguities, contradictions, and risks without rewriting the entire prompt unless requested or strictly necessary.
- **Shorten**: Compress length while retaining every mandatory requirement, boundary, and acceptance criterion.
- **Adapt**: Tailor structure and guardrails to a specific model, agent, IDE, or CLI harness respecting its real capabilities.
- **Split**: Break a complex task into sequential, standalone phase prompts (for example: 1. Diagnosis/Inventory, 2. Plan & Approval, 3. Implementation, 4. Testing & Fixes, 5. Final Review & Docs), where each prompt states its input artifact, boundaries, and exit criterion—never splitting simple tasks artificially.

## Ordered Procedure and Decision Points

1. **Extract task structure without guessing**: Identify main objective, context, target executor, current state, scope inclusions/exclusions, hard constraints, deliverables, and acceptance criteria using available conversation context (never re-ask already settled details).
2. **Triage missing information**:
   - *Blocking*: Prevents defining the goal, scope, or essential technical decision -> ask one direct question on the single most critical gap.
   - *Non-blocking*: Record a brief explicit assumption and continue without interrupting.
   - *Unnecessary*: Ignore.
3. **Diagnose real defects** (for existing prompts): Check for vague goals, dispersed context, contradictory requirements, unbounded scope, implicit rules, missing exit criteria, instructions that invite unauthorized edits/destructive commands, or missing pre-edit inspection steps. Fix real defects only—avoid cosmetic churn.
4. **Assemble the smallest effective structure** (include only needed sections):
   1. Role and mission
   2. Project/environment context
   3. Specific objective
   4. Scope (included and explicitly excluded)
   5. Hard constraints and non-negotiable rules
   6. Execution order (inspect -> decide -> act -> validate)
   7. Objective acceptance criteria
   8. Final report format (results, evidence, risks, open items)
5. **Apply task-specific guardrails**:
   - *Software engineering*: Require inspecting structure/patterns before editing, fixing root causes over symptoms, preserving existing behavior/stack, validating boundary inputs/secrets, running real project checks, and stating explicitly what could not be verified.
   - *Autonomous coding agents*: Define explicit read/write/delete boundaries, confirmation gates, permission limits (deps/shell/network/config), failure handling, and stop-and-ask triggers.
   - *Research and analysis*: Separate observed facts, inferences, and hypotheses; require source currency/reliability checks, explicit disagreement surfacing, and clear comparison criteria.
   - *Planning and strategy*: Ask for priorities, dependencies, risks, sequence, relative effort, and success metrics; separate mandatory recommendations from options.
   - *Content creation*: Define audience, purpose, tone, format, approximate length, and mandatory facts; preserve the user's voice without inventing data.
6. **Run pre-delivery critical simulation**: Read the prompt as a cold-start executor with zero access to prior chat and verify it answers: What exact output is expected? What is mandatory vs. optional? What boundaries/files are off-limits? Does it inspect before acting? Can completion be objectively verified without hallucinated success? Fix any negative answer before delivering.

## Integrity Rules

- Never promise that a prompt guarantees flawless model output.
- Never claim a tool or model supports an unverified capability, and never hide material environment limits.
- Never instruct an executor to bypass system policies, security controls, or approval gates.
- Never embed secrets, tokens, or private local credentials in prompts.
- Never rely on generic "think step by step" filler as a substitute for clear constraints, decisions, and observable verification steps.
- If the user's original premise contains a clear technical error, flag and correct it before baking it into the prompt.

## Fallback When Tools Are Unavailable

- **Target model/harness capabilities unknown**: Keep the prompt portable and tool-agnostic, explicitly flagging any tool-dependent step as conditional on host support.

## Acceptance Evidence and Failure Behavior

- **Completion evidence**: Clean response structured as:
  1. **Improved / Crafted Prompt** (single copy-ready fenced block, localized to the prompt's target language)
  2. **Key Adjustments** (brief bullet list of substantive execution improvements only)
  3. **Notes** (only if assumptions, open gaps, or platform adaptations apply)
- **Failure / stagnation behavior**: If contradictory user requirements cannot be reconciled without changing the user's core goal, stop and surface the exact contradiction for user choice.

## Local State Updates

- None by default (stateless skill unless saved into a project prompt library on explicit request).

## Related Knowledge and Sources

- Policies: [core/language.md](../../core/language.md), [core/security-policy.md](../../core/security-policy.md)
- Skills: [skill.provider-selection](../provider-selection/SKILL.md), [skill.model-routing](../model-routing/SKILL.md)
- Knowledge to load on demand: Prompt structure and evaluation method: [prompting](../../knowledge/ai/prompting.md), [model-evaluation-and-tracing](../../knowledge/ai/model-evaluation-and-tracing.md). Load only what the task needs.
- Provenance: Normalized in English from owned local skill `SRC-100` (`.agents/skills/prompt-engineering/SKILL.md`), proposed as an evidenced Phase 1 addition (`skill.prompt-engineering`).
