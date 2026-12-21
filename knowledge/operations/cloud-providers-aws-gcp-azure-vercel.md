---
id: knowledge.operations.aws
title: "Platform Selection and Operational Primitives: AWS, GCP, Azure, and Vercel"
kind: knowledge
domain: operations
status: active
version: 0.1.0
aliases: [aws, gcp, google-cloud, azure, vercel, cloud-providers, paas, knowledge.operations.gcp, knowledge.operations.azure, knowledge.operations.vercel]
covers: [knowledge.operations.aws, knowledge.operations.gcp, knowledge.operations.azure, knowledge.operations.vercel]
tags: [operations, aws, gcp, azure, vercel, cloud]
depends_on: [core.approvals, knowledge.operations.cloud]
related: [knowledge.operations.terraform, knowledge.operations.cloud, knowledge.operations.ci-cd]
sources: ["https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html", "https://cloud.google.com/run/docs/overview/what-is-cloud-run", "https://learn.microsoft.com/en-us/azure/container-apps/overview", "https://vercel.com/docs/oidc"]
updated: 2026-12-21
---

# Platform Selection and Operational Primitives: AWS, GCP, Azure, and Vercel

## Problem, Applicability, and Counterexamples

Maps concrete product workloads, organizational ecosystems, and cost/lock-in trade-offs to the right platform—highlighting each provider's highest-leverage primitives and sharpest operational/billing traps.

**When to use**: Selecting a primary cloud or PaaS for a greenfield product, migrating off a prototype host, or designing cross-service deployment boundaries.

**When to avoid / Counterexamples**:
- Do not pick a cloud provider solely by raw service count—pick the provider that matches your team's existing IAM/billing governance, primary runtime ecosystem, data locality requirements, and simplest managed primitive (e.g., Cloud Run / ECS Fargate / Vercel before raw EKS/GKE/AKS).

## Mechanism and Worked Example

### Amazon Web Services (AWS)
- **Core strengths**: Deepest global region footprint, mature IAM/Organizations multi-account isolation, ubiquitous hiring/ecosystem familiarity, and battle-tested building blocks (**ECS Fargate / App Runner** for managed containers, **RDS / Aurora** for Postgres/MySQL, **S3** for object storage, **SQS/SNS/EventBridge** for durable messaging, **Lambda** for bursty event compute, **CloudFront** CDN).
- **Operational guardrails**: Use **AWS Organizations** with separate `staging` and `production` accounts + **IAM Identity Center** (zero root-user daily usage; hardware MFA on root); authenticate GitHub Actions via **IAM OIDC** (zero long-lived `AKIA...` access keys); enforce **IMDSv2** on EC2; watch out for **NAT Gateway hourly + per-GB data processing charges** and **S3 public internet egress** (pair S3 with CloudFront or VPC Gateway Endpoints!).

### Google Cloud Platform (GCP)
- **Core strengths**: Cleanest project-based IAM/billing hierarchy, fast global fiber network, standout managed serverless container runtime (**Cloud Run** — scales seamlessly from 0 to N with native HTTP/2, WebSockets, concurrency tuning, and minimal YAML), **GKE Autopilot**, **Cloud SQL / AlloyDB**, **BigQuery** serverless OLAP, **Firestore** (Standard + Enterprise MongoDB-compat), and **Vertex AI / Gemini** ecosystem.
- **Operational guardrails**: Isolate environments into separate **GCP Projects** (not shared projects); authenticate CI via **Workload Identity Federation** (zero downloadable JSON service-account key files!); configure **Cloud Run `max-instances`** and budget Pub/Sub triggers explicitly to cap runaway traffic bills.

### Microsoft Azure
- **Core strengths**: Natural first choice for **Microsoft 365 / Entra ID (Azure AD)** enterprises, **.NET / C# / SQL Server** estates, and hybrid corporate agreements; key modern primitives include **Azure Container Apps** (serverless Envoy/KEDA containers), **AKS**, **Azure Database for PostgreSQL Flexible Server**, **Azure Storage**, **Azure Key Vault**, and **Service Bus**.
- **Operational guardrails**: Separate environments by **Azure Subscription** (not only Resource Groups, to enforce clean IAM & quota boundaries); use **Managed Identities** and GitHub OIDC Federated Credentials everywhere; verify regional availability and quota limits early before committing to GPU or specialty SKUs.

### Vercel (Managed Frontend & Full-Stack Edge PaaS)
- **Core strengths**: Zero-ops global CDN, automatic per-PR **Preview Deployments**, instant atomic rollbacks, first-class **Next.js / Astro / SvelteKit / Vite** integration, **Fluid Compute** (active-CPU-billed concurrent functions reducing idle wait cost on I/O & AI streaming!), and **Vercel OIDC Federation** (passwordless auth from GitHub Actions and passwordless Vercel-to-AWS/GCP access without static keys).
- **Operational guardrails**:
  - Enable **Spend Management** hard limits/alerts so viral DDoS or accidental infinite `useEffect` fetch loops cannot trigger uncapped bandwidth/function overages!
  - Protect Preview Deployments with Deployment Protection and non-indexable headers.
  - Keep core domain/database logic portable (standard Postgres + clean HTTP/API modules) rather than scattering proprietary platform-specific middleware across business logic—for long-running stateful WebSockets, heavy background workers, or predictable high-bandwidth workloads, pair a Vercel frontend with a portable containerized backend (VPS / Cloud Run / ECS).

### Objective Platform Selection Matrix
| Workload Archetype | Best Pragmatic Starting Point | Avoid Starting With |
|---|---|---|
| Marketing site / Docs / SPA / Next.js frontend | **Vercel** or **Cloudflare Pages** (with Spend Management cap) | Self-managed Kubernetes |
| Containerized full-stack SaaS (solo / small team, budget-first) | **Hardened VPS + Docker Compose + Caddy** (+ R2/managed Postgres) | Multi-region AWS EKS + NAT Gateways |
| Spiky / event-driven containerized API (zero OS ops) | **GCP Cloud Run** or **AWS ECS Fargate** | Bare EC2 fleet with manual ASG scripts |
| Microsoft / .NET / Entra ID enterprise workload | **Azure Container Apps** + Azure Postgres/SQL + Managed Identity | Unfamiliar cross-cloud stitching |
| Broad enterprise multi-service platform | **AWS** (Organizations + ECS/EKS + RDS + SQS) or **GCP** (Projects + Cloud Run/GKE) | Mixing 3 clouds simultaneously |

**Worked Example (unexecuted provider-portable architecture boundary):**

```text
# Unexecuted reference topology — zero cloud-SDK lock-in in core business logic
[Browser / Mobile]
       |
       v (HTTPS / TLS 1.3)
[Vercel / CDN Frontend]  --->  [Containerized API: VPS Compose | Cloud Run | ECS Fargate]
                                       |                 |
                                       v                 v
                             [PostgreSQL 19]    [S3-Compatible Object Storage]
                             (Standard SQL)     (AWS S3 | Cloudflare R2 | GCS)
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Lowest ops effort on Vercel / Cloud Run; Medium on AWS ECS / Azure Container Apps; always compare total monthly cost including **bandwidth egress, NAT Gateways, managed DB backups, and per-seat team fees** (`core/approvals.md` required before paid commitments).
- **Portability & lock-in**: Keeping compute in standard **OCI containers**, persistence in **PostgreSQL + S3 API**, telemetry in **OpenTelemetry**, and IaC in **OpenTofu** makes switching between VPS, AWS, GCP, and Azure practical in days instead of quarters.
- **Testing strategy**: Run provider-independent integration tests locally against standard containers (Postgres, S3-compatible emulator) and verify OIDC auth + spend limits in staging before production cutover.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Using AWS root account or downloadable GCP service-account JSON keys instead of OIDC/Workload Identity; placing staging and production in the same AWS account or GCP project; leaving Vercel Spend Management uncapped; building deep proprietary vendor lock-in into domain code (e.g., tightly coupling business logic to proprietary serverless trigger shapes) when standard HTTP containers stay portable; ignoring egress pricing on media-heavy apps.
- **Multi-agent guidance**: Always present a concrete monthly cost comparison (including idle floor and egress/NAT traps) when recommending a cloud provider, and require explicit user approval before creating paid accounts or services.
- **Compatible approaches**: Pair with [Cloud Strategy and Cost Optimization](./cloud-and-cost-optimization.md), [IaC with Terraform/OpenTofu and Ansible](./iac-terraform-and-ansible.md), and [Isolated Environments and Promotion](./environments-and-promotion.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Vercel/Cloudflare Pages (frontend) + Hardened VPS or GCP Cloud Run (containerized API) + Managed PostgreSQL + S3/R2 object storage.
- **Migration path**: Prototype on Vercel/VPS -> containerize API cleanly -> promote to Cloud Run / AWS ECS Fargate / Azure Container Apps inside isolated staging+prod accounts/projects -> Kubernetes only if fleet complexity truly demands it.
- **Validation checklist**:
  - [ ] Environments use isolated accounts/projects/subscriptions (zero shared staging/prod IAM boundary).
  - [ ] CI/CD uses OIDC / Workload Identity Federation (zero static cloud keys or JSON keyfiles).
  - [ ] Hard spend caps, budget alerts, and autoscaling `max_instances` ceilings are enabled.
  - [ ] Core workload remains portable via OCI containers, standard PostgreSQL, and S3-compatible storage.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html | Amazon Web Services | AWS Well-Architected Framework (current) | 2026-12-21 | Multi-account isolation, IAM OIDC, ECS/Lambda/RDS operational guidance, and egress/cost controls |
| https://cloud.google.com/run/docs/overview/what-is-cloud-run | Google Cloud | Google Cloud Run & Workload Identity Federation Documentation (current) | 2026-12-21 | Managed serverless OCI containers, concurrency/max-instances controls, and keyless WIF auth |
| https://learn.microsoft.com/en-us/azure/container-apps/overview | Microsoft Learn | Azure Container Apps & Managed Identities Documentation (current) | 2026-12-21 | Managed container hosting, subscription isolation, and Entra ID / Managed Identity security |
| https://vercel.com/docs/oidc | Vercel | Vercel Documentation: OIDC Federation, Spend Management & Fluid Compute (Dec 2026) | 2026-12-21 | Passwordless OIDC deployment/cloud auth, preview isolation, and serverless spend guardrails |
