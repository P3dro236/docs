---
id: knowledge.backend.modular-services
title: "Backend Topologies: Modular Services, Serverless Backends, and BaaS"
kind: knowledge
domain: backend
status: active
version: 0.1.0
aliases: [modular-services, backend-topology, serverless-backends, baas, supabase, pocketbase, appwrite, knowledge.backend.serverless-backends, knowledge.backend.baas]
covers: [knowledge.backend.modular-services, knowledge.backend.serverless-backends, knowledge.backend.baas]
tags: [backend, modular-services, serverless-backends, baas, architecture]
depends_on: [knowledge.architecture.layered, core.security-policy]
related: [knowledge.architecture.microservices, knowledge.backend.local-first, knowledge.operations.cloud]
sources: ["https://supabase.com/docs/guides/database/postgres/row-level-security", "https://firebase.google.com/docs/rules", "https://martinfowler.com/bliki/MonolithFirst.html", "https://pocketbase.io/docs/"]
updated: 2026-12-21
---

# Backend Topologies: Modular Services, Serverless Backends, and BaaS

## Problem, Applicability, and Counterexamples

Answers the highest-leverage backend question *before* writing code: do you need a custom always-on backend service at all, a scale-to-zero serverless backend, or a managed BaaS—and how do you prevent security holes or vendor lock-in in each option?

**When to use**: Greenfield project scoping, MVP architecture selection, and evaluating build-vs-buy trade-offs for authentication, persistence, storage, and API hosting.

**When to avoid / Counterexamples**:
- Do not build a custom backend server for a static marketing site, documentation hub, or pure client-side local calculator/utility—static hosting + CDN costs near zero and has minimal attack surface.
- Do not choose client-direct BaaS for complex multi-step transactional domains (double-entry ledgers, intricate multi-vendor orchestrations, strict regulatory compliance isolation) where server-side domain control and clean portability are core assets.

## Mechanism and Worked Example

### Modular Backend Services (Default Custom Backend)
The pragmatic default for most durable web/mobile SaaS products: a **single deployable containerized backend** organized into strictly bounded domain modules (`src/modules/auth`, `billing`, `catalog`, `notifications`) sharing one primary PostgreSQL 19 database (with module-private schemas/tables) and one Valkey/Postgres background worker.
- **Why it wins**: Sub-millisecond cross-module calls, full ACID transactions across domain workflows, zero cold starts, predictable flat hosting cost on a VPS or managed container runtime (Cloud Run / ECS Fargate), full freedom over auth/RLS/business rules, and an easy clean seam to extract a high-load module later if ever needed.

### Serverless Backends (FaaS / Scale-to-Zero APIs)
Composes stateless HTTP/event functions (AWS Lambda, Cloudflare Workers, Vercel Functions / Fluid Compute, Google Cloud Run) with managed databases and queues:
- **Best fit**: Spiky/intermittent traffic, webhook receivers, lightweight glue APIs, scheduled tasks, and teams minimizing OS/container patch operations.
- **Backend engineering constraints**:
  1. **Connection pooling**: Never open direct per-invocation TCP Postgres connections inside FaaS—use PgBouncer / RDS Proxy / Neon HTTP/pooled endpoints.
  2. **Execution duration & state**: Keep handlers fast and stateless; offload long-running tasks (video/PDF/multi-step AI agents) to durable background queues/workflows (`knowledge.backend.queues`).
  3. **Concurrency & cost caps**: Enforce `max_instances` / `reserved_concurrency` and billing alerts before launch ([Cloud Strategy and Cost Optimization](../operations/cloud-and-cost-optimization.md)).

### Backend-as-a-Service (BaaS: Supabase, Firebase, PocketBase, Appwrite)
Bundles database, authentication, object storage, and realtime subscriptions out of the box—accelerating MVPs from weeks to days:
- **Open-source Postgres/SQLite BaaS (Supabase, PocketBase)** vs. **Proprietary Cloud BaaS (Firebase)**: Open-source Postgres-backed BaaS (Supabase) preserves standard SQL, PostgreSQL RLS, and a cleaner migration exit path than proprietary document APIs; **PocketBase** (single Go binary + embedded SQLite WAL) excels for lightweight self-hosted personal/small-VPS backends.
- **Four mandatory BaaS security & exit guardrails**:
  1. **Zero unprotected tables**: Enable **PostgreSQL Row-Level Security (RLS)** on *every* exposed table (Supabase) or strict **Security Rules** (Firebase) from migration #1, tested with automated cross-tenant negative tests! Remember: client-side `supabase.from('invoices').eq('tenant_id', ...)` is trivially bypassed by any browser DevTools user!
  2. **Never trust client writes for sensitive business logic**: Compute prices, enforce quotas, verify webhooks, and run privileged state transitions exclusively inside **server-side Edge Functions / SQL RPCs** (`SECURITY DEFINER` with explicit `search_path` and auth checks)—never let client SDKs directly `UPDATE accounts SET plan = 'pro'`.
  3. **Hide raw BaaS SDKs behind a thin client/repository adapter**: Keeps domain logic portable so you can migrate to a custom Modular Service later without rewriting every UI component.
  4. **Verify pricing cliffs**: Check bandwidth egress, realtime concurrent connection caps, active-user MAU tiers, and per-read billing (Firestore) against projected growth (`core/approvals.md`).

### Objective Decision Tree
| Product Driver | Recommended Backend Topology |
|---|---|
| Static site / pure client tool | **No custom backend** (static CDN / local storage) |
| Rapid MVP with standard auth + CRUD + realtime | **BaaS (Supabase / PocketBase / Firebase)** + strict RLS & server functions |
| Spiky webhooks, low-traffic APIs, edge latency | **Serverless Backend** (Cloud Run / Lambda / Workers) + pooled DB |
| Long-lived SaaS, complex domain rules, full portability, steady load | **Modular Backend Service** (single containerized app + PostgreSQL 19) |

**Worked Example (unexecuted Supabase / PostgreSQL RLS mandatory tenant policy + private function guard):**

```sql
-- Unexecuted example — mandatory RLS on BaaS-exposed table (deny-by-default once enabled!)
ALTER TABLE public.projects ENABLE ROW LEVEL SECURITY;

CREATE POLICY "members_read_own_tenant_projects"
  ON public.projects FOR SELECT
  USING (
    tenant_id IN (
      SELECT m.tenant_id FROM public.tenant_memberships m
      WHERE m.user_id = auth.uid()
    )
  );
-- Privileged billing/plan mutations are NEVER granted to direct client UPDATE policies;
-- route them through an audited server-side RPC / Edge Function instead.
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Fastest time-to-first-user on BaaS (hours); Lowest predictable operating cost at steady traffic on a Modular Service (VPS or Cloud Run); Lowest idle cost on Serverless Backends.
- **Maintenance & lock-in impact**: BaaS shifts maintenance from OS/DB administration to strict RLS/Security Rules auditing and platform quota/upgrade tracking; Modular Services keep 100% control over dependencies, migrations, and hosting portability.
- **Testing strategy**: For BaaS, run automated negative RLS/Security Rules tests using an unprivileged anon/user JWT (never test only with the `service_role` admin key, which bypasses RLS!). For Modular Services, run standard integration tests against containerized PostgreSQL.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Exposing BaaS tables with RLS disabled or `USING (true)` policies; shipping the BaaS `service_role` / admin secret key inside frontend/mobile bundles (total database compromise!); letting client apps directly write prices/roles/balances into BaaS tables; building a 10-microservice topology for an unvalidated MVP; hitting surprise serverless/Firestore billing spikes with zero spend caps.
- **Multi-agent guidance**: Before generating backend boilerplate, instruct `role.architect` to answer explicitly: (1) is a backend needed at all, (2) does BaaS/Serverless or Modular Service best fit domain complexity & budget, and (3) what exact server-side trust boundary enforces authorization?
- **Compatible approaches**: Pair with [Pragmatic Architecture and Boundaries](../architecture/pragmatic-architecture-and-boundaries.md), [Local-First and Offline-First](./local-first-and-offline-first.md), and [Cloud Providers](../operations/cloud-providers-aws-gcp-azure-vercel.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Modular monolith backend in one OCI container + PostgreSQL 19 (for durable custom products), OR Postgres-backed BaaS (Supabase with strict RLS) when speed-to-MVP dominates.
- **Migration path**: Postgres-backed BaaS -> move complex writes into a containerized Modular Service pointing at the *same* PostgreSQL database -> disable direct client table exposure once all routes flow through the API.
- **Validation checklist**:
  - [ ] Choice of no-backend / BaaS / Serverless / Modular Service is justified against domain complexity and cost.
  - [ ] Every BaaS-exposed table enforces tested RLS / Security Rules; admin/service keys exist strictly server-side.
  - [ ] Complex financial/privileged mutations execute exclusively in server-side code (never direct client DB writes).
  - [ ] Serverless backends use pooled DB connections and hard concurrency/spend caps.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://supabase.com/docs/guides/database/postgres/row-level-security | Supabase | Row Level Security (RLS) Security Guide (current) | 2026-12-21 | Mandatory server-enforced PostgreSQL RLS policies for direct-client BaaS tables |
| https://firebase.google.com/docs/rules | Google Firebase | Firebase Security Rules Documentation (current) | 2026-12-21 | Declarative server-side authorization and emulator testing for BaaS apps |
| https://martinfowler.com/bliki/MonolithFirst.html | Martin Fowler | MonolithFirst (2015, enduring reference) | 2026-12-21 | Why modular single-deployable services remain the default starting architecture |
| https://pocketbase.io/docs/ | PocketBase Maintainers | PocketBase Documentation (current) | 2026-12-21 | Self-hosted single-binary SQLite WAL BaaS architecture for lightweight apps |
