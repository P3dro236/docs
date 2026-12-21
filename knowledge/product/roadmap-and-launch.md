---
id: knowledge.product.roadmap
title: "Outcome-Based Product Roadmaps and Production Launch Readiness"
kind: knowledge
domain: product
status: active
version: 0.1.0
aliases: [roadmap, now-next-later, launch, launch-readiness, go-live, progressive-rollout, knowledge.product.roadmap--release-checklist, knowledge.product.launch]
covers: [knowledge.product.roadmap, knowledge.product.launch]
tags: [product, roadmap, launch, release, operations]
depends_on: [core.approvals, knowledge.product.prd, knowledge.operations.rollback]
related: [knowledge.operations.monitoring, knowledge.security.backups, knowledge.product.seo]
sources: ["https://sre.google/sre-book/evolving-sre-engagement-model/", "https://www.svpg.com/the-alternative-to-roadmaps/", "https://www.prodpad.com/blog/invented-now-next-later-roadmap/"]
updated: 2026-12-21
---

# Outcome-Based Product Roadmaps and Production Launch Readiness

## Problem, Applicability, and Counterexamples

Communicates strategic product direction honestly without locking engineering into fictional 12-month Gantt commitments—and turns production launches from stressful all-or-nothing gambles into calm, verifiable, reversible rollouts.

**When to use**: Quarterly/annual product planning, aligning stakeholders on priorities, and executing any initial v1.0 launch, major migration, or high-visibility feature rollout.

**When to avoid / Counterexamples**:
- Never publish an external feature-date roadmap promising exact delivery dates 9 months out for un-shaped features—when discovery reveals better paths or regulatory blockers, rigid date promises force death-march quality cuts!
- Never treat "deployed to production URL" as "launched"—a launch completes only after monitoring, error budgets, backups, support docs, and real-user telemetry confirm healthy operation.

## Mechanism and Worked Example

### Outcome-Based Roadmaps (`Now / Next / Later`) vs. Rigid Feature-Date Charts
Replace brittle feature-factory Gantt charts with a **Now / Next / Later** horizon roadmap anchored to user/business **outcomes** (Janna Bastow / Marty Cagan):
- **Now (Current 4–6 weeks — High Confidence)**: Shaped, approved PRDs/RFCs actively in delivery with clear scope, acceptance criteria, and owners.
- **Next (1–2 quarters — Medium Confidence)**: Prioritized problem/opportunity themes currently in discovery or feasibility spikes (solution still flexible!).
- **Later (2+ quarters — Directional Bet)**: Strategic themes & bets explicitly labeled subject to learning—zero hard delivery dates!
- **Explicit Capacity Allocation**: Reserve a visible fixed percentage (typically **15%–25%**) of roadmap capacity continuously for security patching, dependency/LTS upgrades, reliability/observability, and high-churn technical debt payback ([Technical Debt Diagnosis](../quality/technical-debt-diagnosis.md))—otherwise reliability silently rots until an outage halts all features!

### Launch Readiness Checklists, Progressive Rollout, and Post-Launch Verification
Follow a **Launch Readiness Review (LRR)** checklist (`Go / No-Go` gate) scaled proportionally to blast radius:

| Readiness Pillar | Mandatory Go / No-Go Verification Before Opening Traffic |
|---|---|
| **Engineering & Quality** | CI green; backward-compatible Expand migrations verified on staging snapshot; k6 load test meets p95/p99 SLOs; critical E2E + `axe-core` WCAG 2.2 AA pass |
| **Security & Privacy** | Independent `role.security-auditor` check clean; secrets rotated & zero secrets in repo; TLS 1.3 + HSTS + CSP + rate limits active; privacy/LGPD/GDPR notices & erasure hooks verified |
| **Operations & Recovery** | Immutable backup + recent restore drill verified (`3-2-1-1-0`); SLO burn alerts & external uptime/TLS monitor live; billing/quota spend caps active; tested **Rollback Plan** ready (`core/approvals.md`!) |
| **Product, UX & Comms** | Support/FAQ docs & status page ready; analytics/RUM (`web-vitals`) verified without PII leakage; SEO canonical/`robots.txt` flipped from `noindex` (staging) to indexable (prod)! |

**Progressive Rollout Ladder (De-risking Launch Day)**:
1. **Dark Launch / Internal Dogfooding**: Ship code behind feature flag enabled strictly for internal team accounts in production (`0%` customer risk!).
2. **Design-Partner / Beta Cohort (1%–5%)**: Enable for opt-in early adopters; watch real error logs, support feedback, and p95/p99 latency for 24–72 hours.
3. **Staged General Availability (10% -> 25% -> 50% -> 100%)**: Advance each step only when SLO error/latency budgets remain green; keep rollback/kill-switch hot throughout!
4. **Post-Launch Review (T+7d / T+30d)**: Measure actual PRD success & guardrail metrics against targets, clean up expired rollout flags (with explicit approval per `core/approvals.md`), and capture blameless launch lessons.

**Worked Example (illustrative Go/No-Go launch record):**

The values are sample data. A gate is "go" only when every value is backed by evidence. Record what is still open next to what passed: a list of zeros and `true` hides accepted risks and missing approvals from the person who decides.

```yaml
# launch-readiness.yaml
release: "v1.0.0-billing-portal"
decision: "no-go" # go only when every gate passes and pending_approvals is empty
approval_owner: "product-and-tech-lead"
pending_approvals: ["legal: billing terms"]
gates:
  staging_migration_and_rollback_rehearsed: true
  security_audit: { critical: 0, high: 0, medium: 1, low: 3, report: "audits/2026-12-17.md" }
  wcag_2_2_aa_and_mobile_375_verified: true
  backup_restore_drill_verified_at: "2026-12-18"
  prod_robots_noindex_removed: true
  billing_spend_caps_enabled: true
open_risks: # every finding or failed check that ships, including low severity
  - { id: "SEC-14", severity: medium, owner: "api-team", due: "2027-01-15", accepted_by: "tech-lead" }
  - { id: "SEC-15..17", severity: low, owner: "web-team", due: "2027-02-01", accepted_by: "tech-lead" }
not_tested: ["load above 200 req/s"]
rollout_plan: ["internal (24h)", "beta 5% (48h)", "25% (24h)", "100%"]
rollback_trigger: "5xx > 1% for 2m OR p99 > 800ms OR any BOLA/auth anomaly"
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low (1–2 hours to maintain a single Now/Next/Later Markdown roadmap and run a pre-launch Go/No-Go checklist); prevents catastrophic launch-day outages, accidental `noindex` SEO disasters, and unmonitored failures.
- **Maintenance impact**: Re-evaluate roadmap priorities monthly/quarterly based on real post-launch outcome data rather than sticking blindly to outdated annual plans.
- **Testing strategy**: Rehearse the exact launch + rollback sequence on `staging` 48 hours before production cutover; verify post-launch smoke checks immediately after flipping production traffic.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: "Big-Bang Friday 5 PM Launch" to 100% of users with no feature flag, no staging rehearsal, and no rollback plan; leaving `X-Robots-Tag: noindex` or `Disallow: /` copied from staging onto production on launch day (de-indexes the entire site!); omitting ongoing 15–25% maintenance/security budget from the roadmap; launching with zero billing/rate-limit caps; declaring launch done without measuring whether the PRD's outcome metric actually moved!
- **Multi-agent guidance**: Per `core/approvals.md`, agents must **never** execute a production launch, flip public feature flags, merge into `main`, or publish releases without explicit user approval backed by verified Launch Readiness evidence.
- **Compatible approaches**: Pair with [Rollback and Deployment Safety](../operations/rollback-and-deployment-safety.md), [Monitoring and Health Checks](../operations/monitoring-and-health-checks.md), and [Technical SEO](./seo.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: A 1-page Git-versioned `Now / Next / Later` roadmap (with 20% maintenance allocation) + a 10-item Pre-Launch Go/No-Go checklist + internal-first -> 10% -> 100% staged rollout.
- **Migration path**: Simple milestone checklist -> Now/Next/Later outcome roadmap + Launch Readiness Review -> automated progressive canary rollouts tied directly to SLO burn metrics.
- **Validation checklist**:
  - [ ] Roadmap separates high-confidence `Now` commitments from directional `Next`/`Later` outcomes and reserves 15–25% for security/debt/ops.
  - [ ] Launch Readiness checks engineering, security, backups/rollback, monitoring, spend caps, and production SEO indexability before Go-Live.
  - [ ] Rollout progresses incrementally (internal -> beta -> staged GA) with explicit rollback triggers and human approval.
  - [ ] Post-launch review compares actual T+7d/T+30d metrics against PRD targets.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://sre.google/sre-book/evolving-sre-engagement-model/ | Google SRE | Site Reliability Engineering: Production Readiness Reviews (PRR / LRR) | 2026-12-21 | Structured pre-launch operational, monitoring, capacity, and rollback readiness gates |
| https://www.svpg.com/the-alternative-to-roadmaps/ | Marty Cagan / Silicon Valley Product Group (SVPG) | The Alternative to Roadmaps (published Sept 7, 2015) | 2026-12-21 | Framing product plans around prioritized business objectives and high-integrity commitments rather than speculative feature-date roadmaps |
| https://www.prodpad.com/blog/invented-now-next-later-roadmap/ | Janna Bastow / ProdPad | Why I Invented the Now-Next-Later Roadmap (published Oct 18, 2022) | 2026-12-21 | Communicating certainty horizons honestly across Now, Next, and Later buckets tied to business objectives |
