# Phase 5 · v2

Repaired method after the independent audit rejected [pilot-1](../results/pilot-1/). **Nothing here has been run with a real model.**

| Start with | For |
|---|---|
| [REPORT.md](REPORT.md) | What changed, tests, limits, consumption |
| [Findings](../audits/pilot-1-remediation.md) | F5-001 to F5-009 and how each was handled |
| [PROTOCOL.md](PROTOCOL.md) | The proposed 36 runs |
| [METRICS.md](METRICS.md) and [GRADING.md](GRADING.md) | What is measured and judged |
| [regrade-pilot-1/](regrade-pilot-1/INSTRUCTIONS.md) | Nine corrected packets for two independent graders |

## Check it

Needs Python 3.11 or later, Git and the full history of this branch. Tests marked * also need Docker, and ** the Claude Code CLI, which talks only to a scripted local stand-in.

```
cd .project/phase-5/v2/harness
python3 audit.py                 # exit code 0 only if everything holds
python3 audit.py --docker        # * also repeats calibration
cd tests
python3 -m unittest test_history test_evidence
python3 -m unittest test_server    # *
python3 -m unittest test_pipeline  # **  P5_ALL=1 runs all 14 blocks
```

## Harness

| File | Role |
|---|---|
| `common.py` | Configuration, schedule, prompts, lock |
| `server.py` | Participant tools, raw and delivered output, sandbox probe |
| `run.py` | Runs and measures. Never grades |
| `checks.py`, `grade.py` | Automated outcomes in containers |
| `shellread.py`, `evidence.py` | Read commands, build the reference ledger and the packet |
| `packets.py`, `adjudicate.py` | Blinded packets, two graders, arbiter |
| `analyze.py` | Paired analysis and its power |
| `audit.py` | Strict audit |
| `legacy.py` | Reads pilot-1. Never writes |
| `mock_model.py` | Scripted stand-in for tests |

`lock.json` holds the hash of every component above, the scenarios, prompts, schedule and library contents. `python3 common.py` creates it and refuses once a series exists.
