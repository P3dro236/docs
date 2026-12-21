---
id: knowledge.ai.agents
title: "AI Agents and Execution Harnesses: Bounded Loops, Sandboxing, and Reliability"
kind: knowledge
domain: ai
status: active
version: 0.1.0
aliases: [ai-agents, agentic-workflows, agent-harness, sandboxing, excessive-agency, knowledge.ai.harnesses]
covers: [knowledge.ai.agents, knowledge.ai.harnesses]
tags: [ai, agents, harnesses, orchestration, security]
depends_on: [core.approvals, core.security-policy, knowledge.ai.prompting]
related: [knowledge.ai.tools, knowledge.ai.context, knowledge.ai.model-evaluation, knowledge.collaboration.task-graph]
sources: ["https://www.anthropic.com/engineering/building-effective-agents", "https://genai.owasp.org/resource/owasp-top-10-for-llm-applications-2025/", "https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents"]
updated: 2026-12-21
---

# AI Agents and Execution Harnesses: Bounded Loops, Sandboxing, and Reliability

## Problem, Applicability, and Counterexamples

Enables language models to inspect environment state, invoke tools iteratively, and solve multi-step tasks whose exact control flow cannot be hardcoded—while strictly bounding runaway token loops, prompt-injection side effects, and non-deterministic failures.

**When to use**: Open-ended software engineering, incident triage, research synthesis, multi-document investigation, and adaptive multi-tool workflows where step count and branching depend on intermediate tool outputs.

**When to avoid / Counterexamples**:
- **Never wrap a fixed deterministic pipeline inside an autonomous agent loop** (ETL, invoice extraction, webhook dispatch, single-step classification)—deterministic code or a fixed one- or two-step LLM workflow does not resend a growing history on every turn, does not choose the wrong tool, and is easier to audit. Use the cost model below instead of a generic multiplier.
- Do not grant autonomous write/deploy/payment loops without deterministic verification hooks and human approval gates (`core/approvals.md`, OWASP `LLM06:2025` Excessive Agency).

**Prerequisites**: Strict tool contracts ([Tools and MCP](./tools-and-mcp.md)), structured output validation ([Structured Output and Streaming](./structured-output-and-streaming.md)), and evaluation/tracing ([Model Evaluation and Tracing](./model-evaluation-and-tracing.md)).

## Mechanism and Worked Example

### Agentic Loops vs. Deterministic Composable Workflows
Follow Anthropic's complexity ladder—stop at the lowest tier that passes your eval suite:
1. **Single augmented LLM call**: Prompt + retrieval + strict JSON Schema.
2. **Composable fixed workflows**: Prompt chaining (sequential gates), routing (classify -> specialized handler), parallel sectioning/voting, or evaluator-optimizer (generate -> deterministic checker/critic -> bounded revise).
3. **Autonomous agent loop**: Model dynamically selects tools and observes results until emitting a terminal answer or hitting a hard budget ceiling.

**Mandatory loop termination budgets**: Every agent invocation MUST enforce hard limits in harness code (never rely on prompt wording alone):
- `max_steps` (e.g., 6–15 tool rounds)
- `max_cost_usd` / `max_total_tokens`
- `wall_clock_timeout_ms`
- **Loop / thrashing detector**: Abort or escalate if the agent emits identical failing tool calls twice consecutively or repeats the same error class across 2 remediation attempts ([Conflict Resolution and Escalation](../collaboration/conflict-resolution-and-escalation.md)).

### Agent Execution Harnesses, State Persistence, and Sandboxing
The **execution harness**—not the model prompt—is the authoritative security and reliability boundary:
- **Execution isolation**: Run code execution, shell commands, or browser automation inside ephemeral containers or microVMs (Firecracker / gVisor / read-only rootfs + non-root + restricted egress, see [Container and Network Hardening](../security/container-and-network-hardening.md)) scoped to a single workspace directory or Git worktree.
- **Policy & approval interceptor**: Intercept every tool call *before* execution. Classify tools as `read_only`, `workspace_write`, or `external_mutating` (Git push, deploy, email, payment, DB write); require server-side RBAC/ABAC checks and explicit human confirmation for `external_mutating` actions.
- **Context hygiene & truncation**: Cap individual tool-result payloads (e.g., 4–16 KiB + pointer to artifact file) so a single verbose `cat` or `npm test` dump never blows out the context window; persist durable run state (`step_id`, `messages`, `tool_results`, `cost_usd`) to SQLite/PostgreSQL so interrupted runs can resume or audit cleanly.
- **Verification-driven convergence**: Pair coding/ops agents with deterministic ground-truth checks (compiler, unit tests, schema validator, linter) so the harness feeds objective pass/fail feedback back into the loop rather than letting the model self-certify.

### Estimating What a Loop Costs

Every turn resends the conversation so far. With a first prompt of $P$ tokens and $D$ tokens added per turn, $N$ turns send

$$\text{input tokens} = N P + \frac{N (N - 1)}{2} D$$

For $P = 4000$ and $D = 1500$, two turns send 9,500 input tokens and ten turns send 107,500, about 11 times as many. Prefix caching lowers the price of the repeated part, not the count, and depends on the provider's cache rules ([Caching, Quotas, and Token Cost](./caching-quotas-and-token-cost.md)).

Compare options by the cost of a **correct** result, including failed attempts and escalations:

$$\text{cost per success} = \frac{\text{total cost of all attempts}}{\text{tasks that passed the check}}$$

For a router that tries a small model first and escalates a share $e$ of tasks, the average cost is $c_{\text{small}} + c_{\text{check}} + e \, c_{\text{large}}$. With costs of 1, 0.2 and 10, routing beats always using the large model only while $e < 0.88$. That ignores tasks the check wrongly accepts, so measure those too.

To choose, run the same 30 or more tasks through each option, repeat each at least three times, and record pass rate, tokens, price, elapsed time and wrong acceptances. Do not carry a multiplier from another team or model into your plan.

### Objective Decision Criteria & File Structure
| Task Shape | Recommended Topology | Rationale |
|---|---|---|
| Known fixed steps (extract -> validate -> save) | Deterministic workflow / prompt chain | Zero tool-selection errors; bounded latency & cost |
| Open-ended search + code edit + test loop | Bounded autonomous agent inside sandboxed harness | Step count depends on live compiler/test feedback |
| Multi-module large milestone | Orchestrator + scoped subagents with disjoint `owned_paths` | Prevents context bloat and cross-file conflicts |

```text
src/agent-harness/
  loop.ts                 # Bounded step/token/timeout loop + thrash detector
  policy-gate.ts          # Tool risk classification + human approval hook
  sandbox-runner.ts       # Ephemeral container / worktree command executor
  state-store.ts          # Durable SQLite/Postgres run & checkpoint log
  output-guard.ts         # Tool output truncation + secret/PII redaction
```

**Worked Example (bounded agent harness loop with approval & thrash guard in TypeScript):**

```typescript
// Tested with a stub model — bounded agent harness enforcing step, cost, thrash, and approval gates
export interface HarnessLimits { maxSteps: number; maxCostUsd: number; timeoutMs: number; }

export async function runBoundedAgent(goal: string, limits: HarnessLimits, ctx: RunContext) {
  const deadline = Date.now() + limits.timeoutMs;
  let spentUsd = 0;
  let lastErrorSig = "";
  let repeatedErrors = 0;
  const messages: Message[] = [{ role: "user", content: goal }];

  for (let step = 0; step < limits.maxSteps; step++) {
    if (Date.now() > deadline) return { status: "timeout", messages };
    const signal = AbortSignal.timeout(Math.max(1, deadline - Date.now())); // a hung call must not outlive the deadline
    const reply = await ctx.llm.complete({ messages, tools: ctx.allowedTools, signal });
    spentUsd += reply.usage.costUsd;
    if (spentUsd > limits.maxCostUsd) return { status: "budget_exceeded", spentUsd };
    if (!reply.toolCalls.length) return { status: "completed", output: reply.text, spentUsd };

    // Every tool result must follow the assistant turn that requested it, or providers reject the history.
    messages.push({ role: "assistant", content: reply.text, toolCalls: reply.toolCalls });
    for (const call of reply.toolCalls) {
      if (ctx.isMutating(call.name) && !(await ctx.requestApproval(call))) {
        messages.push({ role: "tool", id: call.id, content: "ACTION_DENIED_BY_POLICY" });
        continue;
      }
      const res = await ctx.executeSandboxed(call.name, call.args);
      if (!res.ok) {
        const sig = `${call.name}:${res.errorCode}`;
        repeatedErrors = sig === lastErrorSig ? repeatedErrors + 1 : 1;
        lastErrorSig = sig;
        if (repeatedErrors >= 2) return { status: "escalate_thrashing", sig };
      } else {
        lastErrorSig = ""; // only consecutive failures count as thrashing
      }
      messages.push({ role: "tool", id: call.id, content: truncateAndRedact(res.output, 8000) });
    }
  }
  return { status: "max_steps_reached", spentUsd };
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for fixed workflows; Medium–High for hardened autonomous harnesses (sandboxes, durable state, tracing, eval suites, approval UI).
- **Performance & scalability**: Agentic latency and token cost multiply super-linearly with step count because each turn re-sends growing history (use prefix caching—see [Caching, Quotas, and Token Cost](./caching-quotas-and-token-cost.md)—and tool output truncation to keep turn costs flat).
- **Testing strategy**: Test the harness deterministically using scripted fake LLM responses covering `maxSteps`, `maxCostUsd`, timeout, denied approval, repeated tool failure escalation, and prompt-injection tool attempts—plus end-to-end eval suites against real models.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Building an autonomous agent when a 20-line deterministic workflow works; trusting system prompt wording ("do not delete files") instead of harness permission enforcement; letting tool calls return 200 KB of unfiltered logs into context; running untrusted agent-generated code directly on the host OS without container/microVM isolation; omitting `max_steps`/`max_cost_usd` caps (infinite retry billing disasters); exposing raw credentials inside prompt context instead of injecting secrets strictly inside server-side tool adapters.
- **Multi-agent guidance**: Keep subagent harnesses narrow—give each worker only the 3–6 tools required for its role, enforce disjoint `owned_paths`, and require independent verification before integration ([Task Graphs and Parallelism](../collaboration/task-graph-and-parallelism.md)).
- **Compatible approaches**: Pair with [Tools and MCP](./tools-and-mcp.md), [Context and Memory](./context-and-memory.md), and [Model Evaluation and Tracing](./model-evaluation-and-tracing.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Fixed 1–3 step deterministic pipeline with strict JSON Schema validation and zero autonomous looping.
- **Migration path**: Single structured call -> fixed composable workflow (router / evaluator-optimizer) -> read-only bounded agent -> sandboxed + approval-gated mutating agent harness.
- **Validation checklist**:
  - [ ] Task genuinely requires dynamic branching (deterministic workflow ruled out).
  - [ ] Harness enforces hard `max_steps`, `max_cost_usd`, timeout, and repeated-error escalation caps.
  - [ ] Mutating/external tools require server-side authz + approval gates outside model control.
  - [ ] Code/shell tools execute inside isolated sandboxes with truncated, redacted outputs.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.anthropic.com/engineering/building-effective-agents | Anthropic Engineering | Building Effective Agents (Dec 2024, enduring reference) | 2026-12-21 | Distinguishing deterministic workflows from autonomous agents and keeping architectures composable |
| https://genai.owasp.org/resource/owasp-top-10-for-llm-applications-2025/ | OWASP GenAI Security Project | OWASP Top 10 for LLM Applications 2025 | 2026-12-21 | LLM01 Prompt Injection, LLM06 Excessive Agency, and LLM10 Unbounded Consumption controls |
| https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents | Anthropic Engineering | Effective Context Engineering for AI Agents (2025) | 2026-12-21 | Managing harness tool outputs, context compaction, and long-horizon agent reliability |
