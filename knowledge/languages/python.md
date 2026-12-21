---
id: knowledge.languages.python
title: "Modern Python (3.15): Static Typing, `uv`/`ruff` Tooling, Concurrency, and Safe Idioms"
kind: knowledge
domain: languages
status: active
version: 0.1.0
aliases: [python, python-3-15, uv, ruff, pydantic, mypy, pyright, asyncio]
covers: [knowledge.languages.python]
tags: [languages, python, typing, ai, data, backend]
depends_on: [core.quality-policy, core.security-policy]
related: [knowledge.ai.model-evaluation, knowledge.data.object-storage, knowledge.backend.validation]
sources: ["https://www.python.org/downloads/latest/python3.15/", "https://docs.astral.sh/uv/", "https://docs.astral.sh/ruff/"]
updated: 2026-12-21
---

# Modern Python (3.15): Static Typing, `uv`/`ruff` Tooling, Concurrency, and Safe Idioms

## Problem, Applicability, and Counterexamples

Delivers high-leverage engineering for AI/ML orchestration, data engineering, automation, and web backends while avoiding Python's classic production pitfalls: broken dependency environments, untyped runtime `AttributeError` surprises, blocking `asyncio` event loops, and unsafe `pickle` deserialization.

**When to use**: AI/ML/eval pipelines, data processing & ETL (DuckDB/Polars/Pandas), scripting/automation, scientific computing, and rapid backend APIs (FastAPI / Django).

**When to avoid / Counterexamples**:
- Hard real-time low-latency systems, mobile/desktop GUI native distribution (large runtime bundling), or ultra-high-throughput CPU-bound proxies where [Go](./go.md) or [Rust](./rust.md) use 10x less RAM and zero interpreter overhead.

## Mechanism and Worked Example

### Python 3.15 Baseline, Typing, Modern Tooling, and Concurrency
**Verified baseline (Dec 2026)**: **Python 3.15.3** (released December 8, 2026; 3.15.0 Oct 9, 2026):
- **Key 3.15 capabilities**: **PEP 810** explicit lazy imports (faster CLI/service startup), **PEP 814** immutable `frozendict` built-in, **PEP 661** `sentinel` values, **PEP 686** UTF-8 as default text encoding everywhere (eliminates Windows `cp1252` encoding crashes!), **PEP 799** built-in **Tachyon** high-frequency statistical sampling profiler, **PEP 728/747/800** typing upgrades (`TypedDict` extra items, `TypeForm`, disjoint bases), stable ABI for **free-threaded (no-GIL)** C extensions (PEP 803/820/793), and improved experimental JIT.
- **Target version strategy**: Pin `requires-python >= 3.12` (or `3.13`–`3.15` for new greenfield services; verify C-extension wheel availability on PyPI before bumping to 3.15 free-threaded builds!).

#### Modern Tooling Standard (Replacing Legacy `pip`/`virtualenv`/`flake8`/`black`)
- **Environment & lockfiles**: **`uv`** (`pyproject.toml` + committed `uv.lock` + `uv sync --frozen` in CI/Docker) delivers deterministic, cross-platform, 10x–100x faster dependency resolution and Python version management.
- **Linting & formatting**: **`ruff check`** + **`ruff format`** replaces Flake8, Black, isort, and pyupgrade in one Rust-native tool (< 100 ms!).
- **Static type checking**: Enforce strict **`pyright`** (or `mypy --strict` / `ty`) on all production modules; validate external JSON/env inputs at runtime using **Pydantic v2** (never trust Python type hints at runtime—Python ignores annotations during execution!).

#### Concurrency & Security Invariants
- **`asyncio` vs. Threads vs. Processes**:
  - I/O-bound HTTP/DB services: `asyncio` (`httpx`, `asyncpg`, `FastAPI`)—**never call blocking `requests.get`, `time.sleep`, or heavy CPU work directly inside an `async def` coroutine** (freezes the entire event loop; offload blocking calls with `asyncio.to_thread()` or `ProcessPoolExecutor`!).
  - CPU-bound parallelism: Use C/Rust-backed vectorized libraries (Polars, NumPy, DuckDB), `ProcessPoolExecutor`, or explicitly tested free-threaded Python 3.14/3.15 builds.
- **Security traps**: Never call `pickle.loads()` or `yaml.load()` (always use `yaml.safe_load()` and JSON/SafeTensors); never pass `shell=True` to `subprocess.run()` with untrusted input; never use mutable default arguments (`def f(items=[]):` -> use `items: list[str] | None = None`).

**Worked Example (unexecuted typed Python 3.15 service module with `dataclass(slots=True, frozen=True)` & `frozendict`):**

```python
# Unexecuted example — Python 3.15 idioms: immutable slots dataclass, frozendict, safe subprocess
from dataclasses import dataclass
from typing import Final

DEFAULT_LIMITS: Final[frozendict[str, int]] = frozendict({"max_rows": 100, "timeout_s": 5})

@dataclass(frozen=True, slots=True)
class InvoiceRequest:
    tenant_id: str
    amount_cents: int
    currency: str

    def __post_init__(self) -> None:
        if self.amount_cents < 0 or len(self.currency) != 3:
            raise ValueError("Invalid invoice request invariants")
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Very low with `pyproject.toml` + `uv` + `ruff` + `pyright` + `pytest`; watch native C-wheel compatibility during the first 3–6 months after a new `3.x.0` October release.
- **Performance & scalability**: Memory footprint per worker (~50–150 MB) is higher than Go/Rust; scale web APIs via multi-worker `uvicorn`/`gunicorn` containers and profile hot spots directly with Python 3.15's built-in **Tachyon** sampling profiler (`profiling.sampling`).
- **Testing strategy**: `pytest` + `pytest-asyncio` + `hypothesis` (property-based testing for parsers/math) + `ruff check` + `pyright` in CI.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Unpinned `requirements.txt` without a lockfile; mutable default arguments (`def add(x, buf=[]):`); calling blocking `requests` inside `async def` FastAPI routes; `except Exception: pass` swallowing bugs silently; `pickle.load` / `torch.load(weights_only=False)` / `yaml.load` RCE vulnerabilities; ignoring `ruff` and static type checks so typos only explode in production.
- **Multi-agent guidance**: Standardize every new Python repo on `pyproject.toml` + `uv.lock` + `ruff` + `pyright` + `pytest`, and reject any diff introducing `pickle`, `eval`, `yaml.load`, or `shell=True`.
- **Compatible approaches**: Pair with [Model Evaluation and Tracing](../ai/model-evaluation-and-tracing.md), [Object Storage and Flat Files](../data/object-storage-and-flat-files.md), and [Rust](./rust.md) (via PyO3/Maturin for native extensions).

## Simpler Alternatives and Migration Path

- **Minimal default**: Python 3.13–3.15 + `uv` + `ruff` + `pyright` + `pytest` + Pydantic v2 at I/O boundaries.
- **Migration path**: Legacy `requirements.txt`/untyped scripts -> `pyproject.toml` + `uv.lock` -> `ruff` auto-fix -> incremental `pyright` strictness per module -> offload proven CPU hotspots to Rust (`PyO3`) or Go services.
- **Validation checklist**:
  - [ ] `pyproject.toml` and committed lockfile (`uv.lock`) used with frozen CI installs.
  - [ ] `ruff check`, `ruff format --check`, and `pyright`/`mypy` pass with zero errors.
  - [ ] External payloads validated via Pydantic/explicit parsers; zero `pickle`/`yaml.load`/`shell=True`.
  - [ ] Async routes contain zero blocking synchronous network/disk calls.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.python.org/downloads/latest/python3.15/ | Python Software Foundation | Python 3.15.3 Release Notes (Dec 8, 2026; 3.15.0 Oct 9, 2026) | 2026-12-21 | PEP 810 lazy imports, PEP 814 frozendict, PEP 686 default UTF-8, PEP 799 Tachyon profiler, free-threaded C API, and typing PEPs |
| https://docs.astral.sh/uv/ | Astral | uv Package & Project Manager Documentation (current) | 2026-12-21 | Deterministic uv.lock, pyproject.toml workflows, and fast frozen CI installs |
| https://docs.astral.sh/ruff/ | Astral | Ruff Linter & Formatter Documentation (current) | 2026-12-21 | Unified linting, formatting, and security rule enforcement for Python |
