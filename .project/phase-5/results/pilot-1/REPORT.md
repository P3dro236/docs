# Phase 5 · Pilot report · Blocked

**No participant run has been made, so there is no result for or against the library.** Executed 0 of 9. [results.csv](results.csv) holds only its header. The runner, checks and grading rules are ready. What is missing is a machine where Claude Code is signed in.

## Why it stopped

The coordinator ran in a Claude Code cloud container. Each way to start a participant was tested:

| Way | Observation | Verdict |
|---|---|---|
| `claude -p` as a separate process | "Claude Code isn't signed in inside this container" | Not available |
| Built-in subagent | A probe reported that it had received the full experiment brief, including arms and scenario descriptions. It ran as root, could read `CASES.md` and could reach raw.githubusercontent.com | Contaminated |
| Custom subagent limited to sandbox tools | The definition was not loaded by the running session, in three tries | Not available |
| The operator's computer | Linked to the thread but not connected | Not available at this time |

A new cloud session was not tried. It would have built-in tools and network access to GitHub hosts, where the answers are public, so the protocol's conditions could not be enforced.

## What is ready

- [run.py](harness/run.py) prepares each run with the published `bench.py`, starts a new CLI process in an empty directory, enforces 900 seconds and 40 tool calls, records telemetry, grades blind and exports evidence.
- [server.py](harness/server.py) provides the only four tools a participant gets. They act inside one container per run.
- [checks.py](harness/checks.py) grades the outputs. All 14 [calibration cases](calibration.json) behaved as expected, both correct and deliberately wrong ones.
- [mock_model.py](harness/mock_model.py) replaces the model with a script to test the harness.

## Isolation evidence

| Check | Result |
|---|---|
| Sentinel file outside the workspace, network, writes to the library or system, root user | All denied |
| Tools reported by a participant session | Exactly the four sandbox tools |
| Requests captured by the scripted model over nine runs | Fixed system prompt, generated task and generic environment data. No match for the repository owner, phase name, answer file name, host checkout path or operator |
| Library files present | 380 in arm C, equal to the pinned commit without dot directories |

The runner repeats the tool, server, model, skill and plugin check in every run and invalidates the trio on any difference.

## Harness tests with the scripted model

These are not experimental results and were not added to `results.csv`.

| Situation | Outcome |
|---|---|
| Nine pilot runs in schedule order | Completed, graded and accepted by `bench.py check` |
| Participant that never stops | Stopped after 40 calls and recorded as timeout |
| Provider unreachable | Trio invalid, no grade |
| Run out of order, non-pilot case, rubric edited after the lock, API key present | Refused |

## The eight requested items

1. **Individual results:** none.
2. **A, B and C compared:** not possible.
3. **Cost and context:** not measured. The three files that arm B must read first total 12,228 bytes. No token estimate is made.
4. **Method problems:** [method review](METHOD-REVIEW.md).
5. **Environment limits:** the table above. The harness was tested on Linux only, with Claude Code 2.1.354. macOS and Windows with Docker Desktop are untested. Elapsed time includes CLI startup in every arm.
6. **Isolation evidence:** above.
7. **Next 81 runs:** do not start. First run the pilot, then decide items 1 to 4 of the method review. A change to the common brief needs a new series.
8. **Commit for audit:** the commit that contains this file, given in the project thread. Benchmark `1f92e60a10dbeb647df9e090862c02d3fdf9c9cd`, library `64553f904dc38c00c2c98e0bcc6802e2bd6fe625`.

## How to run the pilot

Needs Docker, Git, Python 3.11+ and a signed-in Claude Code CLI. It uses the plan's normal quota. It refuses to start with an API key, without a subscription sign-in, or when `ANTHROPIC_BASE_URL` is set. Run from this folder:

```bash
python3 harness/selftest.py          # scripted model, no quota used
python3 harness/run.py preflight     # then commit series.json and calibration.json
python3 harness/run.py trio S02-R1   # commit and push
python3 harness/run.py trio S08-R1   # commit and push
python3 harness/run.py trio S09-R1   # commit and push, then stop for the audit
```

The model is `claude-opus-5-6` with high effort, set in `run.py`. Change either only before the first run, then repeat preflight. Next unused run: `S02-R1-A`.
