---
id: knowledge.security.containers
title: "Container Runtime Security and Zero-Trust Network Segmentation"
kind: knowledge
domain: security
status: active
version: 0.1.0
aliases: [container-security, docker-security, network-segmentation, zero-trust, egress-filtering, knowledge.security.network]
covers: [knowledge.security.containers, knowledge.security.network]
tags: [security, containers, network, zero-trust, hardening]
depends_on: [core.security-policy, knowledge.security.secrets]
related: [knowledge.security.cis, knowledge.security.supply-chain]
sources: ["https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html", "https://csrc.nist.gov/pubs/sp/800/207/final", "https://docs.docker.com/engine/network/packet-filtering-firewalls/", "https://kubernetes.io/docs/concepts/security/pod-security-standards/"]
updated: 2026-12-21
---

# Container Runtime Security and Zero-Trust Network Segmentation

## Problem, Applicability, and Counterexamples

Limits attacker blast radius if an application container is compromised, preventing container escape to the host and lateral movement to databases, internal services, or cloud metadata endpoints.

**When to use**: Every containerized workload (`knowledge.operations.docker`, `knowledge.operations.compose`, `knowledge.operations.kubernetes`), VPS deployment, and cloud VPC.

**When to avoid / Counterexamples**:
- Do not rely on standard Linux containers alone as a hard security boundary for executing **untrusted third-party code** (such as user-submitted scripts or untrusted AI code execution)—use microVMs (Firecracker, Kata Containers) or gVisor kernel sandboxes instead.

## Mechanism and Worked Example

### Container Image and Runtime Isolation
- **Minimal, pinned images**: Use multi-stage builds with slim/distroless runtime images pinned by immutable `@sha256:` digest (excludes compilers, `curl`, shells, and package managers from production containers).
- **Non-root + dropped capabilities**: Run under a dedicated non-root `USER` (`uid >= 10000`), drop all Linux kernel capabilities (`cap_drop: ["ALL"]`), set `no-new-privileges: true`, mount rootfs `read_only: true` with a bounded `noexec,nosuid` `/tmp` `tmpfs`, and set explicit `memory`, `cpus`, and `pids` limits.
- **Host boundary invariants**: Never run `--privileged` containers and never bind-mount `/var/run/docker.sock` into application workloads (grants immediate host root).

### Network Segmentation and Zero-Trust Boundaries
Per **NIST SP 800-207 (Zero Trust Architecture)**, never treat "inside the VPC or Docker bridge" as implicitly trusted:
- **Tiered isolation**: Separate public ingress proxies (`edge`), application workloads (`app`), and stateful data stores (`internal_db`, marked `internal: true` in Compose / private subnets in cloud) with **default-deny ingress and egress**.
- **Zero public DB ports**: Never bind PostgreSQL, Redis, or admin dashboards to `0.0.0.0` on a public host. Remember the classic Linux VPS pitfall: **Docker modifies `iptables` directly and bypasses UFW `INPUT` rules** unless ports bind explicitly to `127.0.0.1:<port>:<port>` or firewall rules are placed in the `DOCKER-USER` chain.
- **East-west & egress control**: Authenticate and encrypt east-west traffic (mTLS or WireGuard overlays) and restrict container outbound egress so compromised pods cannot freely exfiltrate data or reach cloud metadata (`169.254.169.254`).

**Worked Example (Compose fragment, syntax checked with `docker compose config`):**

`REPLACE_WITH_DIGEST` is a placeholder and fails on purpose; resolve it with `docker buildx imagetools inspect IMAGE:TAG`. The `db` service shows network isolation only. Its password, volume, and health check are in [Docker and Compose](../operations/docker-and-compose.md).

```yaml
# compose.hardened.yaml — non-root, read-only rootfs, private DB network
services:
  api:
    image: ghcr.io/org/api@sha256:REPLACE_WITH_DIGEST
    user: "10001:10001"
    read_only: true
    tmpfs: ["/tmp:noexec,nosuid,size=64m"]
    cap_drop: ["ALL"]
    security_opt: ["no-new-privileges:true"]
    pids_limit: 256
    mem_limit: 512m
    networks: ["edge", "internal_db"]
  db:
    image: postgres:19-alpine@sha256:REPLACE_WITH_DIGEST
    networks: ["internal_db"] # Zero host ports published
networks:
  edge: {}
  internal_db: { internal: true }
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for non-root Dockerfiles, capability drops, and private Compose/VPC subnets; Medium–High for strict egress allowlisting, Kubernetes NetworkPolicies, and mTLS meshes.
- **Performance & scalability**: Non-root, `cap_drop: ALL`, and read-only rootfs incur zero CPU/latency penalty; microVM sandboxes add tens of milliseconds of startup overhead justified only for untrusted code execution.
- **Testing strategy**: Lint Dockerfiles (`Hadolint`), scan built images (`Trivy`/`Grype`), verify non-root runtime UID (`id -u`) and closed public DB sockets in staging smoke checks.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Running as `root` on `:latest` tags; publishing `5432:5432` on a public VPS expecting UFW to block it; storing secrets in Dockerfile `ARG`/`ENV` (persists in image history); leaving host metadata service IMDSv1 enabled in AWS (always require IMDSv2 hop limit = 1).
- **Multi-agent guidance**: Reject any agent-authored Dockerfile lacking a non-root `USER` directive or any Compose/Kubernetes manifest requesting `privileged: true` or binding data stores to public interfaces.
- **Compatible approaches**: Pair with [CIS Benchmarks and OWASP MASVS](./cis-and-masvs-baselines.md) and [Secrets, Keys, and TLS](./secrets-keys-and-tls.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Multi-stage non-root distroless/slim image + `cap_drop: ALL` + `no-new-privileges` + `internal: true` DB network + host firewall allowing only 80/443 and key-only SSH.
- **Migration path**: Hardened Compose on single VPS -> CI image/config scanning -> Kubernetes `restricted` Pod Security Standard + default-deny NetworkPolicies -> microVM sandboxes for untrusted code execution.
- **Validation checklist**:
  - [ ] Production images are digest-pinned, non-root, and drop all Linux capabilities.
  - [ ] Root filesystems are read-only with bounded `tmpfs` and CPU/RAM/PID limits.
  - [ ] Databases and caches expose zero public ports (verified externally).
  - [ ] Cloud hosts enforce IMDSv2 (or equivalent) and default-deny egress where feasible.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html | OWASP Foundation | OWASP Docker Security Cheat Sheet (current) | 2026-12-21 | Non-root containers, capability dropping, read-only rootfs, resource limits, and daemon socket isolation |
| https://csrc.nist.gov/pubs/sp/800/207/final | NIST | NIST SP 800-207: Zero Trust Architecture | 2026-12-21 | Micro-segmentation and eliminating implicit network-perimeter trust |
| https://docs.docker.com/engine/network/packet-filtering-firewalls/ | Docker Inc. | Docker Engine Documentation: Packet Filtering and Firewalls (current) | 2026-12-21 | DOCKER-USER iptables chain behavior and binding published ports safely |
| https://kubernetes.io/docs/concepts/security/pod-security-standards/ | Kubernetes / CNCF | Kubernetes Pod Security Standards (current) | 2026-12-21 | Restricted security profile for non-root, seccomp, and capability-dropped pods |
