---
id: knowledge.operations.kubernetes
title: "Kubernetes (1.36–1.38): Orchestration Architecture, Workload Safety, and Adoption Criteria"
kind: knowledge
domain: operations
status: active
version: 0.1.0
aliases: [kubernetes, k8s, helm, gateway-api, gitops, argocd, hpa, pdb]
covers: [knowledge.operations.kubernetes]
tags: [operations, kubernetes, orchestration, containers, cloud-native]
depends_on: [knowledge.operations.docker, knowledge.security.containers]
related: [knowledge.operations.monitoring, knowledge.operations.rollback, knowledge.operations.terraform]
sources: ["https://kubernetes.io/releases/", "https://gateway-api.sigs.k8s.io/", "https://kubernetes.io/docs/concepts/security/pod-security-standards/", "https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/"]
updated: 2026-12-21
---

# Kubernetes (1.36–1.38): Orchestration Architecture, Workload Safety, and Adoption Criteria

## Problem, Applicability, and Counterexamples

Automates multi-node container scheduling, self-healing restarts, rolling zero-downtime upgrades, horizontal autoscaling, and declarative infrastructure reconciliation across large fleets of services.

**When to use**: Multi-team organizations running dozens of services, multi-node HA clusters with heterogeneous hardware (CPU + GPU node pools), strict multi-tenant workload isolation, or portable cloud-agnostic container platforms backed by dedicated platform engineering capacity.

**When to avoid / Counterexamples**:
- **Do NOT adopt Kubernetes** for a 1–5 developer team running 1–5 services and 1 database—Kubernetes introduces heavy control-plane upgrade cycles (3 minor releases/year, ~14 months support window!), RBAC, CNI, CSI, Gateway/Ingress, cert-manager, and observability tax that single-VPS Docker Compose or managed serverless containers (Cloud Run / ECS Fargate) eliminate completely.

## Mechanism and Worked Example

### Kubernetes Control Plane, Workload Reliability, and Gateway API
**Verified version baseline (Dec 2026)**: Kubernetes maintains the 3 most recent minor branches with ~14 months patch support: **1.38** (`1.38.0`, Dec 16, 2026, EOL Feb 28, 2028), **1.37** (`1.37.4`, EOL Oct 28, 2027), **1.36** (`1.36.8`, EOL Jun 28, 2027); **1.35** (`1.35.12`) enters maintenance mode Dec 28, 2026 (EOL Feb 28, 2027). Plan managed cluster minor upgrades (EKS/GKE/AKS) every 4–6 months so you never hit paid extended-support cliffs!

#### Production Workload Invariants
1. **Explicit `requests` and `limits` + QoS**: Set CPU/memory `requests` based on real p95 profiling so the scheduler packs nodes accurately; set memory `limits == requests` (Guaranteed/predictable OOM behavior) and avoid overly tight CPU limits that cause artificial CFS throttling (monitor `container_cpu_cfs_throttled_periods_total`).
2. **Probes & Graceful Shutdown**: Wire **`startupProbe`** (slow-boot protection), **`readinessProbe`** (gates Service/EndpointSlice traffic—never tie to external third-party health!), and **`livenessProbe`** (restarts deadlocked processes only). Pair with a **`preStop` sleep hook (5–10s)** before `SIGTERM` so kube-proxy/Gateway endpoints drain asynchronously without returning `502` bursts during rolling updates!
3. **High Availability & Disruption Safety**: Run `replicas >= 2` spread across failure zones (`topologySpreadConstraints`) and define a **`PodDisruptionBudget` (`minAvailable: 1`)** so voluntary node drains/upgrades never evict all pods simultaneously.
4. **Ingress-NGINX Retirement -> Gateway API**: Community **`ingress-nginx` was formally retired in March 2026**—for all new clusters (and migrations), adopt the standard **Kubernetes Gateway API** (`GatewayClass`, `Gateway`, `HTTPRoute`) backed by Envoy Gateway, Cilium, or Traefik v3.7+, rather than deprecated Ingress annotations.
5. **Security & GitOps**: Enforce the built-in **`restricted` Pod Security Standard** on application namespaces (non-root, `allowPrivilegeEscalation: false`, `capabilities: { drop: ["ALL"] }`, `seccompProfile: RuntimeDefault`), default-deny `NetworkPolicy` (or Cilium policies), and declarative **GitOps** reconciliation (**Argo CD** or **Flux**) instead of manual `kubectl apply` from developer laptops.

**Worked Example (unexecuted production-hardened Kubernetes Deployment + PDB):**

```yaml
# deployment.yaml (unexecuted example — restricted PSS, probes, preStop drain, topology spread)
apiVersion: apps/v1
kind: Deployment
metadata:
  name: billing-api
spec:
  replicas: 2
  revisionHistoryLimit: 5
  strategy:
    type: RollingUpdate
    rollingUpdate: { maxUnavailable: 0, maxSurge: 1 }
  selector:
    matchLabels: { app: billing-api }
  template:
    metadata:
      labels: { app: billing-api }
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        seccompProfile: { type: RuntimeDefault }
      terminationGracePeriodSeconds: 35
      topologySpreadConstraints:
        - maxSkew: 1
          topologyKey: topology.kubernetes.io/zone
          whenUnsatisfiable: ScheduleAnyway
          labelSelector: { matchLabels: { app: billing-api } }
      containers:
        - name: api
          image: ghcr.io/org/billing-api@sha256:REPLACE_WITH_DIGEST
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities: { drop: ["ALL"] }
          resources:
            requests: { cpu: "250m", memory: "256Mi" }
            limits: { memory: "256Mi" }
          readinessProbe:
            httpGet: { path: /readyz, port: 3000 }
            periodSeconds: 5
          livenessProbe:
            httpGet: { path: /livez, port: 3000 }
            periodSeconds: 15
          lifecycle:
            preStop:
              sleep: { seconds: 5 } # native action (stable since 1.34); exec needs a shell, which distroless images lack
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: High (managed control-plane fees + baseline node pool overhead + add-on maintenance for CNI, Gateway, cert-manager, External Secrets, observability, and mandatory 4–6 month minor version upgrades).
- **Performance & scalability**: Horizontal Pod Autoscaler (HPA) + Karpenter / Cluster Autoscaler scales smoothly from 2 to 2,000 pods once workloads are stateless and requests/limits are calibrated.
- **Testing strategy**: Validate manifests in CI with `kubeconform`, policy gates (`Kyverno` / OPA Gatekeeper), and `Helm`/`Kustomize` golden snapshot diffs; run staging upgrade rehearsals before upgrading production control-plane minor versions.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Deploying Kubernetes for a tiny 2-service startup; leaving `ingress-nginx` unmigrated post-March 2026 retirement; omitting `requests` (causes unpredictable BestEffort OOM kills) or `PodDisruptionBudget`; putting downstream DB checks inside `livenessProbe` (causes cluster-wide crash-loop cascades during a brief DB hiccup!); running `kubectl edit` directly in production bypassing GitOps; running stateful primary databases in K8s without a mature operator (CloudNativePG) and tested PITR backups.
- **Multi-agent guidance**: Never let agents propose Kubernetes by default—require explicit multi-node scale, team-count, or workload-isolation justification over Docker Compose or Cloud Run/Fargate; reject manifests violating `restricted` Pod Security Standards.
- **Compatible approaches**: Pair with [Health Checks and Monitoring](./monitoring-and-health-checks.md), [Rollback and Deployment Safety](./rollback-and-deployment-safety.md), and [IaC with Terraform/OpenTofu and Ansible](./iac-terraform-and-ansible.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Single-VPS Docker Compose (for small/personal apps) or managed serverless containers (Google Cloud Run, AWS ECS Fargate / App Runner) when you want container portability with zero cluster management.
- **Migration path**: Docker Compose -> Managed serverless containers (Cloud Run / ECS Fargate) -> Managed Kubernetes (GKE Autopilot / EKS / AKS) with Gateway API + GitOps once multi-service scale justifies dedicated platform ownership.
- **Validation checklist**:
  - [ ] Cluster runs a supported minor release (`1.36`–`1.38`) with a scheduled upgrade cadence.
  - [ ] All workloads declare `requests`/`limits`, `readinessProbe`, `livenessProbe`, `preStop` drain, `PDB`, and `restricted` PSS.
  - [ ] Traffic routing uses Gateway API or a maintained controller (zero retired `ingress-nginx`).
  - [ ] Production state reconciles declaratively via GitOps (zero manual `kubectl edit`).

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://kubernetes.io/releases/ | Kubernetes / CNCF | Kubernetes Releases & Patch Support Schedule (v1.38.0 Dec 16, 2026) | 2026-12-21 | Supported minor branches (1.36-1.38), ~14-month support window, and EOL dates |
| https://gateway-api.sigs.k8s.io/ | Kubernetes SIG-Network | Kubernetes Gateway API Documentation (current) | 2026-12-21 | Standardized replacement for legacy Ingress annotations (post-March 2026 ingress-nginx retirement) |
| https://kubernetes.io/docs/concepts/security/pod-security-standards/ | Kubernetes / CNCF | Kubernetes Pod Security Standards (current) | 2026-12-21 | Restricted namespace security profile for production workloads |
| https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/ | Kubernetes / CNCF | Configure Liveness, Readiness and Startup Probes (current) | 2026-12-21 | Distinct probe semantics and graceful shutdown lifecycle hooks |
