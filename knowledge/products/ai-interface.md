---
id: knowledge.products.ai-interface
title: "AI Product Interfaces: Calibrated Trust, Streaming UX, Artifacts, and Human-in-the-Loop Controls"
kind: knowledge
domain: products
status: active
version: 0.1.0
aliases: [ai-interface, ai-ux, chat-ui, copilot-ux, human-in-the-loop, streaming-ux, pair-guidebook]
covers: [knowledge.products.ai-interface]
tags: [products, ai-interface, ai, ux, streaming, trust]
depends_on: [core.design-policy, core.approvals, knowledge.ai.agents, knowledge.ai.streaming]
related: [knowledge.ux.mental-models, knowledge.ux.error-prevention, knowledge.ai.rag]
sources: ["https://pair.withgoogle.com/guidebook/", "https://www.microsoft.com/en-us/haxtoolkit/ai-guidelines/", "https://genai.owasp.org/resource/owasp-top-10-for-llm-applications-2025/"]
updated: 2026-12-21
---

# AI Product Interfaces: Calibrated Trust, Streaming UX, Artifacts, and Human-in-the-Loop Controls

## Problem, Applicability, and Counterexamples

Designs probabilistic, latency-variable AI interfaces that help users understand what the system can do, verify grounded outputs quickly, steer or cancel runs mid-flight, and recover smoothly when models err—instead of bolting a generic blank chat box onto every workflow.

**When to use**: Copilots, document/code assistants, research/RAG Q&A apps, multimodal editors, and agentic orchestration dashboards.

**When to avoid / Counterexamples**:
- **Do NOT replace a fast 2-click deterministic filter, form, or button with a slow conversational chat prompt**—forcing users to type `"Show me unpaid invoices from October"` when a 1-click Status filter finishes in 200 ms increases cognitive load and latency!
- Never present probabilistic AI claims as authoritative fact without source provenance or explicit verification affordances in high-stakes legal, medical, or financial workflows.

## Mechanism and Worked Example

### Beyond Blank Chat Boxes: AI Interaction Patterns, Provenance, and Recovery
Grounded in **Google's People + AI Guidebook (PAIR)** and **Microsoft's 18 Guidelines for Human-AI Interaction (HAX, CHI 2019)**:

#### 1. Choose the Right AI Surface Pattern (Chat Is Only One Option!)
| Task Shape | Optimal AI Interface Pattern | Why It Beats a Blank Chat Box |
|---|---|---|
| Editing an existing doc/code/preset | **Inline contextual action + side-by-side Diff / Accept-Reject** | Preserves spatial context; users inspect exact changes before applying |
| Long structured output (report, code, table, diagram) | **Split Canvas / Artifact Pane** (conversation left, live editable artifact right) | Prevents scrolling through 40 chat bubbles to find the current version |
| Scoped extraction / classification / tagging | **Silent structured pre-fill with confidence badge + 1-click override** | Zero prompt-writing burden; instant human correction |
| Open-ended exploration / multi-tool investigation | **Guided Conversation + Starter Prompts + Tool-Step Trace** | Solves blank-page paralysis and exposes intermediate agent progress |

#### 2. Six Mandatory Human-AI Interaction Controls
1. **Set realistic expectations upfront (HAX G1–G2)**: State clearly what context the AI can and cannot see (attached files, workspace scope, cutoff/live search status) and offer 2–4 concrete, domain-specific starter actions rather than an empty `"Ask me anything..."` box.
2. **Stream status, tool steps, and tokens cleanly**: Keep Time-to-First-Feedback `< 300ms` via immediate typed SSE lifecycle states (`"Searching 3 docs..."` -> `"Running query..."` -> streaming text, see [Structured Output and Streaming](../ai/structured-output-and-streaming.md)). Provide a prominent **`Stop generating`** button (canceling upstream `AbortSignal`!) and **never trap auto-scroll** if the user manually scrolls up to read earlier output!
3. **Calibrated Trust & Inline Provenance**: Render clickable inline citations (`[1]`) linking directly to the exact retrieved document excerpt/timestamp so users verify claims in 1 click—never invent fake numerical confidence bars (`94% sure!`) from uncalibrated LLM probabilities!
4. **Explicit Human-in-the-Loop Approval Cards**: Whenever an agent proposes a mutating or external action (send email, update DB, charge card, run destructive CLI), pause execution and display a crisp **Action Preview Card** showing exact parameters, target scope, and `[Approve]` / `[Edit]` / `[Reject]` controls (`core/approvals.md`).
5. **Fast Correction, Regeneration & Non-AI Fallback**: Make editing the user's prior prompt, regenerating, copying clean Markdown, or giving lightweight thumbs/reason feedback effortless—and ensure the product's core workflow still works cleanly when the AI provider is rate-limited or offline ([Provider Adapters and Fallback](../ai/provider-adapters-routing-and-fallback.md)).
6. **Sanitized Markdown & Code Rendering**: Render streamed LLM Markdown through strict XSS-safe parsers (no raw HTML pass-through, allowlist `https:`/`mailto:` links only, syntax-highlighted code blocks with 1-click Copy) and announce stream completion politely to screen readers (`aria-live="polite"` on terminal status—never read every single streamed token aloud!).

**Worked Example (unexecuted AI stream state machine & accessible scroll-lock contract in TypeScript):**

```typescript
// Unexecuted example — AI turn lifecycle states driving clear streaming, approval, & abort UX
export type AiTurnState =
  | { phase: "submitting" }
  | { phase: "tool_running"; toolLabel: string }
  | { phase: "awaiting_approval"; actionId: string; summary: string; args: Record<string, unknown> }
  | { phase: "streaming"; partialMarkdown: string; userScrolledUp: boolean }
  | { phase: "completed"; markdown: string; citations: readonly { id: string; title: string }[] }
  | { phase: "aborted"; partialMarkdown: string }
  | { phase: "error"; message: string; retryable: boolean };
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Medium (streaming SSE parser, Markdown sanitizer, citation hover/drawer, abort handling, and approval-card state machine).
- **Performance & scalability**: Throttling DOM re-renders during rapid token streams (batch updates via `requestAnimationFrame` rather than re-parsing a 5,000-word Markdown AST on every single token!) keeps INP `< 200ms` and mobile batteries cool.
- **Testing strategy**: Playwright E2E tests covering mid-stream `Stop` cancellation, user scroll-up unlocking auto-scroll, XSS payload neutralization inside streamed Markdown/links, approval-card Reject vs. Approve flows, and provider `503`/`429` graceful degraded states.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Forcing chat UI onto tasks better served by direct controls; hijacking user scroll downward while they try to read earlier paragraphs mid-stream; omitting a `Stop` abort button; piping raw streamed Markdown tokens into `aria-live="assertive"` (unusable chaos for screen-reader users!); displaying fabricated LLM-hallucinated percentage confidence scores; rendering raw HTML inside LLM Markdown (stored/reflected XSS via indirect prompt injection!); silently executing mutating agent tool calls without an approval preview.
- **Multi-agent guidance**: Keep AI UI components strictly decoupled from provider SDKs via typed SSE event envelopes; enforce `requestAnimationFrame` Markdown batching, safe HTML sanitization, and explicit `awaiting_approval` UI states for all mutating agent tools.
- **Compatible approaches**: Pair with [Agents and Harnesses](../ai/agents-and-harnesses.md), [RAG and Embeddings](../ai/rag-and-embeddings.md), and [Developer Tools and Productivity](./developer-tools-and-productivity.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Inline scoped AI trigger (contextual button or pre-fill) -> side-by-side Diff/Preview -> explicit Accept/Discard, avoiding full persistent chat history unless multi-turn exploration is genuinely core.
- **Migration path**: Single-shot contextual AI action -> streaming response + citations + `Stop` button -> split Artifact/Canvas editor -> multi-step agent progress traces + explicit Action Approval Cards.
- **Validation checklist**:
  - [ ] AI surface pattern matches the user task (inline diff, pre-fill, canvas artifact, or guided chat—never forced chat).
  - [ ] Streaming shows tool progress, supports immediate `Stop` cancellation, respects manual scroll-up, and throttles DOM updates (`rAF`).
  - [ ] Grounded claims link to verifiable sources; mutating agent actions pause for explicit user approval.
  - [ ] Streamed Markdown neutralizes XSS (`javascript:` links/raw HTML) and uses polite terminal `aria-live` updates.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://pair.withgoogle.com/guidebook/ | Google PAIR (People + AI Research) | People + AI Guidebook (Updated 2024–2026) | 2026-12-21 | User autonomy, calibrated trust/explanations, mental models, feedback controls, and graceful AI failure recovery |
| https://www.microsoft.com/en-us/haxtoolkit/ai-guidelines/ | Microsoft Research (Amershi et al., CHI 2019) | 18 Guidelines for Human-AI Interaction (HAX Toolkit) | 2026-12-21 | Empirical interaction patterns across initial use, during interaction, when wrong, and over time |
| https://genai.owasp.org/resource/owasp-top-10-for-llm-applications-2025/ | OWASP GenAI Security Project | OWASP Top 10 for LLM Applications 2025 (LLM05 Improper Output Handling & LLM06 Excessive Agency) | 2026-12-21 | XSS sanitization of streamed LLM outputs and human approval boundaries for mutating agent actions |
