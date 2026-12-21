# Phase 5 v2 · Report for the independent audit

**The repaired method is ready for audit. No real model ran, and no v2 result exists.** The nine corrected packets still need two independent graders.

Base: `2e3bdcc6ccf696faff67f222b8cb8fd3548f114d`. The SHA to audit is the head of `experiment/phase-5-v2` and is given in the delivery message, because a file cannot contain its own commit.

## 1. Files

Only additions. `git diff --stat 2e3bdcc` shows every one, and `audit.py` fails on a change anywhere else.

| Path | Content |
|---|---|
| `.project/phase-5/audits/pilot-1-remediation.md` | Findings F5-001 to F5-009, original and suggested scores |
| `v2/PROTOCOL.md`, `METRICS.md`, `GRADING.md` | Proposed experiment, fixed in advance |
| `v2/config.json`, `schedule.csv`, `lock.json` | Conditions, order, hashes |
| `v2/harness/` | Harness v2 and its tests |
| `v2/scenarios/` | 12 tasks and 2 disposable ones, with checks, reference solutions and wrong deliveries |
| `v2/regrade-pilot-1/` | Nine corrected packets, original rubric, form, instructions |

## 2. v1 and v2

| Topic | v1 | v2 |
|---|---|---|
| Calls shown to graders (B and C) | 14 of 26 | 26 of 26, with only reference text withheld |
| Packet names | Same folder as the run | Random, key hash published, key outside the repository |
| Output given to the participant | Raw output only, shortening not recorded | Raw and delivered, with exact amounts cut |
| Failures inside a compound command | Not recorded | Recorded per command |
| Library reads after `cd` or by wildcard | Missed | Resolved, and checked against the output |
| Usage | Totals | Totals and each model response, without its text |
| Agent, telemetry and infrastructure problems | Mixed | Three separate fields |
| Isolation evidence | One probe before the series | A probe and container settings per run |
| Frozen by hash | Four files | Every component, scenario, prompt and arm content |
| Audit | Reported problems | Fails with exit code 1, also when a check cannot run |
| Grading | One session of the same model | Automated outcome, two independent graders, arbiter |
| Common prompt | Told every arm to verify and to stop and ask | Environment limits only |
| Tasks | Small, all solved by all arms | Twelve different ones, difficulty not measured |
| Outcome | Weighted points, 85 to pass | Four conditions that must all hold |
| Decision | Three more of 30 | Exact paired test, otherwise inconclusive |

## 3. Tests

All local, in Docker on Linux, with a scripted stand-in where a model would answer.

| Test | Result |
|---|---|
| `test_history`: nine recorded runs, the four wrongful deductions, S09-B and S09-C, no leaks | 15 of 15 passed |
| `test_evidence`: false evidence, missing reads, mixed commands, shortened and contradictory output, forms, analysis | 22 of 22 passed |
| `test_server`: recording, limits and isolation in a real container | 6 of 6 passed |
| `test_pipeline`: whole pipeline, 24 kinds of tampering, real run refused, faults kept apart | 13 of 13 passed |
| Same pipeline with all 14 blocks (42 scripted runs) | Passed |
| Calibration: 14 untouched projects, 14 solutions, 34 wrong deliveries | 62 of 62 as declared |
| `audit.py --docker --key` | Exit code 0 |

**What the tests found in our own work.** T08 asked to update "this library", which in B and C contradicted "do not modify the library". The text was changed before the lock. One calibration item also accepted a cache that was never used, and was corrected.

## 4. Limits that remain

- **Difficulty is unknown.** No model has tried these tasks. They may be too easy or too hard. Measuring this with arm A first would bias the choice, so it is an accepted risk.
- **Twelve pairs detect only very large effects.** An inconclusive result is the most likely one.
- **Blinding is partial.** Reads of reference files stay visible, and wording can hint at the arm. Graders record a guess so the leak can be measured.
- **The new packets repair the display, not the old records.** Intermediate failures of pilot-1 were never recorded, and packets say so.
- **Reading commands is an approximation.** File names built by variables or programs may not resolve. Those calls are listed as unresolved, and the output is checked as well.
- **`observations` are hints.** A program that prints a false test summary counts as "something that could run tests was started". Graders must read the call.
- **Requests of real sessions are not captured.** The CLI adds a short text of its own, equal in all arms, which includes the path of an empty folder on the host.
- **Not run on Windows.** The pilot computer uses Windows. C01 and C02 exist to find such problems first.
- **One author.** Claude wrote the scenarios, checks and solutions, and also takes part as the participant model. The audit should look for tasks that favor the library's advice.
- **The auditor's full text was not available.** Only the finding titles and suggested scores were.
- Delivered code shares a process with its checks. A random value protects the result line, but code written to cheat could still interfere. Graders see the full change.

## 5. Proposed protocol in short

36 runs: 12 tasks, arms A, B and C, one run each, plus 6 disposable runs first. Primary outcome: approved or not. Main comparison: C against A with an exact paired test. A run is repeated only for infrastructure faults, always all three arms. Details in [PROTOCOL.md](PROTOCOL.md).

## 6. Consumption estimate

Pilot averages per run: 6.6k (A), 23.8k (B) and 44.7k (C) input tokens, 1.4k output tokens and 16 seconds. **The factor for longer tasks, 5 to 15, is an assumption and was not measured.**

| 36 runs | If as small as the pilot | With factor 5 to 15 |
|---|---:|---:|
| Input tokens, mostly cache reads | 0.9 million | 4.5 to 13.5 million |
| Output tokens | 52 thousand | 0.26 to 0.78 million |
| Time | 10 minutes | 50 minutes to 2.5 hours |
| List price, not charged on a subscription | USD 4 | USD 19 to 57 |

- The hard ceiling is 18 hours, if every run reached its limit of 30 minutes.
- The pilot, its grading included, moved the five-hour subscription window from about 8% to about 11%. At the assumed factor the 36 runs would need roughly 60% to 180% of one window. **Plan at least two windows.**
- Grading adds two sets of 36 packets, whose size depends on the runs.

After C01 and C02, replace this estimate with measured numbers.

## 7. For the auditor

1. Run the commands in [README.md](README.md).
2. Compare the packets with `results/pilot-1/*/tools.jsonl`.
3. Look at the scenarios for bias, wrong checks and ambiguous tasks, T04 first.
4. Challenge the lock, the audit and the analysis plan.
5. To release the pilot, name the commit and the hash of `lock.json`. Only then is `approval.json` written.

**Stopped here, as ordered.** The v2 pilot, the 81 old runs, the library, staging and main were not touched.
