---
id: knowledge.collaboration.task-graph
title: "Task Graphs, Bounded Parallelism, and File Ownership in Multi-Agent Delivery"
kind: knowledge
domain: collaboration
status: active
version: 0.1.0
aliases: [task-graph, dag, parallelism, knowledge.collaboration.task-graph--file-ownership, multi-agent-scheduling, knowledge.collaboration.parallelism, knowledge.collaboration.ownership]
covers: [knowledge.collaboration.task-graph, knowledge.collaboration.parallelism, knowledge.collaboration.ownership]
tags: [collaboration, task-graph, parallelism, ownership, multi-agent]
depends_on: [core.orchestration-policy, knowledge.collaboration.handoff]
related: [knowledge.collaboration.integration, knowledge.operations.git]
sources: ["https://www.anthropic.com/engineering/building-effective-agents", "https://git-scm.com/docs/git-worktree", "https://en.wikipedia.org/wiki/Critical_path_method"]
updated: 2026-12-21
---

# Task Graphs, Bounded Parallelism, and File Ownership in Multi-Agent Delivery

## Problem, Applicability, and Counterexamples

Coordinates concurrent human or AI workers without merge storms, divergent interface assumptions, or duplicate edits across shared files.

**When to use**: Multi-feature milestones, multi-layer deliveries, or parallel multi-agent sessions where independent modules can progress simultaneously.

**When to avoid / Counterexamples**:
- Small localized bug fixes, exploratory root-cause debugging, or single-module edits should run serially—building a task DAG and multiple worktrees for a 30-line change adds pure overhead.

**Prerequisites**: Git worktree hygiene ([Git Workflow and Worktrees](../operations/git-workflow-and-worktrees.md)) and frozen interface contracts (types, OpenAPI schemas, DB migrations) prior to fan-out.

## Mechanism and Worked Example

### Directed Acyclic Task Graphs (DAGs)
Decompose work into explicit nodes defining `id`, `depends_on`, `owned_paths`, `read_only_inputs`, `owner_role`, and `verify_cmd`.
- Verify acyclicity before dispatching any worker.
- Identify the **critical path** (longest dependency chain) and front-load shared contract nodes (API schemas, TypeScript/Protobuf types, SQL migrations) into Wave 0 so downstream parallel nodes never invent incompatible shapes.

### Bounded Parallelism and Concurrency Caps
Dispatch a node only after every predecessor in `depends_on` is verified passing. Cap active parallel write branches at **2–4 concurrent workers per repository**: integration cost, CI queue contention, and cognitive review load grow super-linearly above that bound. Isolate every concurrent write worker in its own `git worktree` and dedicated task branch.

### Explicit File and Module Ownership
Enforce **single-writer ownership** (`owned_paths`) across all concurrent tasks—zero overlapping file globs between active workers. Reserve shared cross-cutting files (`package-lock.json`, `CHANGELOG.md`, generated catalogs/indexes, root router wiring) exclusively for the final serial integration node.

### Objective Decision Criteria & Worked Example
- **Run serially**: Overlapping write paths, unclear requirements, or total effort < 15–30 minutes.
- **Run in parallel**: Disjoint `owned_paths`, frozen contracts, independent test commands, and >= 2 independent modules.

```yaml
# task-graph.yaml (unexecuted example — Wave 0 contract -> Wave 1 parallel -> Wave 2 integration)
tasks:
  - id: T1-contracts
    wave: 0
    depends_on: []
    owner_role: role.architect
    owned_paths: ["openapi/orders.yaml", "src/contracts/orders.ts"]
    verify_cmd: "npm run validate:openapi && npm run typecheck"
  - id: T2-backend
    wave: 1
    depends_on: ["T1-contracts"]
    owner_role: role.backend
    owned_paths: ["src/server/orders/**", "tests/server/orders/**"]
    verify_cmd: "npm test -- tests/server/orders"
  - id: T3-frontend
    wave: 1
    depends_on: ["T1-contracts"]
    owner_role: role.frontend
    owned_paths: ["src/web/orders/**", "tests/web/orders/**"]
    verify_cmd: "npm test -- tests/web/orders"
  - id: T4-integrate
    wave: 2
    depends_on: ["T2-backend", "T3-frontend"]
    owner_role: role.verifier
    owned_paths: ["src/app/routes.ts", "CHANGELOG.md"]
    verify_cmd: "npm run test:integration"
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: 10–20 minutes of upfront contract/DAG design before launching parallel workers; saves hours of merge rework on multi-module milestones.
- **Performance & scalability**: Speedup is bounded by Amdahl's Law (Wave 0 contracts + Wave 2 integration stay serial). If a leaf worker discovers a missing contract field, pause and update Wave 0 deliberately rather than letting workers patch shared types independently.
- **Testing strategy**: Run each node's scoped `verify_cmd` inside its own worktree, then run the full combined verification suite at the integration gate.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Launching parallel workers on overlapping directories; allowing leaf workers to edit `package-lock.json` or shared barrel files (`index.ts`); skipping Wave 0 contract freeze so frontend and backend guess different JSON keys; spawning 10+ concurrent agents causing review bottlenecks.
- **Multi-agent guidance**: Pass each worker ONLY its task node, read-only contract files, and `owned_paths` allowlist; reject diffs touching files outside `owned_paths` during pre-merge inspection.
- **Compatible approaches**: Pair with [Integration Gates and Durable Checkpoints](./integration-and-checkpoints.md) and [Multi-Agent Handoff and Isolation](./multi-agent-handoff-and-isolation.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Single worker executing an ordered checklist sequentially on one branch.
- **Migration path**: Sequential checklist -> 2 disjoint worktrees after freezing contracts -> explicit YAML DAG manifest with automated path-ownership verification.
- **Validation checklist**:
  - [ ] Task graph is verified acyclic with shared contracts in Wave 0.
  - [ ] Active concurrent workers have 100% disjoint `owned_paths` and isolated worktrees.
  - [ ] Shared lockfiles, registries, and changelogs are reserved for the final integration step.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.anthropic.com/engineering/building-effective-agents | Anthropic Engineering | Building Effective Agents (Dec 2024) | 2026-12-21 | Sectioning and orchestrator-worker decomposition for parallel subtasks |
| https://git-scm.com/docs/git-worktree | Git Project | Git Official Documentation: git-worktree (2.x) | 2026-12-21 | Isolated working trees for concurrent branch execution |
| https://en.wikipedia.org/wiki/Critical_path_method | Kelley & Walker (1959) | Critical Path Method (CPM) | 2026-12-21 | DAG dependency scheduling and critical-path analysis |
