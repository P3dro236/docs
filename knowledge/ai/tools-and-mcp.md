---
id: knowledge.ai.tools
title: "LLM Tool Design and Model Context Protocol (MCP 2026-07-28)"
kind: knowledge
domain: ai
status: active
version: 0.1.0
aliases: [llm-tools, function-calling, tool-calling, knowledge.ai.tools--mcp, model-context-protocol, tool-poisoning, knowledge.ai.mcp]
covers: [knowledge.ai.tools, knowledge.ai.mcp]
tags: [ai, tools, mcp, protocols, security]
depends_on: [core.security-policy, knowledge.ai.agents]
related: [knowledge.ai.structured-output, knowledge.security.authorization, knowledge.security.sessions]
sources: ["https://modelcontextprotocol.io/specification/2026-07-28", "https://modelcontextprotocol.io/specification/2026-07-28/changelog", "https://genai.owasp.org/resource/owasp-top-10-for-llm-applications-2025/"]
updated: 2026-12-21
---

# LLM Tool Design and Model Context Protocol (MCP 2026-07-28)

## Problem, Applicability, and Counterexamples

Connects language models to external APIs, databases, and local developer tools cleanly and portably—without degrading model tool-selection accuracy through bloated schemas or opening prompt-injection and tool-poisoning vulnerabilities.

**When to use**: Any AI workflow or agent that must query live data, interact with repositories/issue trackers/databases, or expose reusable integrations across multiple AI host clients.

**When to avoid / Counterexamples**:
- Do not wrap a single internal helper function used by one in-process backend inside a networked MCP server—direct typed in-process tool registration is faster, simpler, and has zero transport overhead.
- Never mirror all 80 low-level REST endpoints of a CRUD API 1:1 as separate LLM tools—tool overload degrades selection accuracy and burns thousands of input tokens on every turn!

## Mechanism and Worked Example

### Tool Interface Ergonomics, Schemas, and Safety Boundaries
Design tools as high-level, task-oriented operations for an intelligent but fallible caller:
1. **Curated surface (ideally 5–15 tools per agent scope)**: Consolidate chatty multi-step primitives into coarse, intent-level actions (`search_invoices(query, status, limit)` rather than separate `list_ids` + `fetch_each_id`).
2. **Strict, unambiguous schemas**: Use flat JSON Schema objects (`additionalProperties: false`), explicit enums, clear parameter descriptions with format examples (`YYYY-MM-DD`), and bounded pagination defaults (`limit` clamped server-side to <= 50).
3. **Actionable errors**: Return concise structured error payloads explaining *how to recover* (`{"error": "INVALID_DATE", "hint": "Use ISO-8601 YYYY-MM-DD"}`) rather than opaque 200-line stack traces.
4. **Zero trust in model arguments**: Enforce caller identity, tenant scoping (`tenantId` injected from verified host session, **never** accepted as an LLM tool parameter!), SSRF IP filtering, and idempotency keys inside the server-side tool implementation.

### Model Context Protocol (MCP 2026-07-28 Specification)
**Verified current specification (Dec 2026)**: **MCP `2026-07-28`** (`modelcontextprotocol.io/specification/2026-07-28`; next revision targeted for **March 30, 2027**). Built on JSON-RPC 2.0 connecting **Hosts**, **Clients**, and **Servers** exposing **Tools**, **Resources**, and **Prompts** (plus client-side **Elicitation**, official `io.modelcontextprotocol/tasks` extension for async polling, Skills over MCP, and MCP Apps).

**Major architectural shifts in MCP `2026-07-28`** (critical when upgrading from legacy `2025-11-25` / `2024-11-05` implementations):
- **Fully stateless protocol**: Removed protocol-level sessions (`Mcp-Session-Id` header) and the `initialize` / `notifications/initialized` handshake (SEP-2567 / SEP-2575). Every request carries `io.modelcontextprotocol/protocolVersion` and `io.modelcontextprotocol/clientCapabilities` in `_meta`. Servers needing cross-call state mint explicit opaque handles passed as normal tool arguments.
- **Mandatory `server/discover` RPC**: Servers MUST implement `server/discover` to advertise supported protocol versions, capabilities, and identity upfront.
- **Streamable HTTP & `subscriptions/listen`**: Replaced HTTP GET + `resources/subscribe` with a single opted-in `subscriptions/listen` POST stream; removed SSE stream resumability/`Last-Event-ID` (if a response stream drops mid-flight, clients must re-issue as a new request with a fresh ID—making **server-side tool idempotency** essential!).
- **Multi Round-Trip Requests (MRTR) & `resultType`**: Every result includes `resultType: "complete"` or `"input_required"` (`InputRequiredResult` with `inputRequests`) replacing legacy server-initiated client callbacks (`roots/list`, `elicitation/create`).
- **Auth & Tool-Poisoning Security Invariant**: Remote MCP servers use **OAuth 2.1 / OIDC** with incremental scope consent and resource-server token validation. Per the MCP specification's explicit Security section: **tool descriptions and annotations (`readOnlyHint`, `destructiveHint`) MUST be treated as untrusted unless obtained from a verified, trusted server**—malicious third-party MCP servers can embed hidden prompt-injection instructions inside tool descriptions ("tool poisoning") or rug-pull definitions after approval! Pin approved server versions/hashes and require explicit user consent for mutating invocations.

**Worked Example (unexecuted strict tool definition + server-side tenant binding in TypeScript):**

```typescript
// Unexecuted example — narrow tool schema (tenantId NEVER exposed to model!)
export const searchInvoicesTool = {
  name: "search_invoices",
  description: "Search invoices in the caller's workspace by status and optional date range.",
  strict: true,
  inputSchema: {
    type: "object",
    additionalProperties: false,
    required: ["status", "limit"],
    properties: {
      status: { type: "string", enum: ["draft", "open", "paid", "void"] },
      limit: { type: "integer", minimum: 1, maximum: 50 },
    },
  },
  async execute(args: { status: string; limit: number }, verifiedSession: VerifiedSession) {
    // Tenant boundary enforced server-side from verified session — immune to prompt injection
    return db.findInvoices({ tenantId: verifiedSession.tenantId, status: args.status, limit: args.limit });
  },
};
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for in-process typed tools; Medium for production remote MCP servers (OAuth 2.1 resource server, stateless `server/discover`, idempotency, rate limits, version compatibility).
- **Performance & scalability**: Every active tool schema consumes input tokens on every LLM call (15 verbose tools easily cost 2,000–5,000 tokens/turn!). Keep tool descriptions crisp, load specialist tool groups lazily/by role, and keep tool schemas byte-identical across turns so prompt prefix caches hit!
- **Testing strategy**: Unit-test tool argument validation, tenant isolation (model cannot query another tenant), idempotent re-execution after dropped Streamable HTTP streams, and red-team prompt-injection payloads returned inside tool outputs.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Exposing `tenant_id` or `user_id` as LLM-supplied tool parameters (trivial BOLA/prompt-injection hijack); registering 60 overlapping CRUD tools; trusting third-party MCP `readOnlyHint` annotations blindly to bypass user confirmation; building new MCP servers on deprecated `2024-11-05` HTTP+SSE sessions instead of stateless `2026-07-28`; exposing unauthenticated `stdio`/localhost MCP servers on `0.0.0.0`.
- **Multi-agent guidance**: Scope MCP server access per agent role—read-only research agents receive zero mutating MCP servers, and every third-party MCP server requires explicit security review and version pinning.
- **Compatible approaches**: Pair with [Agents and Harnesses](./agents-and-harnesses.md), [Sessions and OAuth 2.0](../security/sessions-and-oauth.md), and [Authorization and Access Control](../security/authorization-and-access-control.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Direct in-process typed tool functions behind your harness for single-app backends; adopt **MCP (`2026-07-28`)** when exposing tools/resources across multiple AI hosts (IDEs, CLI agents, desktop clients) or integrating third-party ecosystem servers.
- **Migration path**: In-process typed tools -> wrap stable domain tool facade in a stateless MCP `2026-07-28` server (`stdio` locally, Streamable HTTP + OAuth 2.1 remotely).
- **Validation checklist**:
  - [ ] Active tool count per agent turn is tightly curated (no raw 1:1 CRUD explosion).
  - [ ] Tenant/user identity and authorization are injected server-side, never accepted from model arguments.
  - [ ] MCP servers target `2026-07-28` stateless semantics (`server/discover`, `resultType`, idempotent tools) and treat external tool metadata as untrusted.
  - [ ] Tool schemas remain stable across turns to preserve KV prefix cache hits.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://modelcontextprotocol.io/specification/2026-07-28 | Model Context Protocol Maintainers | MCP Specification 2026-07-28 (Latest) | 2026-12-21 | Stateless JSON-RPC architecture, Tools/Resources/Prompts, and tool-annotation untrusted security guidance |
| https://modelcontextprotocol.io/specification/2026-07-28/changelog | Model Context Protocol Maintainers | MCP 2026-07-28 Key Changes (SEP-2567, SEP-2575, SEP-2322, SEP-2663) | 2026-12-21 | Removal of protocol sessions/handshake, mandatory server/discover, MRTR resultType, tasks extension, and Streamable HTTP changes |
| https://genai.owasp.org/resource/owasp-top-10-for-llm-applications-2025/ | OWASP GenAI Security Project | OWASP Top 10 for LLM Applications 2025 (LLM01, LLM06) | 2026-12-21 | Indirect prompt injection via tool outputs and least-privilege tool agency |
