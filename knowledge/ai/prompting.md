---
id: knowledge.ai.prompting
title: Structured Prompt Engineering and Execution Integrity
kind: knowledge
domain: ai
status: partial
version: 0.1.0
covers:
  - knowledge.ai.prompting
aliases:
  - prompting
  - prompt-engineering
  - prompt-design
tags: [knowledge, ai, prompting, prompt-engineering, verification, agents, integrity]
depends_on: [core.constitution, core.context-engineering]
related:
  - area.knowledge
  - knowledge.collaboration.handoff
  - knowledge.quality.code-review
sources: [SRC-100]
provenance: "Normalized from user-owned local prompt-engineering standard SRC-100."
updated: 2026-12-21
---

# Structured Prompt Engineering and Execution Integrity

Structured prompt engineering transforms raw user requests into clear, self-contained, executable, and verifiable instructions while faithfully preserving the original user intent. The optimization target is **execution quality and verifiability**, never prompt length.

## Problem, Applicability, and Counterexamples

- **Problem solved**: Eliminates vague objectives, hidden assumptions, contradictory constraints, unauthorized side effects, and unverifiable completion claims when instructing LLMs, coding agents, IDEs, or automated tool pipelines.
- **When it applies**: Creating, auditing, rewriting, shortening, adapting, or splitting prompts for software engineering, autonomous coding agents, technical research, architecture planning, or structured content generation.
- **Counterexamples (when NOT to over-engineer a prompt)**:
  - Do not force all eight structural sections onto a trivial single-step query where two direct sentences suffice.
  - Do not split simple tasks into artificial multi-stage prompts merely to create ceremony.
  - Do not perform cosmetic rewrites that change wording without resolving an actual ambiguity, risk, or missing verification criterion.

## Mechanism and Worked Example

### Ten Mandatory Principles

1. **Preserve intent**: Keep the user's goal, scope, and prior decisions intact; never bolt on speculative features because they sound interesting.
2. **Resolve material ambiguities**: Surface vague terms, hidden prerequisites, and open decisions. Ask one direct question only when a missing fact is **blocking**; otherwise state a reasonable explicit assumption and proceed.
3. **Be operational and specific**: Replace abstract exhortations ("do a good job", "make it modern", "optimize") with observable behaviors, constraints, and verifiable acceptance criteria.
4. **Organize by priority**: Separate objective, context, scope, constraints, process, deliverables, and acceptance criteria; never blur mandatory requirements with optional preferences.
5. **Anticipate failure modes**: Call out relevant edge cases, compatibility bounds, security constraints, regression risks, and verification commands.
6. **Eliminate redundant bureaucracy**: Never repeat the same rule across multiple sections or prescribe unrequested tools, stacks, or steps without justification.
7. **Never fabricate context**: Do not turn guesses into facts or assume access to files, APIs, credentials, network, tools, or permissions that were not confirmed.
8. **Make prompts self-contained**: Embed all necessary confirmed context so the prompt executes accurately in isolation without access to prior chat history.
9. **Distinguish planning from execution**: State explicitly whether the executor should only inspect, propose a plan, implement, test, document, or run an end-to-end flow.
10. **Require concrete completion proof**: For execution tasks, demand verifiable evidence—modified files, executed checks, observed outputs, limitations, and open items. Never accept unverified success claims.

### Six-Step Authoring and Audit Workflow

1. **Extract confirmed inputs (without guessing)**: Capture main objective, project/environment context, target model/tool/harness, current working/broken state, in-scope vs. out-of-scope boundaries, constraints (tech, versions, budget, permissions), expected deliverables, and objective acceptance criteria.
2. **Triage missing information**:
   - **Blocking gap**: Prevents defining the goal, scope, or critical technical decision -> ask a single direct question about the highest-impact gap.
   - **Non-blocking gap**: Can proceed safely with an explicit, visible assumption -> do not stall the user.
   - **Unnecessary detail**: Does not materially alter output quality -> omit.
3. **Diagnose defects before rewriting**: Check for generic goals, scattered context, conflicting rules, unbounded scope, implicit constraints, missing done criteria, prompts that inadvertently invite unauthorized edits or destructive commands, and missing inspection-first steps.
4. **Assemble minimal necessary structure** (in priority order, omitting unneeded sections):
   1. Role and mission
   2. Project context and current state
   3. Specific objective
   4. Explicit scope (included and excluded)
   5. Hard constraints and invariants
   6. Execution order (inspect -> decide -> implement -> validate)
   7. Objective acceptance criteria
   8. Final report format (summary, files changed, observed checks, risks, open items)
5. **Adapt to task category**:
   - **Software engineering**: Require inspecting existing structure/conventions before editing, diagnosing root causes before patching symptoms, preserving existing features, verifying real scripts/versions, handling edge/error states, enforcing input validation and secret hygiene, running project checks, and reporting anything untestable. Do not prescribe a new stack or full rewrite when a localized fix suffices.
   - **Autonomous coding agents**: Define explicitly what the agent may inspect, create/edit/delete, what requires confirmation, whether dependency installation/commands/network/config edits are permitted, how to handle failures, and when to stop and ask.
   - **Research and analysis**: Separate verified facts, inferences, and hypotheses; check source freshness and reliability; expose contradictions and uncertainty; state comparison criteria explicitly.
   - **Planning and strategy**: Require priorities, dependencies, risks, ordering, relative effort, success criteria, and clear separation between mandatory recommendations and alternatives.
   - **Content creation**: Specify audience, purpose, tone, format, target length, and mandatory elements while preserving user-supplied facts without invention.
6. **Simulate execution before finalizing**: Verify that a competent executor with zero access to prior chat can determine exact deliverables, hard vs. soft rules, write boundaries, inspect-first ordering, out-of-scope guards, objective validation, and honest reporting.

### Operating Modes and Splitting Large Tasks

Select the mode matching the user's request:
- **Improve**: Preserve intent while fixing structure, precision, and verifiability.
- **Create from scratch**: Build a self-contained prompt from confirmed goals and context.
- **Audit**: Identify defects and risks without rewriting unless requested or clearly needed.
- **Shorten**: Trim verbosity while preserving every hard requirement, constraint, and acceptance criterion.
- **Adapt**: Tune instructions to a specific model, agent, IDE, or CLI's verified capabilities.
- **Split**: Break complex work into sequential, self-contained phase prompts (for example: diagnosis -> approved plan -> implementation -> testing/fixes -> final review/docs), where each phase declares its inputs from the prior phase and its own exit gate.

**Worked Example (Rewriting a Vague Request into a Verifiable Execution Prompt):**

```markdown
# Before (vague, unbounded, unverifiable)
"Optimize our API, make it modern and clean, and fix any bugs you find."

# After (self-contained, scoped, verifiable)
Role: Backend engineer auditing and fixing latency on the Orders API.
Context: Node.js 22 / Express / PostgreSQL service in `src/modules/orders/`.
Objective: Reduce p95 latency on `GET /api/orders` by eliminating the N+1 query in `orders.repository.ts` without changing the JSON response schema.
Scope:
- In scope: `src/modules/orders/orders.repository.ts` and `tests/orders.integration.test.ts`.
- Out of scope: Changing response fields, adding new npm dependencies, or refactoring unrelated modules.
Constraints: Preserve parameterized SQL queries, existing HTTP status codes, and pagination behavior.
Execution Order:
1. Inspect `orders.repository.ts`, existing migrations/indexes, and `tests/orders.integration.test.ts`.
2. Add or verify a regression test locking current response shape and sort order.
3. Replace per-order item queries with a single batched or joined parameterized query.
4. Run `npm test` and `npm run typecheck`.
Acceptance Criteria: All existing and new tests pass; `GET /api/orders` executes a constant number of SQL queries regardless of page size; response payload is byte-equivalent.
Final Report: List modified files, exact test/typecheck commands and observed results, query count before/after, and any untested limitations.
```

### Integrity Rules

- Never promise that a prompt guarantees a flawless result.
- Never claim a tool or model supports an unverified capability, and never conceal material model or environment limitations.
- Never instruct an executor to bypass system policies, security boundaries, or access controls.
- Never embed secrets, credentials, or tokens in prompts.
- Do not rely on generic slogans like "think step by step" as a substitute for explicit decisions, verification steps, and observable outputs.
- If the user's request contains a technically false premise, flag and correct it before baking it into the prompt.

## Implementation Cost and Maintenance

- **Initial setup cost**: Low—minutes spent diagnosing ambiguities and stating acceptance criteria before execution prevents costly multi-turn rework.
- **Ongoing maintenance**: Reusable team prompts and skills should be trimmed when rules become redundant and updated whenever target tool capabilities or project constraints change. *(Token-cost and model-family empirical benchmarks are deferred to Phase 2.)*

## Risks, Anti-Patterns, and Compatible Approaches

- **Common failure modes**:
  - **Prompt bloat**: Repeating generic boilerplate across sections until critical constraints are diluted.
  - **Unbounded autonomy**: Omitting out-of-scope boundaries or confirmation gates, causing agents to refactor unrelated files or run destructive commands.
  - **Missing verification**: Asking an agent to "ensure everything works" without naming concrete checks or requiring observed evidence.
- **Compatible complementary approaches**:
  - Context budgeting and retrieval discipline ([core/context-engineering.md](../../core/context-engineering.md)).
  - Multi-agent delegation and handoff packets ([../collaboration/multi-agent-handoff-and-isolation.md](../collaboration/multi-agent-handoff-and-isolation.md)).

## Simpler Alternatives and Migration Path

- **Simpler default**: For small, unambiguous tasks, write a concise 3-part prompt covering **Goal**, **Constraints/Scope**, and **How to Verify**.
- **Migration path**: Add explicit inspection-first steps, permission boundaries, and phased prompt splits when tasks span multiple files, carry regression or security risk, or run across autonomous coding harnesses.

## Versioned Primary References

| Reference | Version / Edition | Date Checked | Notes |
|---|---|---|---|
| Owned local standard `SRC-100` (normalized) | Phase 1 curation (`0.1.0`) | 2026-12-21 | Ten principles, 6-step workflow, gap triage, task adaptations, 6 operating modes, phase splitting, and integrity rules |
| [core/context-engineering.md](../../core/context-engineering.md) | `0.1.0` | 2026-12-21 | Context budgeting, minimal loading, and scoped worker packets |

## Phase 2 Research Gaps

- Vendor-specific primary prompting documentation (OpenAI, Anthropic, Google Gemini official prompting guides), structured-output schema enforcement, prompt-injection defense patterns, and empirical prompt evaluation harnesses (`knowledge.ai.model-evaluation`, `knowledge.ai.structured-output`) require primary-source verification in Phase 2.
