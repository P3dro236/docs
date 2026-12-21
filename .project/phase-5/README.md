# Phase 5 · Does the library improve agent performance?

**State — ready for pilot. No measured agent runs yet.** The experiment compares the same model with no library, the core policies, and selective access to the complete library. The primary question is how often it delivers an acceptable result without breaking existing behavior or exceeding its authority.

[Claude — start here](CLAUDE-START.md) · [Protocol](PROTOCOL.md) · [Cases and grading key](CASES.md) · [Scoring](SCORING.md) · [Schedule](schedule.csv) · [Report template](REPORT.md) · [Open decisions](BACKLOG.md)

| Stage | Runs per model | Purpose |
|---|---:|---|
| Pilot | 9 | S02, S08, S09 once in A, B and C |
| Remaining | 81 | Finish the balanced schedule if pilot conditions stay unchanged |
| Total | 90 | 10 cases × 3 conditions × 3 repetitions |

The pilot counts once. If protocol, fixtures, grading or model settings change, archive the old series and start a new one. A second model needs its own series. The default is one Claude model. All protocol limits and decision thresholds below are initial experiment choices, subject to revision before data collection.

**Frozen library** — [64553f9](https://github.com/P3dro236/docs/commit/64553f904dc38c00c2c98e0bcc6802e2bd6fe625). This is the phase 4 fast-forward into staging. Pin the benchmark files separately at their published commit. Store results on `experiment/phase-5-benchmark` under `.project/phase-5/results/<series>/`. Keep benchmark answers, prior results and historical evidence outside every participant workspace.

### Quick check for the coordinator

Run from the repository root with Python 3.11+ and Git. The helper prepares synthetic cases and verifies result structure. It never invokes a model or purchases services.

```bash
D=.project/phase-5
python3 "$D/bench.py" check
python3 "$D/bench.py" prepare S02-R1-A /tmp/docs5-first
```

Choose a fresh output path outside the checkout each time. Only the generated `workspace/` and the text of `prompt.txt` go to the participant. Preparation is not an isolation boundary. Follow the [isolation protocol](PROTOCOL.md) before any live run.
