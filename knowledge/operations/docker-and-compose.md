---
id: knowledge.operations.docker
title: "Docker Engine (29.x) and Docker Compose (v5.8): Reproducible Images and Multi-Container Stacks"
kind: knowledge
domain: operations
status: active
version: 0.1.0
aliases: [knowledge.operations.docker--docker, dockerfile, buildkit, docker-compose, compose-v5, containers, knowledge.operations.compose]
covers: [knowledge.operations.docker, knowledge.operations.compose]
tags: [operations, docker, compose, containers, reproducible-infra]
depends_on: [core.security-policy, knowledge.security.containers]
related: [knowledge.operations.kubernetes, knowledge.operations.linux, knowledge.operations.ci-cd]
sources: ["https://docs.docker.com/build/building/best-practices/", "https://github.com/docker/compose/releases", "https://compose-spec.io/"]
updated: 2026-12-21
---

# Docker Engine (29.x) and Docker Compose (v5.8): Reproducible Images and Multi-Container Stacks

## Problem, Applicability, and Counterexamples

Packages an application and its exact OS/runtime dependencies into an immutable, reproducible OCI image—and orchestrates multi-container stacks (app + database + cache + reverse proxy) identically across developer laptops, CI runners, and single-host VPS production.

**When to use**: Almost all backend APIs, worker services, local dependency stacks, and single-host/small-team production deployments.

**When to avoid / Counterexamples**:
- Do not containerize simple static HTML/JS sites (serve directly from CDN/object storage) or single-binary local desktop/CLI utilities.
- Do not run stateful high-availability multi-node databases inside naive Docker Compose without explicit backup/failover tooling—on single-node VPS, keep DB volumes on reliable host storage with continuous WAL backups (`knowledge.security.backups`).

## Mechanism and Worked Example

### Docker Image Architecture, Multi-Stage Builds, and Layer Caching
**Verified baseline (Dec 2026)**: **Docker Engine 29.x** (`29.10`+) with BuildKit / Docker Bake enabled by default.
1. **Multi-stage builds**: Compile/bundle in a full builder stage, then copy *only* compiled artifacts and production runtime files into a minimal/distroless final stage (cuts image size 5x–20x and removes compilers/`curl`/shells from attack surface).
2. **Layer-cache ordering**: Copy dependency manifests (`package.json`, `package-lock.json`) and install dependencies *before* `COPY . .` so application source edits reuse the cached dependency layer in seconds. Use BuildKit cache mounts (`--mount=type=cache`) for package manager caches and **never** pass secrets in `ENV`/`ARG`—use `--mount=type=secret` during builds!
3. **Strict `.dockerignore`**: Exclude `.git`, `node_modules`, `.env*`, local build outputs, and test fixtures to shrink build context and prevent leaking secrets into layers.
4. **Signal handling (`PID 1`)**: Run processes via JSON exec form (`CMD ["node", "dist/server.js"]`, never shell form `CMD node ...`) and enable `init: true` (tini) or handle `SIGTERM`/`SIGINT` explicitly so containers drain in-flight HTTP requests gracefully instead of hanging 10s until `SIGKILL`.
5. **Security invariants**: Pin base images by `@sha256:` digest, run as a non-root `USER`, drop capabilities, and scan images in CI ([Container and Network Hardening](../security/container-and-network-hardening.md)).

### Docker Compose (v5.x) for Local Dev and Single-Host Production
**Verified baseline (Dec 2026)**: **Docker Compose v5.8.0** (Nov 2026; Compose jumped from `v2.40` to `v5.0` in Dec 2025 to eliminate confusion with legacy file-format versions; omit the obsolete top-level `version:` key in `compose.yaml`!).
Key Compose v5 operational capabilities:
- **Explicit reconciliation engine (v5.2–v5.5)**: Plans diffs across containers, image digests, volumes, and renamed networks before applying (note: upgrading from Compose v2 to v5.5+ can recreate existing containers on first `up` due to stricter digest reconciliation—test in staging first!).
- **`pre_start` lifecycle hooks (v5.3+) & jobs (v5.6–v5.8)**: Run version-controlled init tasks, DB migrations, or manual/scheduled jobs cleanly alongside services (scheduled jobs require Docker Engine 29.10+ with jobs extension).
- **Deterministic startup ordering**: Pair `depends_on: { db: { condition: service_healthy } }` with real `healthcheck:` probes (never blindly wait for TCP port open alone).
- **File layering**: Keep shared base in `compose.yaml`, local dev overrides (bind mounts, hot reload, exposed dev ports) in `compose.override.yaml` (auto-loaded locally), and hardened prod settings (`restart: unless-stopped`, resource limits, read-only rootfs, zero exposed DB ports, pinned digests) in `compose.prod.yaml` invoked explicitly with `docker compose -f compose.yaml -f compose.prod.yaml up -d --wait`.
- **Log rotation invariant**: Always set bounded Docker logging (`json-file` with `max-size: "10m"`, `max-file: "5"`)—default unbounded JSON logs fill VPS root disks silently and crash hosts!

**Worked Example (multi-stage Dockerfile built and run; Compose file validated with `docker compose config`):**

`REPLACE_WITH_DIGEST` is a placeholder and fails on purpose. Get the real value with `docker buildx imagetools inspect node:26-bookworm-slim`, and let Renovate or Dependabot update it. Keep the builder and runtime on the same Node.js major: native modules compiled for one ABI do not load in another. If you compile native modules, also build on the runtime's Debian release or an older one.

```dockerfile
# Dockerfile — multi-stage, BuildKit cache, non-root, exec-form CMD
FROM node:26-bookworm-slim@sha256:REPLACE_WITH_DIGEST AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN --mount=type=cache,target=/root/.npm npm ci --ignore-scripts
COPY tsconfig.json ./
COPY src ./src
RUN npm run build && npm prune --omit=dev

FROM gcr.io/distroless/nodejs26-debian13:nonroot@sha256:REPLACE_WITH_DIGEST
WORKDIR /app
COPY --from=build /app/node_modules ./node_modules
COPY --from=build /app/dist ./dist
USER nonroot
EXPOSE 3000
CMD ["dist/server.js"]
```

```yaml
# compose.prod.yaml — bounded logs, health-gated
services:
  api:
    image: ghcr.io/org/api@sha256:REPLACE_WITH_DIGEST
    init: true
    restart: unless-stopped
    read_only: true
    tmpfs: ["/tmp:noexec,nosuid,size=64m"]
    cap_drop: ["ALL"]
    security_opt: ["no-new-privileges:true"]
    deploy:
      resources:
        limits: { cpus: "1.0", memory: "512M" }
    logging:
      driver: json-file
      options: { max-size: "10m", max-file: "5" }
    depends_on:
      db: { condition: service_healthy }
    networks: [edge, internal_db]

  db:
    image: postgres:19-alpine@sha256:REPLACE_WITH_DIGEST
    restart: unless-stopped
    environment:
      POSTGRES_USER: app
      POSTGRES_DB: app
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password # without a password the image refuses to start
    secrets: [db_password]
    volumes: ["pgdata:/var/lib/postgresql"] # 18+ path; 17 and older use /var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $$POSTGRES_USER -d $$POSTGRES_DB"]
      interval: 5s
      timeout: 3s
      retries: 10
    networks: [internal_db]

volumes:
  pgdata:
secrets:
  db_password: { file: ./secrets/db_password }
networks:
  edge: {}
  internal_db: { internal: true }
```

**PostgreSQL volume path.** From version 18 the official image stores data in a versioned directory under `/var/lib/postgresql`. In our test the `postgres:19` container exited at startup when a volume was mounted at the old `/var/lib/postgresql/data` path. Changing the path does not upgrade existing data: a major upgrade still needs `pg_upgrade` or dump and restore, after a tested backup.

## Implementation Cost and Maintenance

- **Setup & maintenance**: Very low; Docker Compose on a single hardened VPS runs production SaaS workloads cleanly for $10–$80/month with near-zero orchestration complexity.
- **Performance & scalability**: Linux containers add negligible CPU/memory overhead (native cgroups/namespaces); schedule periodic `docker image prune` (preserving the prior known-good rollback tag!) to keep disk usage bounded.
- **Testing strategy**: Lint Dockerfiles (`hadolint`), validate merged Compose config (`docker compose config`), and test container graceful `SIGTERM` shutdown + healthcheck readiness in CI.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Putting `.env` or secrets into `Dockerfile` `ARG`/`ENV`; omitting `.dockerignore`; leaving default infinite container log growth (fills VPS disk -> outage); using `:latest` tags in production (breaks deterministic rollback); forgetting `init: true` or `SIGTERM` handling (drops active HTTP requests on every deploy); running `docker compose down -v` accidentally in production (destroys named database volumes!).
- **Multi-agent guidance**: Forbid agents from running `docker compose down -v` or `docker system prune -a --volumes` without explicit user approval; require every generated Compose file to declare bounded log rotation, healthchecks, and non-root execution.
- **Compatible approaches**: Pair with [Reverse Proxies (Caddy, Nginx, Traefik)](./reverse-proxies-caddy-nginx-traefik.md), [Linux, VPS, and Home Server](./linux-vps-and-home-server.md), and [Kubernetes](./kubernetes.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Multi-stage non-root Dockerfile + `compose.yaml` / `compose.prod.yaml` + Caddy reverse proxy on a single VPS (covers 90% of personal and small-to-medium production apps).
- **Migration path**: Local Docker Compose -> single-VPS Compose + Caddy + WAL backups -> managed container PaaS (Cloud Run / Fly.io / ECS Fargate) -> Kubernetes only when multi-node orchestration criteria are genuinely met.
- **Validation checklist**:
  - [ ] Multi-stage Dockerfile with strict `.dockerignore`, pinned digest base, non-root `USER`, and exec-form `CMD`.
  - [ ] `compose.yaml` omits deprecated `version:` key, sets healthchecks, bounded `logging`, and resource limits.
  - [ ] Graceful `SIGTERM` draining verified (zero dropped requests during container stop).
  - [ ] Internal data networks set `internal: true` with zero public host ports.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://docs.docker.com/build/building/best-practices/ | Docker Inc. | Dockerfile Best Practices & BuildKit Documentation (current) | 2026-12-21 | Multi-stage builds, layer caching, cache/secret mounts, and .dockerignore hygiene |
| https://github.com/docker/compose/releases | Docker Inc. | Docker Compose Releases (v5.8.0, Nov 2026; Docker Engine 29.10+) | 2026-12-21 | Compose v5 reconciliation engine, pre_start hooks, scheduled jobs, and Docker Bake integration |
| https://compose-spec.io/ | Compose Specification Community | Compose Specification (current) | 2026-12-21 | Portable multi-container service, network, volume, healthcheck, and resource syntax |
