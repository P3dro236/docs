---
id: knowledge.ai.context
title: "Context Engineering, Compaction, and Multi-Tier AI Memory Systems"
kind: knowledge
domain: ai
status: active
version: 0.1.0
aliases: [knowledge.ai.context--context-engineering, context-rot, compaction, ai-memory, episodic-memory, semantic-memory, knowledge.ai.memory]
covers: [knowledge.ai.context, knowledge.ai.memory]
tags: [ai, context, memory, agents, reliability]
depends_on: [core.context-engineering, core.memory-policy, knowledge.ai.prompting]
related: [knowledge.ai.agents, knowledge.ai.caching, knowledge.ai.rag, knowledge.security.privacy]
sources: ["https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents", "https://arxiv.org/abs/2307.03172", "https://aistudio.google.com/docs/caching"]
updated: 2026-12-21
---

# Context Engineering, Compaction, and Multi-Tier AI Memory Systems

## Problem, Applicability, and Counterexamples

Preserves high reasoning precision across long multi-turn and multi-session workflows despite finite attention budgets ("context rot"), while persisting verified durable facts across sessions without poisoning memory with hallucinations or privacy violations.

**When to use**: Multi-turn assistants, long-horizon coding/research agents, personalized products, and any multi-session workflow exceeding a few thousand tokens.

**When to avoid / Counterexamples**:
- Do not deploy a vector "long-term memory" service when a 10-field PostgreSQL user-preferences table or a versioned Markdown file (`AGENTS.md` / `CHECKPOINT.md`) solves persistence deterministically with zero retrieval drift.
- Never dump an entire codebase or raw 500 KB log file into a 1M-token window just because the API accepts it—signal-to-noise degradation ("context rot") and token latency degrade both quality and cost.

## Mechanism and Worked Example

### Context Window Engineering, Context Rot, and Compaction
Treat the context window as a **scarce, high-value working memory buffer** (Anthropic *Effective Context Engineering*, 2025):
1. **Prefix stability for KV caching**: Order prompt sections strictly from *most static* to *most dynamic*: `[System Instructions + Output Schema] -> [Stable Tool Definitions] -> [Shared Static Reference Docs] -> [Conversation History / Compaction Summary] -> [Latest User Turn / Fresh Tool Outputs]`.
2. **Just-in-time progressive retrieval**: Give agents lightweight pointers/indexes (file trees, symbol summaries, search tools) so they load only the exact relevant lines on demand rather than pre-stuffing megabytes up front.
3. **Structured compaction**: When active context crosses a soft budget (e.g., 60%–75% of effective precision window—often well below the advertised max context!), trigger a deterministic/LLM compaction pass that:
   - Drops old verbose raw tool outputs (keeping only tool name + key outcome/file path).
   - Preserves verbatim: active goal, explicit user constraints, architectural decisions, verified file paths/SHAs, unresolved errors, and exact next step.
   - Writes the durable checkpoint to disk/DB before replacing older turns.
4. **Subagent context isolation**: Offload noisy exploratory searches (reading 40 files or logs) to a scoped subagent that returns a concise 20-line distilled answer, keeping the orchestrator's context crisp.

### Working, Episodic, and Semantic Memory with Provenance
Separate memory into three explicit storage tiers with strict governance:
| Memory Tier | Scope & Storage | Contents | Governance Rule |
|---|---|---|---|
| **Working Memory** | Single turn / active session (prompt buffer) | System rules, current task, recent turns, live tool output | Bounded by token budget + compaction |
| **Episodic / Checkpoint Memory** | Cross-session task log (Git Markdown / SQL table) | Verified milestone checkpoints, diffs, command results, resolved bugs | Append/update on verified milestones only |
| **Semantic / Entity Memory** | Long-lived structured facts (SQL table + optional hybrid search) | Explicit user preferences, domain facts, architecture invariants | **Mandatory provenance** (`source`, `recorded_at`, `confidence`, `explicit_vs_inferred`) |

**Mandatory Memory Hygiene & Conflict Resolution**:
- **Hierarchy of truth**: Explicit statement in the current conversation > verified repository/DB ground truth > explicit stored instruction > older inferred memory.
- **No unverified hallucination write-back**: Never auto-commit unverified LLM inferences into durable memory without verification or confidence labeling; support user inspection, correction, and hard erasure (GDPR/LGPD compliance—see [Privacy Engineering, GDPR, and LGPD](../security/privacy-lgpd-and-gdpr.md)).
- **Tenant & sensitivity isolation**: Strictly partition memory by `(tenant_id, user_id)` and filter sensitive categories unless explicitly requested and authorized.

**Worked Example (unexecuted structured memory record schema in SQL):**

```sql
-- Unexecuted example — provenance-tracked semantic memory with TTL & erasure support
CREATE TABLE agent_memories (
  id UUID PRIMARY KEY,
  tenant_id UUID NOT NULL,
  subject_id UUID NOT NULL,
  memory_type TEXT NOT NULL CHECK (memory_type IN ('explicit_instruction', 'verified_fact', 'episodic_summary')),
  content TEXT NOT NULL,
  source_ref TEXT NOT NULL,            -- e.g., session/message ID or git SHA
  recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  expires_at TIMESTAMPTZ,              -- Supports automated privacy retention TTL
  superseded_by UUID REFERENCES agent_memories(id)
);
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for ordered prefixes, tool-output truncation, and Markdown checkpoints; Medium for automated compaction triggers and provenance-tracked SQL/hybrid memory stores.
- **Performance & scalability**: Compaction trades one short summarization call for 50%–80% lower per-turn input tokens and noticeably sharper instruction adherence on long sessions. Note: compacting rewrites prefix history and triggers one cache-write rebuild—compact at deliberate thresholds rather than every turn!
- **Testing strategy**: Evaluate long-horizon retention using "needle-in-a-haystack + conflicting-update" tests (verify the agent remembers a constraint stated 30 turns ago and prefers a newer user correction over an older stored memory).

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Dumping full raw logs/repos into context ("context stuffing"); injecting dynamic timestamps or random UUIDs into the top system prompt (destroys prefix caching on every single call!); compacting so aggressively that critical error messages or exact file paths disappear; auto-saving model guesses into permanent memory (hallucination feedback loop); retaining personal data in memory stores outside GDPR/LGPD deletion pipelines.
- **Multi-agent guidance**: Persist durable decisions into Git-tracked checkpoints (`templates/CHECKPOINT.md`) rather than passing giant chat transcripts between agents ([Integration and Checkpoints](../collaboration/integration-and-checkpoints.md)).
- **Compatible approaches**: Pair with [RAG and Embeddings](./rag-and-embeddings.md), [Caching, Quotas, and Token Cost](./caching-quotas-and-token-cost.md), and [Privacy Engineering, GDPR, and LGPD](../security/privacy-lgpd-and-gdpr.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Static-first prompt ordering + tool-output truncation + explicit Markdown checkpoint file + simple PostgreSQL `user_preferences` table.
- **Migration path**: Static-first prompts -> threshold compaction -> subagent search isolation -> provenance-tracked SQL/hybrid memory with TTL and user-facing edit/delete controls.
- **Validation checklist**:
  - [ ] Prompt layout places static content first and volatile per-turn content last (zero timestamps in system prefix).
  - [ ] Tool outputs are bounded/truncated and soft context thresholds trigger structured compaction.
  - [ ] Durable memory records include provenance, timestamp, tenant isolation, and conflict-resolution precedence.
  - [ ] Stored memories participate in user export and GDPR/LGPD cascading erasure.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents | Anthropic Engineering | Effective Context Engineering for AI Agents (2025) | 2026-12-21 | Context rot, just-in-time retrieval, structured compaction, subagent isolation, and external note-taking |
| https://arxiv.org/abs/2307.03172 | Nelson F. Liu et al. | Lost in the Middle: How Language Models Use Long Contexts, TACL (2024) | 2026-12-21 | Empirical U-shaped attention degradation when relevant facts are buried in noisy long contexts |
| https://aistudio.google.com/docs/caching | Google AI Studio / Gemini API | Context Caching Documentation (Dec 2026) | 2026-12-21 | Static-first request ordering and trailing-window prefix reuse mechanics |
