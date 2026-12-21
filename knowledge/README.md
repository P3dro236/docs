---
id: area.knowledge
title: Knowledge Reference Library
kind: area
status: active
version: 0.1.0
aliases: [knowledge, knowledge-base, reference-library]
tags: [area, knowledge, reference, engineering, architecture, security, quality, operations, ai, collaboration]
depends_on: [core.context-engineering, template.knowledge]
related:
  - root.readme
  - knowledge.engineering.kiss
  - knowledge.engineering.solid
  - knowledge.engineering.refactoring
  - knowledge.architecture.layered
  - knowledge.security.owasp-top-10
  - knowledge.quality.code-review
  - knowledge.quality.regression
  - knowledge.quality.debt
  - knowledge.operations.git
  - knowledge.ai.prompting
  - knowledge.collaboration.handoff
updated: 2026-12-21
---

# Knowledge Reference Library

`knowledge/` holds 162 reference articles that cover 382 topics. Skills, roles and workflows load them on demand. Do not load the directory as a whole.

## Quickstart

1. Start from the task, not from the library. If a skill fits, open it first ([skills](../skills/README.md)); it links the articles it needs.
2. Otherwise pick one row below, or search for the topic or an alias in [registry/catalog.json](../registry/catalog.json).
3. Read `Problem, Applicability, and Counterexamples` first, then `Simpler Alternatives and Migration Path`. Read the worked example only if you will implement it.
4. Check `status`, `updated` and the example's label before you rely on it. See [How far to trust an article](#how-far-to-trust-an-article).
5. Confirm versions, prices and limits at the linked source on the day you use them.

| I need to | Start with |
|---|---|
| Choose a structure for a new system | [pragmatic architecture](architecture/pragmatic-architecture-and-boundaries.md) |
| Decide between a workflow and an agent | [agents and harnesses](ai/agents-and-harnesses.md) |
| Search private documents per tenant | [RAG and embeddings](ai/rag-and-embeddings.md) |
| Change a live database schema | [migrations and seeds](data/migrations-and-seeds.md) |
| Stop double charges and lost updates | [concurrency and idempotency](data/concurrency-locks-and-idempotency.md) |
| Design an HTTP API | [REST and OpenAPI](backend/rest-and-openapi.md) |
| Call a service that fails | [resilience and retries](backend/resilience-retries-and-rate-limits.md) |
| Review who can access what | [authorization](security/authorization-and-access-control.md) |
| Change code that has no tests | [regression and characterization](quality/regression-and-characterization-testing.md) |
| Review a change | [code review](quality/code-review.md) |
| Ship, and be able to undo it | [rollback and deployment safety](operations/rollback-and-deployment-safety.md) |
| Prove that a backup works | [backups and recovery](security/backups-dr-and-incident-response.md) |
| Make an interface accessible | [accessibility](design/accessibility.md) |

## How far to trust an article

- `status: active` means the article passed the structural checks and an editorial review. It does not mean that every claim was checked against its source.
- `status: partial` means a known gap remains; the article names it. 11 articles are partial: [prompting](ai/prompting.md), [pragmatic-architecture-and-boundaries](architecture/pragmatic-architecture-and-boundaries.md), [multi-agent-handoff-and-isolation](collaboration/multi-agent-handoff-and-isolation.md), [clean-code-principles](engineering/clean-code-principles.md), [refactoring](engineering/refactoring.md), [solid-and-modular-design](engineering/solid-and-modular-design.md), [git-workflow-and-worktrees](operations/git-workflow-and-worktrees.md), [code-review](quality/code-review.md), [regression-and-characterization-testing](quality/regression-and-characterization-testing.md), [technical-debt-diagnosis](quality/technical-debt-diagnosis.md), [appsec-audit-vectors](security/appsec-audit-vectors.md).
- An example labeled `unexecuted` was never run as printed. An example labeled with a tested version was run on that version only.
- `Retrieved` in a source table is the date the link was recorded. It is not the version of the source, and `(current)` means that the page changes over time.
- Volatile topics have a recheck condition in [review-triggers.csv](../maintenance/review-triggers.csv). When its change event happens, run its retest before you rely on the article.

## Glossary

| Term | Meaning here |
|---|---|
| Article | One file in `knowledge/`, with one canonical `id` |
| Topic | A `knowledge.<domain>.<name>` ID. An article can cover several, listed in `covers` |
| Alias | Another search term that resolves to an article |
| Skill | A procedure to carry out a task; an article explains, a skill instructs |
| Harness | The program that runs an agent: Claude Code, Codex, Gemini CLI and others |
| Adapter | The files that connect this library to one harness |
| Pin | A project's fixed library release; in a source, an address whose content cannot change |
| Gate | A check that must pass before work moves on |
| Retest | What to run again after a change event |

## Domains

| Directory | Articles | Scope |
|---|---|---|
| [`ai/`](#ai) | 11 | Justify inference, portability, fallback, and cost |
| [`architecture/`](#architecture) | 10 | Compare fit, failure modes, cost, and migration |
| [`backend/`](#backend) | 9 | Decide whether a service is needed and specify contracts |
| [`collaboration/`](#collaboration) | 5 | Reduce coordination overhead and preserve context |
| [`data/`](#data) | 16 | Choose persistence, model entities, and plan recovery |
| [`design/`](#design) | 10 | Define identity, tokens, examples, and anti-patterns |
| [`engineering/`](#engineering) | 6 | Choose principles by the cost of change |
| [`frontend/`](#frontend) | 9 | Select rendering, components, and state boundaries |
| [`languages/`](#languages) | 14 | Version, idioms, typing, tooling, and maintainable examples |
| [`operations/`](#operations) | 12 | Estimate cost, deploy safely, and recover |
| [`platforms/`](#platforms) | 10 | Document platform constraints and validation |
| [`product/`](#product) | 6 | Define outcomes and constraints for launch |
| [`products/`](#products) | 8 | Match density and navigation to product tasks |
| [`quality/`](#quality) | 10 | Map checks to risks and verify outcomes |
| [`security/`](#security) | 12 | Specify defensive requirements and evidence |
| [`styles/`](#styles) | 7 | Show when each visual direction helps or hinders |
| [`ux/`](#ux) | 7 | Map task evidence to interaction choices |

## Authoring

Use [templates/KNOWLEDGE.md](../templates/KNOWLEDGE.md). Before an article goes from `partial` to `active`, check it against current primary documentation and close the gaps it lists. Edit the superseded text in place; do not add a correction beside it. Add the article to the index below: a repository test fails if it is missing.

## Index

### ai

- [AI Agents and Execution Harnesses: Bounded Loops, Sandboxing, and Reliability](ai/agents-and-harnesses.md) · `knowledge.ai.agents`
- [AI Prompt Caching, Quotas, Rate Limits, and Token Cost Engineering](ai/caching-quotas-and-token-cost.md) · `knowledge.ai.caching`
- [Context Engineering, Compaction, and Multi-Tier AI Memory Systems](ai/context-and-memory.md) · `knowledge.ai.context`
- [Fine-Tuning (SFT, LoRA/QLoRA, DPO/RL) vs. Prompting and RAG](ai/fine-tuning.md) · `knowledge.ai.fine-tuning`
- [Local Model Inference and Hardware Execution Across CPU, GPU, and NPU](ai/local-models-and-hardware-acceleration.md) · `knowledge.ai.local-models`
- [Empirical AI Model Evaluation Harnesses and OpenTelemetry GenAI Tracing](ai/model-evaluation-and-tracing.md) · `knowledge.ai.model-evaluation`
- [Structured Prompt Engineering and Execution Integrity](ai/prompting.md) · `knowledge.ai.prompting` · partial
- [Portable AI Provider Adapters, Model Routing, and Resilient Fallback](ai/provider-adapters-routing-and-fallback.md) · `knowledge.ai.fallback`
- [Retrieval-Augmented Generation (RAG), Embeddings, Chunking, and Hybrid Search](ai/rag-and-embeddings.md) · `knowledge.ai.rag`
- [Constrained Structured Outputs and Low-Latency Token/Event Streaming](ai/structured-output-and-streaming.md) · `knowledge.ai.structured-output`
- [LLM Tool Design and Model Context Protocol (MCP 2026-07-28)](ai/tools-and-mcp.md) · `knowledge.ai.tools`

### architecture

- [CQRS, Event Sourcing, and the Transactional Outbox Pattern](architecture/cqrs-event-sourcing-and-outbox.md) · `knowledge.architecture.cqrs`
- [Domain-Driven Design (DDD), Subdomains, Bounded Contexts, and Context Mapping](architecture/ddd-and-bounded-contexts.md) · `knowledge.architecture.ddd`
- [Tactical Business Logic Patterns: Rich Domain Model vs. Transaction Script](architecture/domain-model-and-transaction-script.md) · `knowledge.architecture.domain-model`
- [Event-Driven Architecture (AsyncAPI 3.1 / CloudEvents) and the Saga Pattern](architecture/event-driven-and-sagas.md) · `knowledge.architecture.event-driven`
- [Hexagonal (Ports and Adapters) and Onion Architecture](architecture/hexagonal-and-onion.md) · `knowledge.architecture.hexagonal`
- [Microservices, Serverless Compute, and Plugin-Based (Microkernel) Architectures](architecture/microservices-serverless-and-plugins.md) · `knowledge.architecture.microservices`
- [Pragmatic Architecture: Proportionality, Monoliths, Layered, Feature-Based, and Clean Boundaries](architecture/pragmatic-architecture-and-boundaries.md) · `knowledge.architecture.layered` · partial
- [Finite State Machines (Statecharts), Data-Driven Architecture, and Data-Oriented Design](architecture/state-machines-and-data-oriented.md) · `knowledge.architecture.state-machines`
- [UI Presentation Architectures Compared: MVC, MVP, MVVM, MVI, and Flux](architecture/ui-presentation-architectures.md) · `knowledge.architecture.mvc`
- [Vertical Slice Architecture vs. Package-by-Layer Organization](architecture/vertical-slice-and-packaging.md) · `knowledge.architecture.vertical-slice`

### backend

- [HTTP Error Contracts (RFC 9457), Boundary Validation, and Cursor vs. Offset Pagination](backend/error-contracts-validation-and-pagination.md) · `knowledge.backend.pagination`
- [GraphQL (September 2026 Spec): Schema Design, DataLoader Batching, and Production Security](backend/graphql.md) · `knowledge.backend.graphql`
- [Local-First and Offline-First Backend & Sync Architecture](backend/local-first-and-offline-first.md) · `knowledge.backend.local-first`
- [Durable Background Queues and Production Webhooks (Inbound & Outbound)](backend/queues-and-webhooks.md) · `knowledge.backend.queues`
- [Realtime Transport Protocols: WebSockets (RFC 6455), Server-Sent Events (SSE), and MQTT 5.0](backend/realtime-websockets-sse-and-mqtt.md) · `knowledge.backend.websockets`
- [Backend Resilience, Safe Retries with Jitter, and Rate Limiting (GCRA / Token Bucket)](backend/resilience-retries-and-rate-limits.md) · `knowledge.backend.resilience`
- [RESTful HTTP Semantics (RFC 9110), OpenAPI 3.2 Contracts, and API Versioning](backend/rest-and-openapi.md) · `knowledge.backend.rest`
- [Action RPC (JSON-RPC / Connect / tRPC), gRPC (Protobuf), and Local IPC](backend/rpc-grpc-and-ipc.md) · `knowledge.backend.rpc`
- [Backend Topologies: Modular Services, Serverless Backends, and BaaS](backend/service-topologies-and-baas.md) · `knowledge.backend.modular-services`

### collaboration

- [Technical Conflict Resolution, Arbitration, and Human Escalation Protocols](collaboration/conflict-resolution-and-escalation.md) · `knowledge.collaboration.conflict-resolution`
- [Staged Integration Gates and Durable Session Checkpoints](collaboration/integration-and-checkpoints.md) · `knowledge.collaboration.integration`
- [Capability-Tiered Model Selection for Multi-Agent Engineering Workflows](collaboration/model-selection.md) · `knowledge.collaboration.model-selection`
- [Multi-Agent Role Delegation, Workspace Isolation, and Cross-Tool Handoff](collaboration/multi-agent-handoff-and-isolation.md) · `knowledge.collaboration.handoff` · partial
- [Task Graphs, Bounded Parallelism, and File Ownership in Multi-Agent Delivery](collaboration/task-graph-and-parallelism.md) · `knowledge.collaboration.task-graph`

### data

- [Specialist Storage Engines: Columnar (OLAP), Time-Series, Graph, and Vector Search](data/analytical-time-series-graph-and-vector.md) · `knowledge.data.columnar`
- [Caching Strategies, In-Memory Data Stores, and Key-Value Engines (Valkey 9.2 / Redis)](data/caching-in-memory-and-key-value.md) · `knowledge.data.caching`
- [Concurrency Control (OCC vs. PCC), Database Locking, and Idempotency Keys](data/concurrency-locks-and-idempotency.md) · `knowledge.data.concurrency`
- [Document Databases: Aggregate Modeling, MongoDB 9.0, and Firebase Firestore](data/document-mongodb-and-firebase.md) · `knowledge.data.document`
- [ER Modeling Notations and Diagram-as-Code: Chen, Crow's Foot, UML, Mermaid, and DBML](data/er-notations-and-schema-diagrams.md) · `knowledge.data.chen`
- [Database Indexing Strategies: B-Tree, Composite Order, Covering, Partial, GIN/GiST, and BRIN](data/indexing.md) · `knowledge.data.indexing`
- [Zero-Downtime Database Migrations (Expand-Contract) and Deterministic Seeding](data/migrations-and-seeds.md) · `knowledge.data.migrations`
- [Conceptual, Logical, and Physical Data Modeling and Data Dictionaries](data/modeling-levels-and-dictionary.md) · `knowledge.data.conceptual-model`
- [MySQL (9.7 / 8.4 LTS) and Microsoft SQL Server (2025) Engineering Guide](data/mysql-and-sql-server.md) · `knowledge.data.mysql`
- [Object Storage (S3-Compatible) and Structured Flat Files (Parquet, JSONL, CSV, SQLite)](data/object-storage-and-flat-files.md) · `knowledge.data.object-storage`
- [PostgreSQL Engineering: Storage, MVCC, Connection Pooling, Partitioning, and Extensions](data/postgres.md) · `knowledge.data.postgres`
- [Data Access Layers: Raw SQL, Query Builders, ORMs, and N+1 Query Elimination](data/query-access-and-n-plus-one.md) · `knowledge.data.orm`
- [Relational Theory, Normalization (1NF–BCNF), Controlled Denormalization, and Integrity Constraints](data/relational-normalization-and-constraints.md) · `knowledge.data.relational`
- [Data Retention Lifecycles, Archival, and Multi-Device / Multi-Store Synchronization](data/retention-and-sync.md) · `knowledge.data.retention`
- [SQLite (3.55) and Embedded Databases for Local-First, Edge, and Single-Node Apps](data/sqlite-and-embedded.md) · `knowledge.data.sqlite`
- [ACID Transactions and SQL Isolation Levels (Read Committed, Snapshot/RR, Serializable)](data/transactions-and-isolation.md) · `knowledge.data.transactions`

### design

- [Accessible Visual & Interaction Design (W3C WCAG 2.2 AA & EN 301 549)](design/accessibility.md) · `knowledge.design.accessibility`
- [Color Systems (OKLCH / CSS Color 4) and Task-First Brand Expression](design/color-and-branding.md) · `knowledge.design.color`
- [Purposeful UI Motion, Easing Curves, and Transitions (View Transitions API)](design/motion-easing-and-transitions.md) · `knowledge.design.motion`
- [Reduced Motion, Scroll-Driven Interactions (Baseline 2026), and Accessible Touch Gestures](design/reduced-motion-scroll-and-gestures.md) · `knowledge.design.reduced-motion`
- [Responsive Web Design (Container Queries) and Accessible Component Architecture](design/responsive-and-components.md) · `knowledge.design.responsive`
- [Spatial Systems, Task-Matched Density, and Modern CSS Grids / Subgrid](design/spacing-density-and-grids.md) · `knowledge.design.spacing`
- [Vector Graphics (SVG) and 2D Immediate-Mode Rendering (HTML Canvas)](design/svg-and-canvas.md) · `knowledge.design.svg`
- [Design Tokens (DTCG 2025.10) and Multi-Mode Theming (Light, Dark, System, High-Contrast)](design/tokens-and-themes.md) · `knowledge.design.tokens`
- [Typography Engineering and Visual Hierarchy](design/typography-and-hierarchy.md) · `knowledge.design.typography`
- [GPU Graphics (WebGPU / WebGL2), Interactive 3D Design, and Accessible Media Galleries](design/webgl-3d-and-gallery.md) · `knowledge.design.webgl`

### engineering

- [Abstraction Heuristics: Balancing WET, AHA, and the Rule of Three Against Premature Coupling](engineering/abstraction-heuristics-wet-aha-rule-of-three.md) · `knowledge.engineering.aha`
- [Pragmatic Clean Code: KISS, DRY, YAGNI, Complexity, and Anti-Patterns](engineering/clean-code-principles.md) · `knowledge.engineering.kiss` · partial
- [Information Hiding (Encapsulation) and Pragmatic Modern Design Patterns](engineering/encapsulation-and-design-patterns.md) · `knowledge.engineering.design-patterns`
- [Pragmatic Programming Paradigms: Procedural, OOP, Functional, and Declarative](engineering/programming-paradigms.md) · `knowledge.engineering.functional`
- [Safe Incremental Refactoring and Functional Preservation](engineering/refactoring.md) · `knowledge.engineering.refactoring` · partial
- [Pragmatic SOLID, Cohesion, Coupling, Composition, and Dependency Inversion](engineering/solid-and-modular-design.md) · `knowledge.engineering.solid` · partial

### frontend

- [Modern Angular (v21 / v22): Zoneless Signals, Signal Forms, `httpResource`, and Angular Aria](frontend/angular.md) · `knowledge.frontend.angular`
- [Web Platform Foundations: Semantic HTML, Modern CSS Architecture, and Browser Internals](frontend/html-css-and-browser-platform.md) · `knowledge.frontend.html`
- [Frontend Internationalization (i18n) and Localization (l10n): ICU, `Intl`, RTL, and Pseudo-Localization](frontend/localization.md) · `knowledge.frontend.localization`
- [Next.js (16.5 Active LTS / 15.5 Maintenance LTS): App Router, Cache Components, Security, and Portability](frontend/nextjs.md) · `knowledge.frontend.nextjs`
- [Frontend Performance (Core Web Vitals: LCP, INP, CLS) and Modern Bundling (Vite 8 / Rolldown)](frontend/performance-and-bundling.md) · `knowledge.frontend.performance`
- [Modern React (19.x & React Compiler 1.0): Purity, Actions, Server/Client Boundaries, and Effect Restraint](frontend/react.md) · `knowledge.frontend.react`
- [Web Rendering Architectures (SSG, SSR, Streaming, Islands, SPA) and Client/Server Routing](frontend/rendering-and-routing.md) · `knowledge.frontend.rendering`
- [Frontend State Taxonomy and Accessible, Resilient Forms Engineering](frontend/state-and-forms.md) · `knowledge.frontend.forms`
- [Compiler-Driven Reactivity: Vue (3.5 / 3.6 Vapor Trajectory) and Svelte (5 Runes / SvelteKit)](frontend/vue-and-svelte.md) · `knowledge.frontend.vue`

### languages

- [Modern C (C23) and C++ (C++23 / C++26): RAII, Memory-Safety Hardening, and Sanitizers](languages/c-and-cpp.md) · `knowledge.languages.c`
- [Modern C# (14 / 15) and .NET (10 LTS / 11 STS): Union Types, Async, Native AOT, and Tooling](languages/csharp.md) · `knowledge.languages.csharp`
- [Go (1.27): Pragmatic Concurrency, Explicit Error Handling, and Cloud-Native Tooling](languages/go.md) · `knowledge.languages.go`
- [JVM Languages: Java (25 LTS / 27), Kotlin (2.5), and Scala (3.9 LTS / 3.10)](languages/java-kotlin-and-scala.md) · `knowledge.languages.java`
- [Modern JavaScript (ECMAScript 2025/2026) and Node.js 26 LTS Runtime Engineering](languages/javascript.md) · `knowledge.languages.javascript`
- [Lua (5.5 / LuaJIT): Lightweight Embedded Scripting, Game Logic, and Edge Extensions](languages/lua.md) · `knowledge.languages.lua`
- [Server-Side Web Scripting Ecosystems: Modern PHP (8.6 / 8.5) and Ruby (4.0 / 3.4)](languages/php-and-ruby.md) · `knowledge.languages.php`
- [Modern Python (3.15): Static Typing, `uv`/`ruff` Tooling, Concurrency, and Safe Idioms](languages/python.md) · `knowledge.languages.python`
- [R (4.6): Statistical Computing, Reproducible Analysis (`renv`), and Production Boundaries](languages/r.md) · `knowledge.languages.r`
- [Rust (1.100 / Edition 2024): Memory Safety, Ownership, Fearless Concurrency, and Tooling](languages/rust.md) · `knowledge.languages.rust`
- [Automation & Ops Scripting: POSIX Shell / Bash and PowerShell 7.6 LTS](languages/shell-and-powershell.md) · `knowledge.languages.shell`
- [Modern SQL (ISO/IEC 9075:2023): Set-Based Idioms, Window Functions, CTEs, and Dialect Portability](languages/sql.md) · `knowledge.languages.sql`
- [Client & Cross-Platform AOT Languages: Swift (6.3) and Dart (3.14)](languages/swift-and-dart.md) · `knowledge.languages.swift`
- [TypeScript (7.0 Native / 6.0): Strict Typing, Module Resolution, and Runtime Boundaries](languages/typescript.md) · `knowledge.languages.typescript`

### operations

- [CI/CD Pipeline Architecture and Hardened GitHub Actions](operations/ci-cd-and-github-actions.md) · `knowledge.operations.ci-cd`
- [Cloud Architecture Strategy and FinOps Cost Optimization](operations/cloud-and-cost-optimization.md) · `knowledge.operations.cloud`
- [Platform Selection and Operational Primitives: AWS, GCP, Azure, and Vercel](operations/cloud-providers-aws-gcp-azure-vercel.md) · `knowledge.operations.aws`
- [Docker Engine (29.x) and Docker Compose (v5.8): Reproducible Images and Multi-Container Stacks](operations/docker-and-compose.md) · `knowledge.operations.docker`
- [Isolated Environments and Promotion Lifecycle: Development, Testing, Preview, Staging, and Production](operations/environments-and-promotion.md) · `knowledge.operations.staging`
- [Git Workflow, Conventional Commits, and Worktree Isolation](operations/git-workflow-and-worktrees.md) · `knowledge.operations.git` · partial
- [Reproducible Infrastructure as Code: Terraform (1.17) / OpenTofu (1.13) and Ansible (core 2.22)](operations/iac-terraform-and-ansible.md) · `knowledge.operations.terraform`
- [Kubernetes (1.36–1.38): Orchestration Architecture, Workload Safety, and Adoption Criteria](operations/kubernetes.md) · `knowledge.operations.kubernetes`
- [Linux Server Operations (Ubuntu 26.04 LTS / Debian 13), VPS Hardening, and Home Servers](operations/linux-vps-and-home-server.md) · `knowledge.operations.linux`
- [Production Monitoring (RED/USE, SLOs, OpenTelemetry, Prometheus 3.x) and Health Checks](operations/monitoring-and-health-checks.md) · `knowledge.operations.monitoring`
- [Edge Reverse Proxies Compared: Caddy (v2.11), Nginx (1.30), and Traefik (v3.7)](operations/reverse-proxies-caddy-nginx-traefik.md) · `knowledge.operations.caddy`
- [Safe Deployment Strategies, Automated Verification Gates, and Fast Rollback Engineering](operations/rollback-and-deployment-safety.md) · `knowledge.operations.rollback`

### platforms

- [Real-Time Audio, Digital Signal Processing (DSP), Plugin ABIs (CLAP/VST3/AU), and MIDI 1.0/2.0](platforms/audio-dsp-and-midi.md) · `knowledge.platforms.audio`
- [Browser Extensions (Manifest V3): Ephemeral Service Workers, Least-Privilege Permissions, and Cross-Browser Portability](platforms/browser-extensions.md) · `knowledge.platforms.browser-extensions`
- [Ergonomic CLI Engineering (`clig.dev`) and Reliable Workflow Automation](platforms/cli-and-automation.md) · `knowledge.platforms.cli`
- [Cross-Platform Mobile Frameworks: Flutter (3.44–3.47) and React Native (0.89)](platforms/cross-platform-mobile-flutter-and-rn.md) · `knowledge.platforms.flutter`
- [Desktop Application Engineering: Native Shells, Electron (45), and Tauri (2.13)](platforms/desktop-electron-and-tauri.md) · `knowledge.platforms.desktop`
- [Distributed Systems Fundamentals: Partial Failures, Clocks, Consensus (Raft), and Fault Validation](platforms/distributed-systems.md) · `knowledge.platforms.distributed-systems`
- [Embedded Firmware (Zephyr 4.5 / Rust Embassy), Hardware Integration, Serial/UART, and USB](platforms/embedded-hardware-serial-and-usb.md) · `knowledge.platforms.embedded`
- [Game Platform Engineering: Fixed-Timestep Loops, Godot (4.8), and Unity (6.3 LTS / 6.6)](platforms/games-godot-and-unity.md) · `knowledge.platforms.games`
- [Reusable Library Design and Idiomatic Client SDK Engineering](platforms/libraries-and-sdks.md) · `knowledge.platforms.libraries`
- [Mobile Platform Engineering: Android (API 36 / Android 16) and iOS (iOS 26/27)](platforms/mobile-android-and-ios.md) · `knowledge.platforms.mobile`

### product

- [Architecture Decision Records (MADR 4.0) and Technical RFCs](product/adr-and-rfc.md) · `knowledge.product.adr`
- [Product Discovery, Technical Feasibility Spikes, and Cost-Risk Modeling](product/discovery-feasibility-and-cost-risk.md) · `knowledge.product.discovery`
- [Product Requirements Documents (PRD) and Disciplined Scope Control](product/prd-and-scope.md) · `knowledge.product.prd`
- [Outcome-Based Product Roadmaps and Production Launch Readiness](product/roadmap-and-launch.md) · `knowledge.product.roadmap`
- [Technical SEO and Search Discoverability (Google Search Essentials 2026)](product/seo.md) · `knowledge.product.seo`
- [Actionable User Stories (INVEST) and Testable Acceptance Criteria](product/user-stories-and-acceptance.md) · `knowledge.product.user-stories`

### products

- [AI Product Interfaces: Calibrated Trust, Streaming UX, Artifacts, and Human-in-the-Loop Controls](products/ai-interface.md) · `knowledge.products.ai-interface`
- [Consumer Applications and Social Platforms: Mobile Ergonomics, Feeds, Trust & Safety](products/consumer-and-social.md) · `knowledge.products.consumer`
- [Operational Dashboards and B2B Management Workbenches](products/dashboards-and-management.md) · `knowledge.products.dashboards`
- [Developer Tools and Personal/Team Productivity Products](products/developer-tools-and-productivity.md) · `knowledge.products.developer-tools`
- [High-Trust Transactional Products: E-Commerce and Financial Applications](products/ecommerce-and-finance.md) · `knowledge.products.ecommerce`
- [Education & Learning Products (EdTech): Active Learning UX, Accessible Assessments, and Learner Privacy](products/education.md) · `knowledge.products.education`
- [Real-Time Interactive Product UX: Games Interfaces and Professional Audio Software](products/games-and-professional-audio.md) · `knowledge.products.games`
- [High-Conversion Landing Pages and Scannable Portfolios](products/landing-pages-and-portfolios.md) · `knowledge.products.landing-page`

### quality

- [Accessibility Quality Engineering: Automated Gates (`axe-core`) and Manual WCAG 2.2 AA Verification](quality/accessibility-testing.md) · `knowledge.quality.accessibility`
- [Independent Four-Pillar Code Review](quality/code-review.md) · `knowledge.quality.code-review` · partial
- [Contract Testing (Schema & Consumer-Driven) and Resilient End-to-End Testing (Playwright 1.65)](quality/contracts-and-end-to-end.md) · `knowledge.quality.contracts`
- [Test Coverage Engineering: Line vs. Branch Coverage, Diff Gates, and Mutation Testing](quality/coverage-and-mutation.md) · `knowledge.quality.coverage`
- [Systematic Scientific Debugging and Production Profiling (CPU, Heap, Off-CPU, eBPF)](quality/debugging-and-profiling.md) · `knowledge.quality.debugging`
- [Production Observability (OpenTelemetry & W3C Trace Context) and Structured Logging](quality/observability-and-logging.md) · `knowledge.quality.observability`
- [Performance & Load Testing (Grafana k6): Workload Modeling, Coordinated Omission, and SLO Gates](quality/performance-testing.md) · `knowledge.quality.performance`
- [Regression Prevention, Characterization Testing, Unit, and Integration Boundaries](quality/regression-and-characterization-testing.md) · `knowledge.quality.regression` · partial
- [Test-First and Specification-Driven Development: TDD, ATDD, BDD, and SDD](quality/tdd-bdd-atdd-and-spec-driven.md) · `knowledge.quality.tdd`
- [Technical Debt and Architectural Health Diagnosis](quality/technical-debt-diagnosis.md) · `knowledge.quality.debt` · partial

### security

- [Application Security Audit Vectors: OWASP Top 10, ASVS Alignment, and API Security](security/appsec-audit-vectors.md) · `knowledge.security.owasp-top-10` · partial
- [Authentication, Password Storage, MFA, and Digital Identity](security/authentication-and-password-storage.md) · `knowledge.security.authentication`
- [Authorization, RBAC, ABAC, Least Privilege, and Business-Rule Security](security/authorization-and-access-control.md) · `knowledge.security.authorization`
- [Backups (3-2-1-1-0), Disaster Recovery (RPO/RTO), and Incident Response (NIST SP 800-61r3)](security/backups-dr-and-incident-response.md) · `knowledge.security.backups`
- [CIS Hardening Benchmarks and Mobile Security Baselines (OWASP MASVS / MASTG v2)](security/cis-and-masvs-baselines.md) · `knowledge.security.cis`
- [Container Runtime Security and Zero-Trust Network Segmentation](security/container-and-network-hardening.md) · `knowledge.security.containers`
- [Privacy Engineering, GDPR, LGPD, Consent Ledger, and Data Deletion](security/privacy-lgpd-and-gdpr.md) · `knowledge.security.privacy`
- [Secrets Management, Cryptographic Keys, TLS 1.3, and Secure Storage](security/secrets-keys-and-tls.md) · `knowledge.security.secrets`
- [Session Management, Token Boundaries, and OAuth 2.0 / OIDC (RFC 9700)](security/sessions-and-oauth.md) · `knowledge.security.sessions`
- [Software Supply Chain Security (SLSA v1.2), SBOM (CycloneDX v1.7), and NIST SSDF](security/supply-chain-sbom-and-ssdf.md) · `knowledge.security.supply-chain`
- [Threat Modeling, Secure Design, Trust Boundaries, Safe Defaults, and Risk Management](security/threat-modeling-and-secure-design.md) · `knowledge.security.threat-modeling`
- [CORS, Input Validation, Output Encoding, CSP, and Secure File Uploads](security/web-input-output-and-cors.md) · `knowledge.security.cors`

### styles

- [Bento Modular Grids and Glassmorphism: Layout Composition, Blur Performance, and Contrast Safety](styles/bento-and-glassmorphism.md) · `knowledge.styles.bento`
- [Web Brutalism and Neo-Brutalism: Structural Honesty, Bold Contrast, and Usability Guardrails](styles/brutalism-and-neo-brutalism.md) · `knowledge.styles.brutalism`
- [Developer Tools and Industrial Visual Directions: Precision, High Density, and Tactile Clarity](styles/developer-tools-and-industrial.md) · `knowledge.styles.developer-tools`
- [Minimalism and Editorial Visual Directions: Restraint, Reading Rhythm, and Signifier Safety](styles/minimalism-and-editorial.md) · `knowledge.styles.minimalism`
- [Platform Design Languages: Apple-Inspired (HIG / Liquid Glass), Material 3 Expressive, and Fluent 2](styles/platform-design-languages.md) · `knowledge.styles.apple-inspired`
- [Expressive Visual Directions: Retro, Futuristic, and Experimental Web Design](styles/retro-futuristic-and-experimental.md) · `knowledge.styles.retro`
- [Modern SaaS and Corporate Enterprise Visual Directions: Clarity, Trust, and Brand Differentiation](styles/saas-and-corporate.md) · `knowledge.styles.saas`

### ux

- [Cognitive Load Management and Progressive Disclosure](ux/cognitive-load-and-progressive-disclosure.md) · `knowledge.ux.cognitive-load`
- [Gestalt Principles of Perceptual Organization in Interface Design](ux/gestalt.md) · `knowledge.ux.gestalt`
- [Usability Engineering (ISO 9241-11), Nielsen's 10 Heuristics, and Error Prevention](ux/heuristics-usability-and-error-prevention.md) · `knowledge.ux.nielsen`
- [Information Architecture (IA): Taxonomy, Navigation Systems, Labeling, and Findability](ux/information-architecture.md) · `knowledge.ux.information-architecture`
- [Empirical Interaction Laws: Fitts's Law, Hick-Hyman Law, and Jakob's Law](ux/interaction-laws-fitts-hick-jakob.md) · `knowledge.ux.fitts`
- [Mental Models, Evidence-Based Personas (JTBD), and End-to-End User Journeys](ux/mental-models-personas-and-journeys.md) · `knowledge.ux.mental-models`
- [Actionable UI Microcopy and Avoiding Deceptive Design Patterns (Dark Patterns)](ux/microcopy-and-deceptive-patterns.md) · `knowledge.ux.microcopy`
