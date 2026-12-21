---
id: knowledge.operations.caddy
title: "Edge Reverse Proxies Compared: Caddy (v2.11), Nginx (1.30), and Traefik (v3.7)"
kind: knowledge
domain: operations
status: active
version: 0.1.0
aliases: [reverse-proxy, caddy, nginx, traefik, acme, tls-termination, load-balancer, knowledge.operations.nginx, knowledge.operations.traefik]
covers: [knowledge.operations.caddy, knowledge.operations.nginx, knowledge.operations.traefik]
tags: [operations, caddy, nginx, traefik, networking, tls]
depends_on: [core.security-policy, knowledge.security.secrets]
related: [knowledge.operations.docker, knowledge.operations.linux, knowledge.operations.kubernetes]
sources: ["https://caddyserver.com/docs/caddyfile", "https://nginx.org/en/docs/", "https://doc.traefik.io/traefik/"]
updated: 2026-12-21
---

# Edge Reverse Proxies Compared: Caddy (v2.11), Nginx (1.30), and Traefik (v3.7)

## Problem, Applicability, and Counterexamples

Terminates TLS 1.3 cleanly at the network edge, enforces request size/rate/timeout limits, forwards real client headers safely, and routes HTTP/2/HTTP/3/WebSocket/SSE traffic to internal application containers without exposing backend ports directly.

**When to use**: Every VPS, home server, self-hosted Docker Compose stack, or Kubernetes ingress/gateway edge.

**When to avoid / Counterexamples**:
- When deploying solely to a managed edge platform (Vercel, Cloudflare Workers, Cloud Run with managed custom domains), the platform already provides TLS termination and routing—adding a redundant self-managed proxy adds latency and failure modes.

## Mechanism and Worked Example

### Caddy (v2.11.x): Automatic HTTPS and Minimal Ops
**Verified baseline (Dec 2026)**: **Caddy v2.11.x** (`v2.11.9`, Nov 5, 2026; Go single binary, Apache-2.0).
- **Core philosophy**: Automatic HTTPS by default—issues and renews Let's Encrypt / ZeroSSL ACME certificates, handles OCSP stapling, HTTP->HTTPS redirects, HTTP/2 & HTTP/3, and WebSockets in ~4 lines of `Caddyfile` (no separate Certbot cron!).
- **Best fit**: Single-VPS production apps, multi-subdomain staging/prod stacks (e.g., `api.*`, `portal.*`, `admin.*`), home servers, and teams wanting concise Git-versioned routing with minimal ops burden.

### Nginx (1.30.x Stable): Explicit Control and High-Tuning Edge
**Verified baseline (Dec 2026)**: **Nginx 1.30.x stable** (`1.30.6`) / **1.31.x mainline** (`1.31.8`, BSD-2-Clause; note F5 stewardship and the community `freenginx` fork).
- **Core philosophy**: Verbose, explicit, rock-solid C event loop with decades of battle-tested tuning for micro-caching, high-throughput static file serving (`sendfile`), custom Lua/OpenResty or njs scripting, and idiosyncratic enterprise routing.
- **Caveats**: Requires separate ACME tooling (`certbot` / `acme.sh`) + reload hooks, explicit WebSocket upgrade headers (`Upgrade` + `Connection`), explicit `proxy_buffering off;` for SSE/LLM streaming, and remembering that **community Kubernetes `ingress-nginx` was retired in March 2026** (distinct from core Nginx server and F5 NGINX Ingress Controller).

### Traefik (v3.7.x): Dynamic Container & Kubernetes Discovery
**Verified baseline (Dec 2026)**: **Traefik v3.7.x** (`v3.7.19`, Nov 13, 2026; Go, MIT).
- **Core philosophy**: Watches Docker, Kubernetes Gateway API / Ingress, or Consul dynamically and updates routes/ACME certificates live with zero restarts as containers scale up/down. Ships an Ingress-NGINX compatibility provider easing post-March 2026 migrations.
- **Critical security footguns**:
  1. **Always set `--providers.docker.exposedbydefault=false`**—otherwise Traefik automatically exposes *every* container on the host!
  2. Avoid mounting `/var/run/docker.sock` directly into an internet-facing Traefik container without a read-only socket proxy (such as `tecnativa/docker-socket-proxy` permitting `CONTAINERS=1` read-only only) to limit blast radius if the edge proxy is compromised.

### Objective Decision Matrix & Shared Edge Invariants
| Requirement | Winner | Why |
|---|---|---|
| Simplest VPS / staging+prod HTTPS-as-code | **Caddy v2.11** | 4-line `Caddyfile`, native ACME + HTTP/3 + WebSocket + zero Certbot drift |
| Dynamic Docker/K8s ephemeral preview containers | **Traefik v3.7** | Label/Gateway-API discovery without editing central proxy configs |
| Extreme static-file/caching/custom edge tuning | **Nginx 1.30** | Unmatched tuning ecosystem and predictable low-RAM C footprint |

**Universal edge proxy settings forgotten most often (check on ALL three)**:
1. Explicit **`client_max_body_size` / `request_body { max_size }`** matching upload limits.
2. Disable proxy response buffering on **SSE / LLM streaming** endpoints (otherwise tokens stall until buffer fills!).
3. Tune upstream read timeouts for WebSockets/long streaming requests (`read_timeout` / `proxy_read_timeout`).
4. Strip/overwrite untrusted incoming `X-Forwarded-For` / `X-Real-IP` headers at the edge so clients cannot spoof IPs to bypass rate limiters!
5. Monitor TLS certificate expiry externally—ACME renewals silently break on changed DNS/firewall rules.

**Worked Example (unexecuted concise Caddyfile with security headers, upload cap, and SSE-safe proxying):**

```caddyfile
# Caddyfile (unexecuted example — Caddy v2.11 production edge)
api.example.com {
  encode zstd gzip
  request_body {
    max_size 10MB
  }
  header {
    Strict-Transport-Security "max-age=31536000" # includeSubDomains only after every subdomain serves HTTPS
    X-Content-Type-Options "nosniff"
    Referrer-Policy "strict-origin-when-cross-origin"
    -Server
  }
  reverse_proxy api:3000 {
    flush_interval -1 # Ensures SSE / LLM token streams flush immediately without buffering
  }
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Lowest for Caddy (~15 min to production TLS 1.3); Medium for Traefik (label discipline + socket proxy) and Nginx (Certbot renewal + explicit header boilerplate).
- **Performance & scalability**: All three handle thousands of concurrent TLS 1.3 connections per vCPU cleanly; TLS termination rarely bottlenecks before application or database layers.
- **Testing strategy**: Validate configs in CI (`caddy validate`, `nginx -t`), verify HSTS/security headers, test SSE streaming flush latency, verify `X-Forwarded-For` anti-spoofing, and monitor cert expiry externally.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Forgetting `--providers.docker.exposedbydefault=false` in Traefik; mounting raw read-write `/var/run/docker.sock` directly into a public edge container; trusting client-supplied `X-Forwarded-For` blindly in app rate limiters; forgetting `proxy_buffering off` / `flush_interval -1` on SSE endpoints; leaving unmonitored ACME renewals to expire silently; exposing the Traefik dashboard (`--api.insecure=true`) publicly!
- **Multi-agent guidance**: Default to **Caddy** for single-VPS and staging/prod Docker Compose deployments unless dynamic container discovery (Traefik) or explicit Nginx micro-caching is required; require config validation commands (`caddy validate` / `nginx -t`) on every proxy diff.
- **Compatible approaches**: Pair with [Secrets, Keys, and TLS](../security/secrets-keys-and-tls.md), [Docker and Compose](./docker-and-compose.md), and [Linux, VPS, and Home Server](./linux-vps-and-home-server.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: **Caddy v2.11** with Git-versioned `Caddyfile` + explicit body limits, security headers, and external cert-expiry monitoring.
- **Migration path**: Caddy on VPS -> Traefik v3.7 + socket proxy when deploying dynamic ephemeral previews/services -> Kubernetes Gateway API (Traefik/Envoy Gateway) at multi-node cluster scale.
- **Validation checklist**:
  - [ ] TLS 1.3 enabled with automated ACME renewal and external `< 14 days` expiry alert.
  - [ ] Body size limits, streaming flush (`SSE`), WebSocket headers, and upstream timeouts are explicitly configured.
  - [ ] `X-Forwarded-For` is overwritten/trusted only from known edge proxy hops.
  - [ ] Traefik sets `exposedbydefault=false`, disables insecure dashboard, and isolates Docker socket access.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://caddyserver.com/docs/caddyfile | Caddy / Matt Holt | Caddy Documentation (v2.11.x, Nov 2026) | 2026-12-21 | Automatic HTTPS/ACME, Caddyfile reverse_proxy, flush_interval for SSE, and header directives |
| https://nginx.org/en/docs/ | Nginx / F5 | Nginx Documentation (1.30.x stable / 1.31.x mainline, 2026) | 2026-12-21 | Explicit HTTP/TLS reverse proxying, buffering controls, and upstream tuning |
| https://doc.traefik.io/traefik/ | Traefik Labs | Traefik Proxy Documentation (v3.7.x, Nov 2026) | 2026-12-21 | Dynamic Docker/Kubernetes Gateway API service discovery and exposedByDefault safety |
