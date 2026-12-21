---
id: knowledge.backend.rpc
title: "Action RPC (JSON-RPC / Connect / tRPC), gRPC (Protobuf), and Local IPC"
kind: knowledge
domain: backend
status: active
version: 0.1.0
aliases: [rpc, json-rpc, trpc, connectrpc, grpc, protobuf, ipc, unix-domain-sockets, named-pipes, knowledge.backend.grpc, knowledge.backend.ipc]
covers: [knowledge.backend.rpc, knowledge.backend.grpc, knowledge.backend.ipc]
tags: [backend, rpc, grpc, ipc, protocols, performance]
depends_on: [core.security-policy, knowledge.backend.rest]
related: [knowledge.architecture.microservices, knowledge.ai.tools, knowledge.backend.resilience]
sources: ["https://grpc.io/docs/what-is-grpc/core-concepts/", "https://protobuf.dev/programming-guides/proto3/", "https://www.jsonrpc.org/specification", "https://connectrpc.com/docs/introduction/"]
updated: 2026-12-21
---

# Action RPC (JSON-RPC / Connect / tRPC), gRPC (Protobuf), and Local IPC

## Problem, Applicability, and Counterexamples

Selects the optimal procedure-call or local-transport protocol when action semantics, compact binary streaming, zero-codegen monorepo type sharing, or ultra-low-latency same-host process communication outperform resource-centric HTTP REST.

**When to use**:
- **tRPC / typed server RPC**: Single-monorepo TypeScript web apps where one team owns both frontend and backend.
- **gRPC / ConnectRPC**: High-throughput internal polyglot microservice meshes, streaming RPCs, and strict binary schema contracts.
- **JSON-RPC 2.0**: Lightweight transport-agnostic developer protocols (LSP, MCP `2026-07-28`, blockchain/daemon CLIs).
- **Local IPC**: Desktop shells (Electron/Tauri UI <-> native daemon), CLI <-> background agent, local hardware bridges (USB/MIDI/DSP daemons).

**When to avoid / Counterexamples**:
- Do not expose raw HTTP/2 gRPC directly to public third-party browsers (browsers lack raw HTTP/2 trailer control—use **ConnectRPC**, gRPC-Web, or a REST/OpenAPI public edge facade!).
- Do not choose tRPC when you must support external mobile apps (Swift/Kotlin) or public third-party integrators (tRPC relies on shared TypeScript compilation rather than a language-neutral IDL).

## Mechanism and Worked Example

### Action-Oriented RPC (JSON-RPC 2.0, ConnectRPC, tRPC)
Models endpoints directly as typed procedures (`billing.voidInvoice(req) -> res`) without shoehorning verbs into artificial REST nouns:
- **tRPC**: Zero-codegen end-to-end TypeScript inference across monorepo client/server paired with Zod input validation—eliminates OpenAPI glue for single-team TS apps.
- **JSON-RPC 2.0**: Simple request/response/notification JSON framing (`jsonrpc: "2.0"`, `method`, `params`, `id`) working uniformly over `stdio`, Unix sockets, WebSockets, or HTTP.
- **ConnectRPC**: Modern Protobuf RPC protocol speaking **gRPC**, **gRPC-Web**, and plain **JSON over HTTP/1.1 & HTTP/2** simultaneously—debuggable with `curl` while preserving full Protobuf contracts!

### gRPC, HTTP/2, and Protocol Buffers Wire Evolution
Runs compact binary **Protocol Buffers (proto3)** over multiplexed **HTTP/2** with native **deadline propagation** (`grpc-timeout`), cancellation, and four streaming modes (unary, server-streaming, client-streaming, bidirectional):
- **Wire-compatibility invariants (critical!)**: Protobuf serializes by numeric **field tag**, *not* field name!
  1. Never reuse a deleted field number or name—mark it explicitly `reserved 4, 7; reserved "legacy_fee";`.
  2. Never change a field's wire type incompatibly (e.g., `string -> int64` breaks live clients).
  3. Enforce backward compatibility automatically in CI via **`buf lint`** and **`buf breaking`** against `main`.
- **Load-balancing trap**: Because gRPC multiplexes all RPCs over one long-lived HTTP/2 TCP connection, naive L4 TCP load balancers pin all traffic onto a single backend pod! Always use an **L7 HTTP/2-aware load balancer** (Envoy, Linkerd, Gateway API) or client-side DNS/xDS balancing.
- **Mandatory deadlines**: Always attach an explicit per-RPC deadline on every client call; gRPC automatically propagates remaining deadline budgets across downstream hops so dead requests stop consuming CPU.

### Local Inter-Process Communication (Sockets, Named Pipes, Stdio, Shared Memory)
Choose same-machine IPC by latency, framing, and security requirements:
| Local IPC Mechanism | Latency / Throughput | Security Boundary | Best Fit |
|---|---|---|---|
| **Unix Domain Sockets (Linux/macOS) / Windows Named Pipes** | Sub-100 µs; high stream throughput; zero TCP port conflicts | OS filesystem permissions (`chmod 0600`) / Windows ACLs — unreachable over network! | Local background daemons, agent control planes, DB/proxy local links |
| **Framed `stdin`/`stdout` (JSON-RPC / NDJSON)** | Fast parent-child pipe; zero socket files | Inherited parent process lifecycle (dies cleanly when parent exits) | Language servers (LSP), local MCP servers, CLI plugins |
| **Loopback HTTP/WS (`127.0.0.1` + ephemeral port)** | ~0.2–1 ms | **MUST bind `127.0.0.1` only** (never `0.0.0.0`!) + per-boot random bearer token + strict `Origin`/`Host` check (prevents DNS rebinding!) | Browser/WebView UI talking to local helper daemon |
| **Shared Memory + Lock-Free Ring Buffer** | Nanoseconds, zero-copy, zero allocation | OS shm permissions | Real-time low-latency audio/DSP/video frames only |

**Worked Example (unexecuted evolvable `proto3` contract with reserved tags + Connect/gRPC style):**

```protobuf
// proto/billing/v1/billing.proto (unexecuted example — buf-compliant versioned package)
syntax = "proto3";
package billing.v1;

service BillingService {
  rpc VoidInvoice(VoidInvoiceRequest) returns (VoidInvoiceResponse);
}

message VoidInvoiceRequest {
  string invoice_id = 1;
  string reason = 2;
  reserved 3; // Previously deprecated field tag — never reuse!
  reserved "force_void";
}

message VoidInvoiceResponse {
  string invoice_id = 1;
  string status = 2;
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Lowest for tRPC (in TS monorepos) and Unix sockets/`stdio` JSON-RPC; Medium for gRPC/ConnectRPC (`buf` toolchain, generated stubs, L7 HTTP/2 load balancing).
- **Performance & scalability**: Protobuf binary serialization is ~3x–10x smaller and faster to parse than JSON on high-QPS internal links; Unix sockets bypass the TCP/IP stack completely for same-host hops.
- **Testing strategy**: Run `buf lint` + `buf breaking` in CI; test gRPC deadline expiration and cancellation propagation; test local loopback IPC against cross-origin/DNS-rebinding `Host` spoofing and missing bearer tokens.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Reusing deleted Protobuf tag numbers (silent wire data corruption across live services!); putting gRPC behind an L4 TCP load balancer (hot-spotting 1 replica while others sit idle); calling gRPC with zero deadline (hanging goroutines/threads forever); binding a local desktop/agent HTTP IPC server to `0.0.0.0` or without `Host`/token validation (any website visited in the user's browser can exploit `localhost` via CSRF/DNS rebinding!).
- **Multi-agent guidance**: Keep `.proto` files in a dedicated Wave 0 `proto/` directory gated by `buf breaking`, and forbid local IPC helpers from binding `0.0.0.0` or omitting per-session auth tokens when exposed on loopback HTTP.
- **Compatible approaches**: Pair with [REST and OpenAPI 3.2](./rest-and-openapi.md), [Resilience, Retries, and Rate Limits](./resilience-retries-and-rate-limits.md), and [Tools and MCP](../ai/tools-and-mcp.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: REST + OpenAPI 3.2 for external APIs; tRPC for single-repo TypeScript full-stack apps; ConnectRPC/gRPC for polyglot internal services; Unix domain socket / Named Pipe or framed `stdio` JSON-RPC for local IPC.
- **Migration path**: Internal module call -> REST/ConnectRPC -> gRPC over HTTP/2 with `buf` governance + L7 balancing when polyglot streaming or binary CPU efficiency is measured as a bottleneck.
- **Validation checklist**:
  - [ ] Protobuf contracts use versioned packages (`v1`), `reserved` deleted tags, and `buf breaking` CI checks.
  - [ ] Every gRPC client call attaches an explicit deadline and routes through L7 HTTP/2 load balancing.
  - [ ] Local IPC prefers Unix sockets/Named Pipes/`stdio`; loopback HTTP binds `127.0.0.1` strictly with auth token + `Host`/`Origin` validation.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://grpc.io/docs/what-is-grpc/core-concepts/ | gRPC / CNCF | gRPC Core Concepts, Deadlines, and Streaming (current) | 2026-12-21 | HTTP/2 framing, Protobuf contracts, deadline propagation, and streaming modes |
| https://protobuf.dev/programming-guides/proto3/ | Google | Protocol Buffers Version 3 Language Guide (current) | 2026-12-21 | Tag-based wire encoding and reserved field evolution rules |
| https://www.jsonrpc.org/specification | JSON-RPC Working Group | JSON-RPC 2.0 Specification | 2026-12-21 | Transport-agnostic RPC framing over stdio, sockets, HTTP, and WebSockets |
| https://connectrpc.com/docs/introduction/ | Buf / ConnectRPC | ConnectRPC Documentation (current) | 2026-12-21 | Unified Protobuf RPC supporting gRPC, gRPC-Web, and standard HTTP/JSON simultaneously |
