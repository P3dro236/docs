---
id: knowledge.collaboration.handoff
title: "Multi-Agent Role Delegation, Workspace Isolation, and Cross-Tool Handoff"
kind: knowledge
domain: collaboration
status: partial
version: 0.1.0
covers:
  - knowledge.collaboration.delegation
  - knowledge.collaboration.isolation
  - knowledge.collaboration.handoff
aliases:
  - agent-handoff
  - agent-delegation
  - workspace-isolation
  - knowledge.collaboration.delegation
  - knowledge.collaboration.isolation
tags: [knowledge, collaboration, multi-agent, delegation, isolation, handoff, cross-tool]
depends_on: [core.constitution, core.memory-policy, core.orchestration-policy, core.git-policy]
related:
  - area.knowledge
  - knowledge.engineering.refactoring
  - knowledge.quality.code-review
  - knowledge.operations.git
  - integration.obsidian
  - template.checkpoint
sources: [SRC-005, SRC-008, SRC-037, "https://www.anthropic.com/engineering/building-effective-agents", "https://git-scm.com/docs/git-worktree", "https://en.wikipedia.org/wiki/Amdahl%27s_law", "https://www.anthropic.com/engineering/multi-agent-research-system", "https://arxiv.org/abs/2503.13657v3"]
provenance: "Normalized from user-owned local multi-agent workflow SRC-005, cross-tool handoff protocol SRC-008, and role orchestration guide SRC-037; harmonized with core.memory-policy (.agents/ canonical portable state, optional Obsidian integration) and core.orchestration-policy."
updated: 2026-12-21
---

# Multi-Agent Role Delegation, Workspace Isolation, and Cross-Tool Handoff

Effective multi-agent and multi-harness collaboration separates authoring from independent verification, isolates concurrent file writers, and transfers concise, verifiable state across sessions or tools without relying on private chat history.

## Problem, Applicability, and Counterexamples

- **Problem solved**: Prevents file collisions between concurrent agents, eliminates self-review blind spots, avoids lost context when switching sessions or AI harnesses, and prevents undocumented convention drift across tools.
- **When it applies**:
  - Multi-agent workflows (subagents, swarms, or multi-stage pipelines) handling complex features, audits, or large refactorings.
  - Projects worked on across multiple AI harnesses (for example, switching between Antigravity, Codex, Claude Code, OpenCode, or IDE assistants).
- **Counterexamples (when NOT to spawn multi-agent overhead)**:
  - Simple single-file edits or quick technical questions where delegation overhead exceeds execution time.
  - Launching competing agents to implement duplicate solutions to the same task—use a reviewer or critic to evaluate an artifact rather than authoring rival implementations ([core/orchestration-policy.md](../../core/orchestration-policy.md)).

## Mechanism and Worked Example

### Multi-Agent Role Delegation

Separate responsibilities explicitly by permission level and independence:

| Role | Execution Mode | Primary Responsibilities | Authority Boundary |
|---|---|---|---|
| **Architect** | Read-only | Functional inventory, structural diagnosis, test-coverage gap analysis, incremental planning, ADRs | Does not edit production code |
| **Developer / Implementer** | Read + write + execute | Characterization tests, incremental implementation batches, local validation, remediation fixes | Implements approved scope; cannot self-certify independent audit gates |
| **Independent Auditor / Reviewer** | Read-only (distinct from author) | Four-pillar code review, functional parity verification against inventory, regression and test-quality verification | Never edits files under review; issues blocking verdict on unresolved critical/high (or first-publication) defects |

- **Read-only tool handoff**: When an Architect or Auditor runs without shell or write tools, the Coordinator or Developer executes repository discovery (`git status`, `git diff`) and verification commands, passing exact file paths, diffs, and literal observed outputs into the read-only worker packet.
- **Cross-model / cross-tool review**: A high-leverage pattern is implementing a branch in one harness or model and running the read-only independent audit in a second harness or model using the exact same diff and checklist.
- **Single-worker honest fallback**: When only one session is available, execute the same artifact contracts sequentially, label verification explicitly as **self-review**, and queue independent sign-off for a separate session or tool ([core/orchestration-policy.md](../../core/orchestration-policy.md#single-worker-honest-fallback)).

### Workspace and Scope Isolation

When multiple agents or harnesses operate on the same repository concurrently:

1. **No shared concurrent write tree**: Never let two writers modify the same files in the same working directory simultaneously.
2. **Isolate by Git worktree or branch**: Assign each concurrent writer its own Git worktree and dedicated purpose branch (`feature/`, `refactor/`, `fix/`), or strictly partition write ownership to disjoint directories/files ([../operations/git-workflow-and-worktrees.md](../operations/git-workflow-and-worktrees.md), [core/orchestration-policy.md](../../core/orchestration-policy.md)).
3. **Single owner for shared surfaces**: Treat shared manifests, lockfiles, schemas, and registries as explicitly owned by one integration owner; synchronize contract revisions before dependent workers resume.
4. **Aligned root instructions**: Keep repository-level `./AGENTS.md` as the portable bootstrap shared across harnesses so tools do not drift onto conflicting rules.

### Cross-Session and Cross-Tool Handoff

Because separate sessions and AI harnesses do not share private conversation memory, persist handoff state in portable project records rather than relying on chat scrollback:

1. **Canonical portable project memory (`.agents/`)**: Per [core/memory-policy.md](../../core/memory-policy.md), store portable continuity records under the project's `.agents/` directory (`START-HERE.md`, `state.md`, `decisions/overrides.md`, active task cards, and checkpoints using [templates/CHECKPOINT.md](../../templates/CHECKPOINT.md))—never leaking secrets or host-specific personal paths.
2. **Optional Obsidian navigation**: Teams that optionally mirror project notes into a personal Obsidian vault keep it strictly outside the shared `docs` clone and secondary to `.agents/` ([integrations/obsidian.md](../../integrations/obsidian.md)).
3. **Standard handoff sequence**:
   - Save work cleanly (local WIP commit on a dedicated branch or explicitly listed dirty/untracked files).
   - Update the portable checkpoint (`.agents/state.md` / checkpoint packet) with current branch, verified commit hash, observed test/validation commands and outcomes, open blockers, pending approvals, active ownership map, and the exact next safe step.
   - Instruct the receiving session or harness with the repository root, active branch, pointer to `.agents/START-HERE.md` (and any active refactoring or review artifacts), exact remaining scope, and last executed checks.
4. **Reconcile before editing**: The receiving agent must always verify live `git status`, active branch, and `HEAD` revision against the checkpoint before modifying any file ([core/memory-policy.md](../../core/memory-policy.md#checkpoints-and-safe-resumption)).

**Worked Example (Portable Cross-Tool Handoff Packet):**

```markdown
## Handoff Packet — Billing Module Refactoring
- **Branch / Revision**: `refactor/billing-boundary` @ `a1b2c3d` (clean working tree)
- **State Pointer**: `.agents/START-HERE.md`, `.agents/state.md`
- **Completed**: Phases 1–6 finished (functional inventory, characterization tests, incremental extraction of `billing/pricing.ts`).
- **Observed Validation**: `npm test` (42/42 passed), `npm run lint` (0 errors), `npm run typecheck` (0 errors).
- **Next Role & Exact Scope**: Independent read-only Auditor — inspect `git diff staging...HEAD` against `.agents/refactoring/functional-inventory.md` and emit a 4-pillar verdict.
- **Explicit Exclusions**: Do not edit files, do not merge to `staging`, and do not push.
```

## Implementation Cost and Maintenance

- **Initial setup cost**: Low—maintaining concise `.agents/` checkpoints and assigning explicit file ownership takes only a few lines per handoff.
- **Ongoing maintenance**: Eliminates expensive context re-discovery tokens, merge conflicts, and silent regressions across long-lived or multi-tool projects.

## Risks, Anti-Patterns, and Compatible Approaches

- **Common failure modes**:
  - Two harnesses editing overlapping files in one directory, producing corrupted or tangled diffs.
  - Relying on unverified memory from a stale checkpoint without checking live `git status` and `HEAD`.
  - Hardcoding personal machine paths or private vault paths inside shared project handoff files.
  - Allowing a single session to claim independent verification when no distinct reviewer ran.
- **Compatible complementary approaches**:
  - Git worktree isolation and atomic commits ([../operations/git-workflow-and-worktrees.md](../operations/git-workflow-and-worktrees.md)).
  - Independent 4-pillar code review ([../quality/code-review.md](../quality/code-review.md)).
  - Structured self-contained task prompts ([../ai/prompting.md](../ai/prompting.md)).

## Simpler Alternatives and Migration Path

- **Simpler default**: For a single developer in one tool, maintain only minimal `.agents/START-HERE.md` and `.agents/state.md` checkpoints at coherent milestones and disclose sequential self-review honestly.
- **Migration path**: Add isolated worktrees and dedicated read-only reviewer/auditor sessions as task complexity, refactoring risk, or concurrent multi-harness work grows.

## Versioned Primary References

| Reference | Version / Edition | Date Checked | Notes |
|---|---|---|---|
| Owned local standards `SRC-005`, `SRC-008`, `SRC-037` (normalized) | Phase 1 curation (`0.1.0`) | 2026-12-21 | Architect/Developer/Auditor separation, cross-tool concurrency isolation, and handoff workflow |
| [core/orchestration-policy.md](../../core/orchestration-policy.md) | `0.1.0` | 2026-12-21 | DAG ownership, no duplicate contests, 3-attempt escalation, and single-worker honest fallback |
| [core/memory-policy.md](../../core/memory-policy.md) | `0.1.0` | 2026-12-21 | Three-store separation, portable `.agents/` checkpoints, and Git reconciliation before editing |

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.anthropic.com/engineering/building-effective-agents | Anthropic Engineering | Building Effective Agents (Dec 2024) | 2026-12-21 | Orchestrator-worker, sectioning, and evaluator-optimizer delegation patterns |
| https://git-scm.com/docs/git-worktree | Git Project | Git Official Documentation: git-worktree (2.x) | 2026-12-21 | Filesystem and branch isolation primitives for concurrent workers |
| https://en.wikipedia.org/wiki/Amdahl%27s_law | Gene Amdahl (AFIPS, 1967) | Amdahl's Law | 2026-12-21 | Upper bound on parallel speedup given serial integration overhead |
| https://www.anthropic.com/engineering/multi-agent-research-system | Anthropic Engineering | How we built our multi-agent research system (Jun 13, 2025) | 2026-12-21 | Token use relative to chat, research evaluation gain, and poor fit for most coding tasks |
| https://arxiv.org/abs/2503.13657v3 | Mert Cemri et al. | Why Do Multi-Agent LLM Systems Fail?, v3 (Oct 26, 2025) | 2026-12-21 | Failure taxonomy from 1,600+ annotated traces across 7 frameworks |

## Extended Guidance

### Companion Standalone References

All coordination sub-disciplines deferred in Phase 1 now have dedicated standalone knowledge articles:
- **Scheduling, concurrency, and write ownership**: [Task Graphs, Safe Parallelism, and File Ownership](./task-graph-and-parallelism.md) (`knowledge.collaboration.task-graph`, `knowledge.collaboration.parallelism`, `knowledge.collaboration.ownership`).
- **Staged merging and durable context state**: [Integration Gates and Durable Checkpoints](./integration-and-checkpoints.md) (`knowledge.collaboration.integration`, `knowledge.collaboration.checkpoints`).
- **Dispute arbitration and human escalation**: [Technical Conflict Resolution and Escalation](./conflict-resolution-and-escalation.md) (`knowledge.collaboration.conflict-resolution`, `knowledge.collaboration.escalation`).
- **Capability-tiered routing**: [Model Selection for Multi-Agent Engineering Workflows](./model-selection.md) (`knowledge.collaboration.model-selection`).

### Objective Parallelism Criteria & Structured Handoff Contract

Multi-agent delegation is bounded by Amdahl's Law plus serialization/review overhead:
- **Delegate in parallel only when**: (1) shared interface contracts are already frozen, (2) file write sets (`owned_paths`) are strictly disjoint, (3) every subtask carries an executable verification command, and (4) each subtask has enough scoped work (>= 15–30 min equivalent) to amortize worktree creation and integration review.
- **Execute serially when**: diagnosing an unknown root cause, refactoring shared core types/schemas, or applying localized single-file fixes.

```yaml
# handoff-packet.yaml (unexecuted example)
task_id: T-042
from_role: role.architect
to_role: role.backend
branch: feat/cursor-pagination
worktree_path: ../wt-cursor-pagination
owned_paths: ["src/api/pagination.ts", "tests/api/pagination.test.ts"]
read_only_contracts: ["openapi/v1.yaml"]
verification_commands: ["npm test -- tests/api/pagination.test.ts", "npm run typecheck"]
open_risks: ["Composite index required on (created_at DESC, id DESC)"]
```

#### What the evidence says about cost

- Anthropic measured agents at about **4 times the tokens of a chat**, and multi-agent systems at about **15 times the tokens of a chat**. Both figures compare with chat. The often-quoted "4 times a single agent" is a misreading. Dividing the two suggests roughly 3.75 times a single agent, but nobody measured that directly.
- The same article reports a 90.2% gain over a single agent on Anthropic's internal **research** evaluation. It also says that most coding tasks have fewer parts that can truly run in parallel, and that work needing shared context or many dependencies is a poor fit today ([How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)).
- The MAST study annotated more than 1,600 traces from 7 frameworks and grouped 14 failure modes into system design, misalignment between agents, and task verification ([arXiv:2503.13657v3](https://arxiv.org/abs/2503.13657v3)). Adding agents adds the second group.

For coding, start with one agent plus one independent reviewer. Fan out for independent searches, or for modules whose contracts are already frozen.

#### Measure before you scale

| Metric | How to compute it | Stop and reconsider when |
|---|---|---|
| Token ratio | Multi-agent tokens / single-agent tokens on the same task | Quality or elapsed time does not improve enough to pay for it |
| Handoff overhead | Tokens spent on instructions, tool schemas and handoffs / total tokens | It exceeds the tokens spent on the work |
| Rework rate | Handoffs rejected at integration / all handoffs | It rises: contracts or ownership are unclear |
| Net speedup | Single-agent time / (planning + slowest worker + integration and fixes) | It is 1 or less |

Run at least five of your own tasks both ways, including three tightly coupled ones, with the same model and tools. Count merge fixes as part of the time. Published ratios do not transfer to your repository.

### Validation Checklist & Evidence Note

- **Validation checklist**:
  - [ ] Every delegated task specifies exact `owned_paths`, read-only contracts, and runnable verification commands.
  - [ ] Shared lockfiles, indexes, and changelogs are owned exclusively by the final integration step.
  - [ ] Handoffs carry concrete file paths, Git SHAs, and command results rather than narrative summaries.
- **Evidence note**: Observed multi-agent speedup depends heavily on codebase modularity and model generation; measure end-to-end wall-clock time (including conflict resolution and rework) locally before exceeding 2–4 concurrent write branches.

