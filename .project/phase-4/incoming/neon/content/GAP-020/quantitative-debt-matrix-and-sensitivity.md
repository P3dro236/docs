<!-- Additive fragment for GAP-020 (A150: knowledge/quality/technical-debt-diagnosis.md) -->
<!-- Target heading: ### Foundational Debt Models and Churn-Weighted Hotspot Prioritization -->

#### Quantitative Technical-Debt Prioritization Matrix (Units and Incident-Rate Sensitivity)

- **Realistic constraint**: A 6-engineer team has a fixed `40 eng-hours` refactoring budget for the upcoming quarter and must choose between paying down two verified structural debts—without relying on raw static-analysis issue counts that ignore how often code actually changes or breaks.
- **Two viable choices (starting with the simplest adequate option)**:
  1. **Explicit-unit expected quarterly interest & payback model (simplest adequate option)**: Estimate each candidate debt's **Quarterly Interest (`eng-hours / quarter`)** from measurable Git change frequency (`PRs / quarter`), observed drag per change (`extra eng-hours / PR`), and incident cost (`incidents / quarter × mean recovery + fix eng-hours / incident`), divided into **Remediation Cost (`eng-hours`)** to obtain **Payback Period (`quarters`)**, paired with a **sensitivity sweep** (`0.5x`, `1.0x`, `2.0x`) on uncertain incident rates. Grounded in behavioral hotspot findings (Adam Tornhill, *Your Code as a Crime Scene*, 2nd ed., 2024; Borg, Tornhill & Mones, `arXiv:2304.11636`, 2023—showing 2–4% of code attracts 20–70% of development activity, and marginal owners spend 45% longer on small tasks and 93% longer on large tasks in unhealthy code).
  2. **Static-only SQALE debt ratio ranking**: Ranks files purely by SonarQube static remediation minutes without weighting by Git churn or production incident rate.
- **Failure that changes the answer**:
  - **Static-only ranking wastes budget on dormant code**: A sprawling legacy CSV exporter with 200 static warnings touched once per year (`0.25 PRs/quarter`) carries near-zero interest; rewriting it burns an entire quarter while a frequently edited billing calculator continues causing weekly regressions.
  - **Uncertain incident rates invert close rankings**: When a low-churn module has a small sample of severe incidents (e.g., `0` or `1` outage in the last 6 months), point estimates of `incidents/quarter` have wide variance; without sensitivity bounds, a single noisy incident can mis-rank a speculative rewrite ahead of a high-churn hotspot.
- **Cost of changing course**:
  - Computing the matrix from `git log` churn and existing incident tickets takes ~1–2 hours; if sensitivity analysis shows rankings flip across plausible incident-rate bounds, deferring a large rewrite by 30 days to instrument exact drag/incident counts costs almost nothing compared to executing the wrong 80-hour refactor.

#### Worked Comparison of Two Debts (Explicit Units)

Formula (all terms carry explicit units):
- $	ext{Change Drag} = (	ext{PRs / quarter}) 	imes (	ext{extra eng-hours / PR})$
- $	ext{Incident Drag} = (	ext{incidents / quarter}) 	imes (	ext{mean eng-hours / incident})$
- $	ext{Quarterly Interest} = 	ext{Change Drag} + 	ext{Incident Drag}\;(	ext{eng-hours / quarter})$
- $	ext{Payback Period} = \dfrac{	ext{Remediation Cost (eng-hours)}}{	ext{Quarterly Interest (eng-hours / quarter)}}\;(	ext{quarters})$

| Candidate Debt | Change Freq (`PRs/qtr`) | Extra Drag (`h/PR`) | Baseline Incident Rate (`inc/qtr`) | Mean Incident Cost (`h/inc`) | Quarterly Interest (`h/qtr`) | Remediation Cost (`eng-h`) | Baseline Payback (`quarters`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Debt A — Billing Tax & Discount Module** (coupled to Express routes + duplicated rounding) | `24` | `1.5` | `2.0` | `6.0` | `36.0 + 12.0 = 48.0 h/qtr` | `32 eng-h` | **`0.67 qtr`** (~2 months) |
| **Debt B — Legacy Reporting CSV Exporter** (high static SQALE debt, rarely edited, occasional OOM) | `2` | `2.0` | `1.0` | `16.0` | `4.0 + 16.0 = 20.0 h/qtr` | `40 eng-h` | **`2.00 qtr`** (~6 months) |

#### Sensitivity Analysis Under Uncertain Incident Rates

Because historical incident counts are sparse, sweep each debt's incident rate across `0.5x` (optimistic), `1.0x` (baseline), and `2.0x` (pessimistic) while holding measured Git change frequency constant:

| Scenario | Debt A Interest / Payback | Debt B Interest / Payback | Priority Decision |
|---|---|---|---|
| **Optimistic (`0.5x` incidents)** | `36 + 6 = 42 h/qtr` -> **`0.76 qtr`** | `4 + 8 = 12 h/qtr` -> **`3.33 qtr`** | **Prioritize Debt A** (robust; driven primarily by high Git churn) |
| **Baseline (`1.0x` incidents)** | `36 + 12 = 48 h/qtr` -> **`0.67 qtr`** | `4 + 16 = 20 h/qtr` -> **`2.00 qtr`** | **Prioritize Debt A** (fits `40 eng-h` budget; 3x faster payback) |
| **Asymmetric Stress (`0.5x` Debt A vs. `2.5x` Debt B OOM spikes)** | `42 h/qtr` -> **`0.76 qtr`** | `4 + 40 = 44 h/qtr` -> **`0.91 qtr`** | **Debt A still wins on payback** (`0.76 < 0.91`), **unless** Debt B crosses a hard SLA/reliability ceiling—at which point apply a targeted streaming-memory cap (`8 eng-h`) to Debt B rather than a full `40 eng-h` rewrite |

- **Observable acceptance test**: Export 180 days of `git log` PR counts and incident postmortem hours for the top 5 candidate modules into a spreadsheet/script implementing the exact unit formulas above plus the `0.5x / 1.0x / 2.0x` incident-rate sweep. Assert: (1) every numeric column displays explicit units (`PRs/qtr`, `eng-h`, `h/qtr`, `quarters`); (2) any candidate whose rank flips between `0.5x` and `2.0x` is flagged `collect_telemetry_or_mitigate_symptom` rather than auto-approved for a multi-week rewrite; and (3) a dormant file with `0–1 PRs/qtr` and `0` incidents never outranks an active hotspot solely due to static linter count.
