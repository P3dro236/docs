---
id: knowledge.architecture.microservices
title: "Microservices, Serverless Compute, and Plugin-Based (Microkernel) Architectures"
kind: knowledge
domain: architecture
status: active
version: 0.1.0
aliases: [microservices, distributed-monolith, serverless, faas, plugin-based, microkernel, extensibility, knowledge.architecture.serverless, knowledge.architecture.plugin-based]
covers: [knowledge.architecture.microservices, knowledge.architecture.serverless, knowledge.architecture.plugin-based]
tags: [architecture, microservices, serverless, plugin-based, microkernel, scalability]
depends_on: [knowledge.architecture.layered, knowledge.architecture.ddd, core.approvals]
related: [knowledge.architecture.event-driven, knowledge.operations.kubernetes, knowledge.operations.cloud]
sources: ["https://samnewman.io/books/building_microservices_2nd_edition/", "https://www.oreilly.com/library/view/fundamentals-of-software/9781098175504/", "https://martinfowler.com/articles/serverless.html"]
updated: 2026-12-21
---

# Microservices, Serverless Compute, and Plugin-Based (Microkernel) Architectures

## Problem, Applicability, and Counterexamples

Evaluates three high-impact macro-architectural styles—independent network services, event-triggered scale-to-zero compute, and extensible microkernel cores—using concrete organizational, latency, failure-mode, and cost criteria rather than hype.

**When to use**:
- **Microservices**: Multi-team organizations (>= 20–30+ engineers / 3+ autonomous squads) hitting genuine deployment contention, isolated compliance boundaries, or radically different hardware/scaling needs (e.g., GPU AI worker vs. stateless API).
- **Serverless**: Spiky, intermittent, event-driven tasks (webhooks, scheduled cron, media/thumbnail transforms, low-traffic APIs) where paying for 24/7 idle compute wastes money.
- **Plugin-Based (Microkernel)**: Products whose core workflow is stable while volatile domain rules, integrations, or third-party extensions vary rapidly (IDEs, browsers, audio DAWs/DSP hosts, CI runners, payment/storage adapters, agent tool hosts).

**When to avoid / Counterexamples**:
- **Do NOT start a greenfield startup or 1–10 developer project with microservices**—Conway's Law and the Fallacies of Distributed Computing impose massive network, testing, observability, and operational drag before you even validate product-market fit!
- Do not deploy steady, high-QPS CPU-bound workloads or long-lived stateful WebSocket hubs onto per-millisecond FaaS functions—cost inversion and cold starts/timeouts degrade both latency and budget compared to containers.

## Mechanism and Worked Example

### Microservices: Objective Extraction Criteria and Distributed Costs
Extract a Bounded Context out of a [Modular Monolith](./pragmatic-architecture-and-boundaries.md) **only when** one or more verifiable bottlenecks hold:
1. **Organizational scaling**: Multiple independent teams block each other's release trains on one codebase despite strong modular boundaries.
2. **Heterogeneous resource/runtime needs**: A subsystem needs GPUs, Rust/C++ native DSP, or 100x burst scaling independent of the core web API.
3. **Strict security / regulatory blast-radius isolation**: Isolating PCI cardholder handling or untrusted code execution into a separate network/IAM boundary.

**Non-negotiable microservice invariants (Sam Newman, *Building Microservices* 2nd ed.)**:
- **Database-per-service ownership**: Each service owns its private schema/DB exclusively. Other services communicate *only* through versioned APIs or events—sharing mutable tables across services produces a **Distributed Monolith** (all the coupling of a monolith + all the latency and partial failures of a network!).
- **Independent deployability**: Deploying Service A must *never* require lockstep deployment of Service B (enforce backward-compatible contracts and Expand-Contract rollouts).
- **Distributed resilience tax**: Every network hop requires hard timeouts, retries with jitter, circuit breakers, W3C distributed tracing, centralized logs, and automated contract tests (`knowledge.operations.monitoring`).

### Serverless / Event-Triggered Compute Architecture
Runs stateless functions or scale-to-zero containers (AWS Lambda, Google Cloud Run, Cloudflare Workers, Vercel Fluid Compute) triggered directly by HTTP, queues, schedules, or object-storage events:
- **Strengths**: Zero OS patching, automatic burst concurrency, near-zero idle spend for infrequent workloads.
- **Key engineering constraints**:
  1. **Database connection exhaustion**: 500 concurrent FaaS invocations opening direct PostgreSQL TCP connections will immediately exhaust `max_connections`—always route through a transaction pooler (**PgBouncer** / RDS Proxy) or HTTP-native DB drivers!
  2. **Cold starts & execution limits**: Keep function bundles lean (tree-shaken, minimal native bloat), use lightweight runtimes (Go, Rust, V8 isolates, Node/Python slim) for latency-sensitive HTTP paths, and respect hard duration/memory caps.
  3. **Runaway billing protection**: Always set explicit `reserved_concurrency` / `max_instances` caps and dead-letter queues so an infinite trigger loop (`S3 upload -> Lambda -> writes to same S3 bucket!`) cannot rack up thousands of dollars ([Cloud Strategy and Cost Optimization](../operations/cloud-and-cost-optimization.md)).

### Plugin-Based (Microkernel) Architecture and Extension Sandboxes
Splits a system into two clean halves (Richards & Ford, *Fundamentals of Software Architecture*, 2nd ed. 2025):
- **Core System**: Minimal, stable lifecycle engine, plugin registry/discovery, configuration, shared domain primitives, and strict fault/security boundaries. Keep the core intentionally **boring and slow-changing**.
- **Plug-in Modules**: Independent extensions implementing a strictly versioned **Extension Contract** (`apiVersion`, lifecycle hooks `init`/`execute`/`dispose`, declared capabilities/permissions).
- **Isolation & fault containment**:
  - *Trusted internal plugins* (payment gateways, LLM adapters, storage backends): Run in-process behind strict TypeScript/Go/Rust interfaces with try/catch error boundaries and timeouts.
  - *Untrusted third-party/user plugins*: Run **out-of-process** (WebAssembly / WASI sandbox, isolated Worker, subprocess over framed JSON-RPC / MCP `2026-07-28`, or container) with explicit capability allowlists, memory/CPU caps, and zero ambient access to host filesystem or secrets!

**Worked Example (versioned Microkernel plugin contract with a caller deadline in TypeScript):**

```typescript
// Tested — Microkernel plugin registry enforcing contract version and a caller-side deadline
export interface PluginContract {
  readonly id: string;
  readonly apiVersion: "1.0";
  readonly capabilities: readonly ("read:preset" | "transform:audio")[];
  execute(input: Readonly<Record<string, unknown>>, signal: AbortSignal): Promise<Record<string, unknown>>;
}

export class PluginKernel {
  private readonly plugins = new Map<string, PluginContract>();
  register(plugin: PluginContract): void {
    if (plugin.apiVersion !== "1.0") throw new Error(`Unsupported plugin API: ${plugin.apiVersion}`);
    if (this.plugins.has(plugin.id)) throw new Error(`Duplicate plugin id: ${plugin.id}`);
    this.plugins.set(plugin.id, plugin);
  }
  async invoke(id: string, input: Record<string, unknown>, timeoutMs = 2000) {
    const plugin = this.plugins.get(id);
    if (!plugin) throw new Error(`Unknown plugin: ${id}`);
    const signal = AbortSignal.timeout(timeoutMs);
    const deadline = new Promise<never>((_, reject) => signal.addEventListener("abort", () => reject(signal.reason)));
    // The race frees the caller when a plugin ignores the signal. It does not stop the plugin.
    return Promise.race([plugin.execute(Object.freeze({ ...input }), signal), deadline]);
  }
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Lowest for in-process Microkernel plugins and small serverless webhooks; Very High for full Microservices (CI/CD per repo/service, service discovery, distributed observability, API contract governance, and on-call complexity).
- **Performance & scalability**: Microservices replace sub-microsecond in-process function calls with 1–20 ms serialized network hops; serverless delivers instant burst elasticity while paying a per-invocation/GB-s premium at sustained high utilization; Microkernel plugins scale feature breadth cleanly without bloating core deploys.
- **Testing strategy**: Microservices require consumer-driven contract tests + chaos/timeout tests; serverless requires local invocation + concurrency/connection-pool tests; Microkernel systems require a **Plugin Compatibility Test Suite (TCK)** verifying every plugin adheres to lifecycle, timeout, and error-isolation contracts.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Building a Distributed Monolith (shared DB + lockstep deploys); extracting "nano-services" (1 service per database table); serverless recursive trigger loops without `max_instances` caps; exhausting Postgres connections from unpooled Lambdas; letting a volatile Microkernel core break third-party plugins on minor releases; loading untrusted third-party plugins via dynamic `import()`/`eval()` inside the privileged host process without Wasm/subprocess sandboxing.
- **Multi-agent guidance**: Per `core/approvals.md`, proposing a split from monolith to microservices or adopting paid serverless platforms requires an explicit ADR justifying the operational/cost trade-off and explicit user approval.
- **Compatible approaches**: Pair Microservices with [Event-Driven Architecture and Sagas](./event-driven-and-sagas.md), [Kubernetes](../operations/kubernetes.md), and [Cloud Providers](../operations/cloud-providers-aws-gcp-azure-vercel.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: **Modular Monolith** + in-process **Plugin interfaces** for volatile integrations + selective **serverless functions** (or Cloud Run / worker container) only for bursty isolated tasks (webhooks, PDF/media/AI jobs).
- **Migration path**: Modular Monolith -> enforce module boundaries + internal plugins -> offload isolated bursty workers (serverless or worker container) -> extract a true network microservice *only* when team autonomy, compliance isolation, or heterogeneous hardware demand it.
- **Validation checklist**:
  - [ ] Microservice extraction is backed by an ADR proving a Modular Monolith cannot solve the concrete bottleneck.
  - [ ] Every network service owns its private database schema exclusively and deploys independently.
  - [ ] Serverless functions use pooled/HTTP DB access and hard `max_instances`/concurrency spend caps.
  - [ ] Microkernel plugins adhere to a versioned contract, with untrusted plugins isolated out-of-process/Wasm.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://samnewman.io/books/building_microservices_2nd_edition/ | Sam Newman | Building Microservices (2nd ed., O'Reilly, 2021) | 2026-12-21 | Extraction criteria, independent deployability, database-per-service invariant, and distributed monolith warnings |
| https://www.oreilly.com/library/view/fundamentals-of-software/9781098175504/ | Mark Richards & Neal Ford | Fundamentals of Software Architecture (2nd ed., O'Reilly, 2025) | 2026-12-21 | Microkernel (plugin-based), microservices, modular monolith, and fallacies of distributed computing |
| https://martinfowler.com/articles/serverless.html | Mike Roberts / Martin Fowler | Serverless Architectures (2018, enduring reference) | 2026-12-21 | FaaS/BaaS architectural traits, cold starts, state constraints, and scaling economics |
