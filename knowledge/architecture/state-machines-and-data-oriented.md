---
id: knowledge.architecture.state-machines
title: "Finite State Machines (Statecharts), Data-Driven Architecture, and Data-Oriented Design"
kind: knowledge
domain: architecture
status: active
version: 0.1.0
aliases: [fsm, state-machines, statecharts, scxml, xstate, data-driven, data-oriented, dod, soa, ecs, knowledge.architecture.data-driven, knowledge.architecture.data-oriented]
covers: [knowledge.architecture.state-machines, knowledge.architecture.data-driven, knowledge.architecture.data-oriented]
tags: [architecture, state-machines, data-driven, data-oriented, performance]
depends_on: [knowledge.engineering.kiss]
related: [knowledge.architecture.mvc, knowledge.architecture.domain-model, knowledge.security.authorization]
sources: ["https://www.w3.org/TR/scxml/", "https://stately.ai/docs/xstate/v5", "https://www.dataorienteddesign.com/dodbook/", "https://en.wikipedia.org/wiki/Inner-platform_effect"]
updated: 2026-12-21
---

# Finite State Machines (Statecharts), Data-Driven Architecture, and Data-Oriented Design

## Problem, Applicability, and Counterexamples

Eliminates illegal workflow/UI states mathematically via explicit transition graphs, decouples fast-changing configuration data from stable engine code, and unlocks 5x–20x CPU throughput in compute/memory-bound loops by aligning data layouts with hardware cache lines.

**When to use**:
- **State Machines / Statecharts**: Order/payment/subscription lifecycles, connection/sync protocols (WebSocket/BLE/USB/MIDI), multi-step UI wizards, media players, and Saga orchestrators.
- **Data-Driven Design**: Pricing/plan matrices, feature flags, validation/routing tables, UI form schemas, game entity stats, and hardware device parameter maps (e.g., DSP/MIDI control maps).
- **Data-Oriented Design (DOD)**: Game simulations (ECS), real-time audio/DSP buffers, high-frequency telemetry/analytics kernels, graphics/physics loops, and hot inner loops where CPU L1/L2 cache misses dominate runtime.

**When to avoid / Counterexamples**:
- **Never apply Data-Oriented Struct-of-Arrays (SoA) across standard I/O-bound CRUD web APIs**—network and SQL latency dominate by 1,000x, and DOD trades away everyday readability for nanosecond cache-line wins.
- **Never let Data-Driven configuration evolve into an untestable Turing-complete JSON/YAML programming language** ("Inner-Platform Effect": custom `if`/`loop`/`eval` inside JSON)—keep declarative data strictly bounded to flat tables/schemas and write real branching logic in typed host code!

## Mechanism and Worked Example

### Finite State Machines and Hierarchical Statecharts
A **Finite State Machine (FSM)** defines a closed tuple `(States, InitialState, Events, Guards, TransitionTable, Actions)`. Any `(currentState, event)` pair not explicitly present in the table is **rejected (fail-closed)**—making skipped payment steps, double refunds, or zombie reconnect states structurally impossible!
- **Statecharts (David Harel, 1987; W3C SCXML; XState v5 stable / v6 beta)**: Extend flat FSMs with **hierarchical (nested) states** (avoiding combinatorial state explosion), **orthogonal (parallel) regions** (e.g., `network: online|offline` running alongside `editor: clean|dirty`), **entry/exit actions**, and **delayed transitions/timeouts**.
- **Persistence invariant**: Store the explicit `status` column constrained by a SQL `CHECK` constraint matching the machine's legal state set, and record transitions in an append-only `state_transitions` audit table when history matters.

### Data-Driven Architecture (Declarative Rules & Schema Bounds)
Separates a **small, thoroughly tested deterministic engine** from **versioned declarative data tables** (JSON/TOML/YAML/SQL) validated against a strict JSON Schema / Zod contract at build and startup:
- Ideal when business parameters, plan quotas, hardware register maps, or game balance stats change far more frequently than engine mechanics.
- **Hard boundary rule**: Declarative data may define *values, mappings, allowlists, and finite state transition tables*—the moment stakeholders ask for arbitrary nested loops, variables, or custom expressions in JSON, stop and express that logic as real compiled/tested code (or a sandboxed embedded language like Lua/Wasm if user scripting is genuinely a product requirement).

### Data-Oriented Design (DOD), Cache Locality, and SoA vs. AoS
Modern CPUs execute instructions ~100x faster than main DRAM can fetch a missed 64-byte cache line (~1 ns L1 hit vs. ~70–100 ns DRAM miss). Traditional OOP **Array of Structs (AoS)** scattered across heap pointers wastes cache lines loading cold fields (`name`, `debugMetadata`) alongside hot numeric fields (`x`, `y`, `vx`, `vy`) and prevents hardware prefetching + SIMD vectorization:
- **Struct of Arrays (SoA)**: Store contiguous typed arrays per hot attribute (`Float32Array` / `Vec<f32>` for `posX[]`, `posY[]`, `velX[]`, `velY[]`), iterating linearly over tight indices (`for i in 0..n`). Every 64-byte cache line holds 16 useful `f32` values with zero pointer chasing!
- **Entity-Component-System (ECS)**: Applies DOD to games/simulations—Entities are plain integer IDs, Components are contiguous POD data arrays, and Systems are pure loops transforming specific component tuples.
- **Profile first**: Only refactor into SoA/DOD after hardware profiling (`perf stat` L1/LLC cache-miss counters, Tracy, VTune, Flamegraphs) proves memory bandwidth/cache misses are the true bottleneck.

**Worked Example (unexecuted data-driven Order FSM transition table + DOD SoA hot loop in TypeScript):**

```typescript
// Unexecuted example 1 — Fail-closed table-driven Finite State Machine
type OrderState = "draft" | "open" | "paid" | "shipped" | "cancelled" | "refunded";
type OrderEvent = "SUBMIT" | "PAY" | "SHIP" | "CANCEL" | "REFUND";

const ORDER_TRANSITIONS: Record<OrderState, Partial<Record<OrderEvent, OrderState>>> = {
  draft:     { SUBMIT: "open", CANCEL: "cancelled" },
  open:      { PAY: "paid", CANCEL: "cancelled" },
  paid:      { SHIP: "shipped", REFUND: "refunded" },
  shipped:   { REFUND: "refunded" },
  cancelled: {},
  refunded:  {},
};

export function nextOrderState(state: OrderState, event: OrderEvent): OrderState {
  const next = ORDER_TRANSITIONS[state][event];
  if (!next) throw new Error(`Illegal state transition: ${state} --(${event})--> ?`);
  return next;
}

// Unexecuted example 2 — Data-Oriented Design (Struct of Arrays for tight cache-line/SIMD iteration)
export interface ParticleBatchSoA {
  readonly count: number;
  readonly x: Float32Array;
  readonly vx: Float32Array;
}
export function stepParticles(b: ParticleBatchSoA, dt: number): void {
  for (let i = 0; i < b.count; i++) b.x[i] += b.vx[i] * dt; // Contiguous linear memory access
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Very low for plain table-driven FSMs (20 lines, zero dependencies); Low–Medium for Statechart libraries (`XState v5`); Low for schema-validated Data-Driven configs; Medium–High for DOD/ECS (higher cognitive load for CRUD developers, requires disciplined profiling).
- **Performance & scalability**: FSM transition lookup is $O(1)$ nanoseconds; DOD SoA routinely delivers 4x–20x speedups and dramatic GC pause elimination in games, DSP audio, and batch numerical pipelines.
- **Testing strategy**: Exhaustively test *every* `(state, event)` matrix cell of an FSM (asserting all illegal transitions throw cleanly!); validate Data-Driven configs against JSON Schema in CI on every commit; benchmark DOD kernels with microbenchmarks + CPU cache-miss profiling before and after.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Replacing a clear 5-state FSM with 6 independent booleans (`isDraft`, `isPaid`, `isCancelled`, `isRefunded` -> $2^6 = 64$ mostly illegal combinations!); letting Data-Driven JSON turn into an untestable "Inner-Platform" scripting language with zero static checks; using `XState` for trivial 2-state toggles; applying DOD/SoA prematurely to I/O-bound REST APIs; letting documentation state diagrams drift out of sync with actual transition tables (generate Mermaid `stateDiagram-v2` directly from `ORDER_TRANSITIONS`!).
- **Multi-agent guidance**: Instruct agents implementing any multi-step lifecycle (orders, jobs, uploads, device connections, AI runs) to define an explicit typed transition table first, mirror its states in DB `CHECK` constraints, and add tests proving illegal transitions fail closed.
- **Compatible approaches**: Pair FSMs with [UI Presentation Architectures](./ui-presentation-architectures.md), [Domain Model](./domain-model-and-transaction-script.md), and [Authorization and Business Rules](../security/authorization-and-access-control.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: A 20-line typed `Record<State, Partial<Record<Event, State>>>` transition table + SQL `CHECK` constraint for lifecycles; Zod/JSON-Schema-validated static config files for Data-Driven rules; standard clean objects/arrays until profiling proves cache-miss bottlenecks require DOD.
- **Migration path**: Ad-hoc boolean flags -> explicit enum + table-driven FSM -> hierarchical Statechart (`XState v5`) for complex nested UI/protocol concurrency; AoS objects -> profile cache misses -> convert only hot inner-loop data structures to SoA.
- **Validation checklist**:
  - [ ] Lifecycles use an explicit closed state set and fail-closed transition table (zero boolean-flag soup).
  - [ ] Every legal and illegal `(state, event)` pair is covered by automated tests.
  - [ ] Data-Driven configs are schema-validated in CI and never embed ad-hoc Turing-complete scripting.
  - [ ] Any Data-Oriented SoA/ECS optimization is justified by measured profiler cache/latency data.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.w3.org/TR/scxml/ | W3C | State Chart XML (SCXML) Recommendation (2015) | 2026-12-21 | Formal hierarchical statechart semantics derived from David Harel's statecharts |
| https://stately.ai/docs/xstate/v5 | Stately / David Khourshid | XState v5 Stable Documentation (v6 beta active, 2026) | 2026-12-21 | Executable statecharts and actor-based workflow modeling in TypeScript/JavaScript |
| https://www.dataorienteddesign.com/dodbook/ | Richard Fabian | Data-Oriented Design (2018) | 2026-12-21 | CPU cache-line locality, Struct-of-Arrays (SoA) vs. AoS, and data transformation architecture |
| https://en.wikipedia.org/wiki/Inner-platform_effect | Software Engineering Literature | The Inner-Platform Effect Anti-Pattern | 2026-12-21 | Failure mode of over-generalizing data-driven configuration into a poorly engineered inner programming language |
