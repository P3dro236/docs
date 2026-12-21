---
id: knowledge.product.discovery
title: "Product Discovery, Technical Feasibility Spikes, and Cost-Risk Modeling"
kind: knowledge
domain: product
status: active
version: 0.1.0
aliases: [knowledge.product.discovery--discovery, product-discovery, opportunity-solution-tree, feasibility, technical-spike, cost-risk, tco, reversibility, knowledge.product.feasibility, knowledge.product.cost-risk]
covers: [knowledge.product.discovery, knowledge.product.feasibility, knowledge.product.cost-risk]
tags: [product, discovery, feasibility, cost-risk, strategy, planning]
depends_on: [core.approvals, core.grill-me-policy]
related: [knowledge.product.prd, knowledge.product.adr, knowledge.operations.cloud]
sources: ["https://www.producttalk.org/2021/05/continuous-discovery-habits/", "https://www.svpg.com/four-big-risks/", "https://hbr.org/2007/09/performing-a-project-premortem"]
updated: 2026-12-21
---

# Product Discovery, Technical Feasibility Spikes, and Cost-Risk Modeling

## Problem, Applicability, and Counterexamples

Prevents teams from spending months building technically fragile, economically unviable, or unwanted features—by validating the four core product risks cheaply *before* committing full engineering delivery.

**When to use**: Greenfield product concepts, unfamiliar third-party/hardware/AI integrations, new paid infrastructure commitments, and high-uncertainty roadmap bets.

**When to avoid / Counterexamples**:
- Do not run a 3-week discovery study for a well-understood, low-risk, easily reversible improvement (a "two-way door" taking 4 hours to build and ship behind a feature flag)—build, measure, and iterate directly!

## Mechanism and Worked Example

### Continuous Product Discovery (Four Risks & Opportunity Solution Trees)
Per Marty Cagan (SVPG) and Teresa Torres (*Continuous Discovery Habits*, 2021), test **all four product risks** explicitly before full build:
1. **Value Risk**: Will real users actually want or pay for this?
2. **Usability Risk**: Can users figure out how to use it cleanly? (5-user clickable prototype tests!)
3. **Feasibility Risk**: Can engineering build it within latency, privacy, hardware, and time constraints?
4. **Business Viability Risk**: Does it work legally, financially (unit economics!), and operationally?

Use an **Opportunity Solution Tree (OST)** (`Desired Outcome -> Verified User Opportunities -> Candidate Solutions -> Fast Assumption Tests`) to compare >= 2–3 distinct candidate solutions rather than falling in love with the first idea!

### Technical Feasibility Assessments and Time-Boxed Spikes
Before promising dates on unfamiliar technical territory (e.g., USB/MIDI SysEx protocol compatibility, local GPU/NPU quantization speed, new third-party API limits, cross-border payment webhooks, complex DB migration):
- Run a **strictly time-boxed Technical Spike (4 hours to 2 days max)** aimed at answering **1–3 exact falsifiable questions** (*"Can `pgvector 0.8` filter 500k chunks by `tenant_id` in `< 60ms` p95 on 4 GB RAM?"*).
- **Throwaway Spike Invariant**: Spike code is **disposable learning code**—never merge hacky untyped spike prototypes directly into production! Close the spike with a concise Markdown **Feasibility Memo** recording exact measurements, hard blockers, third-party rate/quota/licensing caveats, and a clear Go / Pivot / No-Go verdict.

### Cost-Risk Modeling, Reversibility (One-Way vs. Two-Way Doors), and TCO
1. **Classify Reversibility First (Jeff Bezos Door Framework)**:
   - **Two-Way Doors (Reversible)**: UI copy, feature-flagged components, internal refactors -> decide fast with minimal bureaucracy!
   - **One-Way Doors (Hard/Expensive to Reverse)**: Public API breaking contracts, primary database choice, multi-year cloud commitments, encryption key hierarchy, pricing model promises, personal-data collection scope -> require deliberate RFC/ADR review, cost-risk modeling, and explicit owner approval (`core/approvals.md`)!
2. **Full Total Cost of Ownership (TCO) — Not Just Build Hours**:
   - **Direct Monthly OpEx**: Compute, DB, bandwidth/egress, AI token unit cost (`knowledge.ai.token-cost`), third-party SaaS/per-MAU/per-seat tiers across `1x`, `10x`, and `100x` growth scenarios!
   - **Hidden Ongoing Maintenance Tax**: Security patching, annual mobile SDK compliance, moderation/support overhead, and cognitive complexity added to every future change.
3. **Lightweight Risk Matrix (`Impact × Likelihood`)**: Capture top 3–5 concrete risks (vendor shutdown/pricing hike, security/privacy exposure, single-point-of-failure, schedule slip) with **Pre-Mortem mitigation** (*"Assume this failed 6 months from now—why?"*) and explicit fallback/kill criteria.

**Worked Example (unexecuted concise Pre-Build Cost-Risk & Reversibility Table):**

```markdown
<!-- Unexecuted example — Compact Feasibility & Cost-Risk Assessment -->
| Dimension | Assessment | Evidence / Mitigation |
|---|---|---|
| **Reversibility** | One-Way Door (Public Webhook Contract) | Freeze Standard Webhooks 1.0 schema in RFC before external beta |
| **Feasibility Spike** | **GO** (6h spike verified `pgvector 0.8` p95 = 38 ms @ 500k rows) | Requires `halfvec` + `hnsw.iterative_scan` + 8 GB DB RAM |
| **Unit Economics (1x -> 10x)** | $0.004 / user-query (AI prefix cached) -> $400/mo @ 100k queries | Cap `max_output_tokens=600`, enforce per-tenant quota & billing alert |
| **Top Failure Risk** | Third-party AI provider outage or 2x price hike | Thin `LlmPort` adapter + eval-verified fallback + non-AI search mode |
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low (a 1-day feasibility spike + 30-minute cost-risk table prevents 3-month sunk-cost dead ends and surprise recurring bills!).
- **Maintenance impact**: Re-check unit-cost models whenever usage grows 10x or a vendor changes pricing/quotas.
- **Testing strategy**: Require empirical measurements (benchmarks, API sandbox checks, 5-user prototype tests, vendor rate-card math) inside every Feasibility/Cost-Risk memo—flag unverified assumptions explicitly!

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Merging dirty "throwaway" spike code straight into `main`; skipping **Business Viability / Unit Economics** until an AI or serverless feature loses money on every active user!; mistaking a One-Way Door (public schema, vendor lock-in, paid commitment) for a casual decision; running endless "analysis paralysis" discovery on trivial Two-Way Door tweaks; estimating only initial coding hours while ignoring 3-year operational/maintenance TCO.
- **Multi-agent guidance**: Use `skill.cost-estimate` and `command.grill-me` before implementing major features; require explicit user approval (`core/approvals.md`) for any One-Way Door architecture or paid recurring service commitment.
- **Compatible approaches**: Pair with [PRD and Scope](./prd-and-scope.md), [ADR and RFC](./adr-and-rfc.md), and [Cloud Strategy and Cost Optimization](../operations/cloud-and-cost-optimization.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: 1-paragraph Four-Risk check + Reversibility tag (1-Way vs. 2-Way Door) + 10-line TCO/unit-economics estimate embedded directly inside the PRD/RFC; add a 1-day throwaway Spike only when technical unknowns exist.
- **Migration path**: Informal pre-build check -> structured OST + time-boxed Spikes -> formal Pre-Mortem Cost-Risk table on all One-Way Door initiatives.
- **Validation checklist**:
  - [ ] Value, Usability, Feasibility, and Business Viability risks are explicitly evaluated proportional to reversibility.
  - [ ] Unknown technical constraints are verified via a strictly time-boxed, disposable Spike with recorded measurements.
  - [ ] TCO models 1x/10x recurring infrastructure, AI token, SaaS, and ongoing maintenance costs (approved per `core/approvals.md`).
  - [ ] Top failure modes have concrete mitigations or kill-switch criteria before launch.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.producttalk.org/2021/05/continuous-discovery-habits/ | Teresa Torres / Product Talk | Continuous Discovery Habits (2021) | 2026-12-21 | Opportunity Solution Trees, comparing multiple candidate solutions, and fast assumption testing |
| https://www.svpg.com/four-big-risks/ | Marty Cagan / SVPG | The Four Big Risks (Value, Usability, Feasibility, Business Viability) | 2026-12-21 | Balanced pre-delivery risk triage across product, design, engineering, and business |
| https://hbr.org/2007/09/performing-a-project-premortem | Gary Klein | Performing a Project Premortem, Harvard Business Review (2007, enduring reference) | 2026-12-21 | Prospective hindsight technique surfacing hidden failure modes before execution starts |
