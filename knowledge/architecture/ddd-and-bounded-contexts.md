---
id: knowledge.architecture.ddd
title: "Domain-Driven Design (DDD), Subdomains, Bounded Contexts, and Context Mapping"
kind: knowledge
domain: architecture
status: active
version: 0.1.0
aliases: [ddd, domain-driven-design, ubiquitous-language, bounded-contexts, context-mapping, anti-corruption-layer, knowledge.architecture.bounded-contexts]
covers: [knowledge.architecture.ddd, knowledge.architecture.bounded-contexts]
tags: [architecture, ddd, bounded-contexts, domain-modeling, boundaries]
depends_on: [knowledge.architecture.layered]
related: [knowledge.architecture.domain-model, knowledge.architecture.microservices, knowledge.data.conceptual-model]
sources: ["https://www.domainlanguage.com/ddd/", "https://www.oreilly.com/library/view/learning-domain-driven-design/9781098100124/", "https://martinfowler.com/bliki/BoundedContext.html"]
updated: 2026-12-21
---

# Domain-Driven Design (DDD), Subdomains, Bounded Contexts, and Context Mapping

## Problem, Applicability, and Counterexamples

Eliminates costly terminology mismatches, sprawling "canonical enterprise God-models," and entangled cross-team dependencies by aligning software module boundaries directly with distinct business language and ownership boundaries.

**When to use**: Multi-domain products, growing teams experiencing ambiguity over core terms ("Customer", "Order", "Account", "Product"), legacy modernization, and deciding where module or service boundaries should be drawn.

**When to avoid / Counterexamples**:
- Do not apply heavyweight **tactical** DDD ceremony (Aggregates, Domain Events, Factories, Specifications) uniformly across simple CRUD or Generic Subdomains—**Strategic DDD** (Ubiquitous Language + Bounded Contexts + Subdomain triage) has high ROI almost everywhere, whereas tactical DDD belongs selectively in complex **Core Subdomains**.

## Mechanism and Worked Example

### Strategic DDD: Ubiquitous Language and Subdomain Classification
1. **Ubiquitous Language**: Engineers, product owners, and domain experts share one exact vocabulary reflected verbatim in code (class/function/table/event names)—no mental translation layer between "business says *Policy Endorsement*" and "code says `OrderAdjustmentHelper`".
2. **Subdomain Classification (Khononov / Evans)** — guides *where* to invest architectural rigor:
   - **Core Subdomain** (competitive differentiator, complex changing rules): Build in-house with strong domain experts, rich [Domain Model](./domain-model-and-transaction-script.md), and high test rigor.
   - **Supporting Subdomain** (necessary for business, simple CRUD/workflows, not a differentiator): Keep intentionally simple via [Transaction Script](./domain-model-and-transaction-script.md) or lean Vertical Slices.
   - **Generic Subdomain** (solved commodity problem: payments, auth/SSO, email delivery, search): **Buy or integrate an off-the-shelf SaaS/OSS component** behind a thin adapter rather than rebuilding it in-house!

### Bounded Contexts and Context Mapping Patterns
A **Bounded Context** is the explicit semantic boundary inside which a specific Ubiquitous Language and model have one unambiguous meaning. For example, `"Product"` in *Catalog* holds descriptions, photos, and SEO slugs; `"Product"` in *Warehouse/Fulfillment* holds SKU, weight, dimensions, and bin location; `"Product"` in *Billing* holds tax code and unit price. Splitting them prevents one bloated 90-column `products` table coupled to three teams!
- **Crucial myth-buster**: **1 Bounded Context != 1 Microservice!** Implement Bounded Contexts first as **isolated modules with separate database schemas inside a Modular Monolith**; extract a Bounded Context into a separate network service only when scaling, deployment, or team autonomy demands it.

#### Context Mapping Integration Patterns (Upstream -> Downstream)
| Pattern | When to Use | Engineering Mechanism |
|---|---|---|
| **Anti-Corruption Layer (ACL)** | Integrating with messy legacy systems or volatile third-party APIs (ERP, Stripe, shipping carriers) | Explicit translator adapter converting external models into your clean internal Ubiquitous Language so external quirks never leak inward |
| **Open Host Service + Published Language** | Exposing a clean stable contract to multiple downstream consumers | Versioned OpenAPI / AsyncAPI / Protobuf contract (`knowledge.backend.openapi`) |
| **Customer-Supplier** | Upstream internal team prioritizes downstream team's contract needs | Consumer-driven contract tests (`knowledge.quality.contracts`) in CI |
| **Conformist** | Downstream adopts an immutable industry standard (e.g., ISO 4217 currency, FHIR) directly | Zero translation cost when external model already fits cleanly |
| **Separate Ways** | Integration cost exceeds duplication cost | Independent modules with zero shared coupling |
| **Shared Kernel** *(use sparingly!)* | Two tightly coupled modules sharing tiny immutable primitives (`TenantId`, `Money`) | Keep tiny, versioned, and strictly backwards-compatible |

**Worked Example (Anti-Corruption Layer translating a legacy ERP payload into clean Billing language):**

```typescript
// Tested — Anti-Corruption Layer (ACL) isolating core Billing from legacy ERP quirks
interface LegacyErpOrderPayload { ord_num: string; amt_str: string; curr_cd: number; } // 840 = USD
const ISO_NUMERIC_CURRENCY: Record<number, "USD" | "BRL" | "EUR"> = { 840: "USD", 986: "BRL", 978: "EUR" };

export function translateLegacyOrder(raw: LegacyErpOrderPayload): { orderId: string; totalCents: number; currency: string } {
  const currency = ISO_NUMERIC_CURRENCY[raw.curr_cd];
  if (!currency) throw new Error(`Unsupported legacy currency code: ${raw.curr_cd}`);
  // Number("") is 0 and Number("0x10") is 16, so a missing amount would become a free order. Parse the exact format.
  const m = /^(\d{1,13})(?:\.(\d{1,2}))?$/.exec(raw.amt_str.trim());
  if (!m) throw new Error("Corrupt legacy ERP amount");
  const cents = Number(m[1]) * 100 + Number((m[2] ?? "").padEnd(2, "0"));
  return { orderId: raw.ord_num.trim(), totalCents: cents, currency };
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for Strategic DDD workshops (EventStorming / domain glossary + context map diagram in Git); High if teams misapply tactical DDD everywhere or prematurely turn every Bounded Context into a network microservice.
- **Maintenance impact**: Clear Bounded Contexts eliminate cross-team merge conflicts and prevent changes in Marketing/Catalog from silently breaking Financial Ledger invariants.
- **Testing strategy**: Enforce module boundaries via automated fitness tests (`dependency-cruiser`/ArchUnit), unit-test every ACL translation edge case (corrupt/missing external fields), and run contract tests on Published Languages.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Building one enterprise-wide "Canonical Model" shared across all contexts; equating Bounded Contexts automatically with microservices (premature distribution); letting a Shared Kernel grow into a giant `common/` dumping ground imported by every module; skipping an ACL when integrating a messy legacy DB (leaks legacy column names and bugs throughout new code); practicing "DDD without domain experts" (inventing abstract code jargon disconnected from business reality).
- **Multi-agent guidance**: Document a 1-page **Domain Glossary & Context Map** in `docs/architecture/` so every coding agent uses exact Ubiquitous Language terms, stays inside its assigned Bounded Context, and translates external payloads strictly at ACL boundaries.
- **Compatible approaches**: Pair with [Domain Model and Transaction Script](./domain-model-and-transaction-script.md), [Conceptual, Logical, and Physical Data Modeling](../data/modeling-levels-and-dictionary.md), and [Pragmatic Architecture and Boundaries](./pragmatic-architecture-and-boundaries.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: A 1-page Git-versioned Domain Glossary + 3–6 clearly separated Bounded Context modules inside a Modular Monolith + thin ACL adapters around third-party APIs.
- **Migration path**: Single module -> identify colliding domain terms -> split into isolated Bounded Context modules (with private DB schemas/tables) -> formalize Published Languages & ACLs -> extract individual contexts as services only if measured scaling/org bottlenecks arise.
- **Validation checklist**:
  - [ ] Subdomains are classified into Core, Supporting, and Generic (commodity Generic domains bought/integrated rather than hand-built).
  - [ ] Code/table/event names match the Ubiquitous Language inside each Bounded Context.
  - [ ] External/legacy integrations pass through explicit Anti-Corruption Layers.
  - [ ] Bounded Contexts do not share mutable private database tables.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.domainlanguage.com/ddd/ | Eric Evans | Domain-Driven Design: Tackling Complexity in the Heart of Software (Addison-Wesley, 2003) | 2026-12-21 | Ubiquitous Language, Bounded Contexts, Context Mapping, and Anti-Corruption Layers |
| https://www.oreilly.com/library/view/learning-domain-driven-design/9781098100124/ | Vlad Khononov | Learning Domain-Driven Design (O'Reilly, 2021) | 2026-12-21 | Subdomain classification (Core/Supporting/Generic) and mapping business complexity to architectural patterns |
| https://martinfowler.com/bliki/BoundedContext.html | Martin Fowler | Bounded Context (2014, enduring reference) | 2026-12-21 | Why large domains must split unified models into explicit semantic boundaries |
