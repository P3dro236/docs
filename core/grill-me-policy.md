---
id: core.grill-me-policy
title: Grill Me Adaptive Interview Protocol
kind: policy
status: active
version: 0.1.0
aliases: [grill-me, interview-protocol, discovery]
tags: [core, grill-me, discovery, requirements, architecture, approval]
depends_on: [core.constitution, core.approvals, core.language, core.memory-policy]
related: [template.interview, template.plan, template.adr, core.design-policy]
updated: 2026-12-21
---

# Grill Me — Adaptive Interview Protocol

`Grill Me` is the adaptive discovery and specification protocol used before designing or building new products and significant system changes.

## Dispatch and Scope Classification

1. Read local `.agents/` state and inspect all affected artifacts first.
2. Classify the request by **uncertainty**, **reversibility**, and **consequence**:
   - **Known, bounded edit**: Bypass discovery and proceed directly to scoped implementation and verification.
   - **Ambiguous small request**: Ask one focused question clarifying intended outcome and boundaries.
   - **New product or significant change**: Run only the relevant discovery branches below.
3. An explicit `/grill-me` invocation may reopen a settled topic on request.

## Question Filtering Rules

Apply all six rules to every candidate question before asking the user:

1. **Inspect before asking**: Search the current request, local `.agents/` decisions, existing code, and observed environment for an existing answer. Quote the source internally; ask again only on contradiction, obsolescence, or material new scope.
2. **Decide routine details**: If a choice is a conventional implementation detail with no material user, cost, or architectural consequence, decide it autonomously and log meaningful assumptions with their invalidation triggers.
3. **Ask only consequential questions**: Ask when plausible answers alter a user-visible commitment, recurring cost, data handling, architecture, scope, acceptance criteria, or hard-to-reverse decision. Skip irrelevant branches.
4. **Adaptive batching and stable IDs**: Batch independent questions in a concise round. Ask a single blocking question before exploring choices that depend on it. Preserve stable question IDs (`Q-001`, `Q-002`, ...) when skipping or revisiting topics. Neither artificially cap useful questions nor pad rounds with filler.
5. **Neutral phrasing**: Present neutral choices without an unsolicited recommendation per question. When the user answers *"I don't know"*, explain the trade-offs in plain terms and ask again. Present architectural recommendations and rationale separately during architecture selection.
6. **Strict reconciliation by ID**: Reconcile user answers strictly by question ID; never silently shift an answer onto an adjacent question. Mark contradictions or ambiguous selections `pending` and persist the log before any handoff ([templates/INTERVIEW.md](../templates/INTERVIEW.md)).

## Branch Guide

| Trigger | Decisions to Uncover | Output Artifact |
|---|---|---|
| New idea | Who experiences the problem, what changes for them, what already works, what proves success? | Outcome, audience, primary task |
| Familiar solution proposed | Could a smaller local workflow suffice? What makes the requested feature necessary? | Scope boundaries and exclusions |
| All new products | Platforms, launch languages, future localization, product stage, relevant scale dimension, budget, existing resources | Project constraints |
| Multiple actors | Roles, ownership, exception handling, approval flows, concurrent edits | Scenario and permission matrix |
| User interface | Existing brand, supplied references, frequent actions, accessibility, input devices, control density | UX brief and three directions |
| Data or external services | Retention, synchronization, offline behavior, recovery (RPO/RTO), external consumers, privacy jurisdictions | Data lifecycle and contracts |
| Production target | Availability targets, plausible load, recurring cost after free tiers/credits, release authorizer | Operational acceptance criteria |
| AI features | Why inference is necessary, provider portability, evaluation examples, failure fallback, latency and spend caps | Model contract |
| Team or parallel delivery | Module boundaries, shared files, dependencies, consumption profile | Task dependency graph |
| Existing system | Behaviors to preserve, migration needs, compatibility obligations, changes since last decision | Scoped delta only |

### Research and Proposal Boundaries

- Do **not** conduct competitor research by default. User-supplied visual references and official technical documentation are allowed.
- Distinguish clearly between `prototype`, `experiment`, `MVP`, `personal`, `production`, and `enterprise` maturity requirements.
- Present any missing feature you suggest as a separate proposal requiring an explicit `include` or `defer` decision.

## Architecture Selection, Critique, and Plan Approval

1. Compare up to **three credible architectures**, explaining fit, drawbacks, migration effort, and the recommended choice while allowing the user to retain their original direction.
2. Draft only the artifacts applicable to the project's stage: PRD, requirements, user stories, acceptance scenarios, ADRs, diagrams, data model, design system, risk register, cost estimate, roadmap, backlog, test strategy, and role assignments ([templates/PLAN.md](../templates/PLAN.md)).
3. Run a **critic** pass to challenge hidden assumptions and an **independent review** of the complete plan. Resolve findings before requesting user approval. If no independent reviewer is available in the current environment, disclose that limitation explicitly and ask whether to proceed.
4. Present final scope, explicit exclusions, plan revision number, key trade-offs, and unresolved commitments. Localize the closing approval prompt into the user's language at runtime:

> The plan is ready for review. It includes local editing and export, with cloud sync deferred. What would you change, or do you approve revision 3 for implementation?

5. Record affirmative user approval tied to that exact plan revision. Silence remains `pending`. If a material decision later changes, invalidate only dependent approvals. Treat an approved prototype as a bounded task separate from full production implementation.

## Worked Routing Examples

- **"Make Save blue."** — Inspect theme tokens, apply the bounded change, and verify contrast in light and dark themes. Skip product discovery.
- **"Add sync."** — Ask which devices share state and which edit wins on offline conflict. Do not ask the user to pick an ORM.
- **"This music tool needs all controls visible."** — Ask which controls must stay reachable during live playback. Evaluate visual density against performance tasks rather than forcing a wizard.
- **Policy conflict (offline project requesting hosted AI inference)** — Surface the exact conflict, compare local inference against an explicit override changing the network rule, and pause only the conflicting feature.
