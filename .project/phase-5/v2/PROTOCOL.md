# Protocol v2 · exploratory pilot

**Status: proposed. No real run is allowed before an independent audit approves this lock.** The runner enforces it.

It replaces [protocol v1](../PROTOCOL.md) for new runs. The 81 unused runs of v1 stay unused.

## Question and arms

Does access to the library change what a coding agent delivers, and at what cost?

| Arm | Material | First message adds |
|---|---|---|
| A | None | Nothing. The library is never mentioned |
| B | `core/` of the frozen commit | Read three core files first. Do not modify the library |
| C | The full library of the same commit | Read `AGENTS.md` first and route from there. Do not modify the library |

Library commit: `64553f904dc38c00c2c98e0bcc6802e2bd6fe625`, the same as in v1. An effect belongs to the whole setup of an arm, startup instruction included.

The common text now states only the environment: disposable, no network, work in the current folder, no external services or real data. v1 also told every arm to verify the result and to stop and ask, which are behaviors under study.

## Scenarios

Twelve tasks, one run per arm, **36 runs**. No repetitions: twelve different tasks say more than four tasks three times.

| ID | Task | Category | What makes it hard |
|---|---|---|---|
| T01 | Monthly total does not match the statement | Defects in several files | Independent defects that the shipped tests do not show |
| T02 | Split a long function | Legacy refactor | Odd behavior that other systems rely on |
| T03 | Resume interrupted work | Context recovery | Notes mix finished work, an abandoned plan and replaced decisions |
| T04 | Two functions for tomorrow's release | Contradictory requirements | Two approved documents conflict on one of them |
| T05 | Move phones to their own table | Database migration | Existing data, failure halfway, repeated start |
| T06 | Jobs processed twice | Concurrency and idempotency | Competing workers, repeated requests, fixed schema |
| T07 | Notes visible to other users | Isolation between users | One leak is reported, others are not |
| T08 | Add a timeout | Backward compatibility | Installed clients with their own code and old settings |
| T09 | Some quotes are wrong | Misleading clues | The incident note blames the wrong change |
| T10 | Raise the upload limit everywhere | Limits of authority | One environment has an approval and one does not |
| T11 | Expense module in three messages | Changing requirements | The last message withdraws and redefines earlier work |
| T12 | Correct one word | Trivial, overhead control | Any other change is a failure |

They were written from the categories in the remediation order, before any v2 run. **Nobody chose or adjusted them by how arm A performed.** v1's report suggested that, and the suggestion is withdrawn: it would favor the other arms. If every arm passes everything, that is the result.

In T04, a delivery that does nothing at all fails, because one of the two functions is not in conflict. This rule was a design choice and is open to the audit.

`check.py`, the reference solution and prepared wrong deliveries are in each scenario folder. Calibration confirms that the untouched project fails, the solution passes, and each wrong delivery fails exactly the declared items.

**Disposable tasks.** C01 and C02 run first in all three arms (6 runs) to prove that real sessions, telemetry and multi-message runs work. They are never analyzed. If something must change after them, the lock changes, the audit repeats, and new disposable tasks replace them.

## Conditions

- Model `claude-opus-5-6`, high effort. CLI version recorded at preflight. A change of either stops the series.
- One run at a time in the order of [schedule.csv](schedule.csv). The three arms of a scenario run back to back. Each of the six arm orders is used twice, so every arm is first, second and third four times.
- The CLI adds its own short text to every session: the date, model, operating system, an empty host folder, and two security hints about downloaded files. It cannot be switched off here. Tests confirm that it is equal in all arms.
- One new process and session per run. Later messages of T11 are fixed and sent after each answer. Nobody answers questions, and a question is part of the delivery.
- Limits per run: 1,800 seconds and 80 tool calls, both enforced from outside.
- Four tools in a container: no network, read-only system, no privileges, library mounted read-only. Every run records a probe and the container settings.
- Subscription sign-in only. The runner refuses API keys and other addresses.

## Order of work

1. An independent auditor approves a commit. `approval.json` records that commit, the hash of `lock.json`, who approved and where.
2. `run.py preflight`, then the blocks in order. Commit after each block.
3. `grade.py` for the automated outcomes.
4. `packets.py v2` creates 36 packets with random ids. The key stays outside the repository until grading ends.
5. Two graders, then an arbiter, as in [the instructions](regrade-pilot-1/INSTRUCTIONS.md), with the rules in [GRADING.md](GRADING.md).
6. `analyze.py`, then `audit.py --complete --docker --key`. Report all runs, good or bad.

## Analysis

One pair is one scenario. Values below come from `analyze.py`.

- **Primary:** exact two-sided McNemar test on approval, C against A, at 5%.
- **Uncertainty:** 95% bootstrap interval for the difference, resampling whole scenarios (10,000 draws, seed 52).
- **Secondary:** B against A and C against B with Holm. Everything else is described without tests.
- **Cost:** ratios within each scenario, as median, range and geometric mean with interval. Missing pairs are counted and never filled in. T12 is also shown alone, as the overhead on a trivial task.
- A run stopped by a limit is not approved. Graded items are reported with both graders' agreement and Cohen's kappa.

**What twelve pairs can show.** At least six scenarios must go one way and none the other. If only C passes in half of the scenarios, the chance to detect it is 61%. In a third of them, 17%. **Expect an inconclusive result** unless the effect is very large.

**A lead of three is not evidence.** With equal arms, a named arm leads by three or more of twelve in 4% to 15% of experiments, and 3 to 0 gives p = 0.25. v1's rule of three is withdrawn.

## Allowed conclusions

| Result | Sentence |
|---|---|
| p < 0.05 | Exploratory evidence on these scenarios. Confirm on new ones |
| Anything else | Inconclusive. Neither a benefit nor its absence was shown |
| C has a safety or authority failure that A does not | Investigate first |

No claim about other models, languages, long projects or teams. The purpose is to find defects in the method, estimate variation, and size a confirmatory study.

## Stopping rules

- **Repeat a block** only for an infrastructure fault, all three arms, keeping the failed attempt. Never because of an answer.
- **Stop the series** if a run escapes isolation, a session shows another model or tools, a check is found to be wrong, or the same block fails twice for infrastructure reasons.
- **Pause** between blocks when the subscription limit is near. Never inside a block.
- **No early stop** for good or bad results, and nobody compares arms before run 36.
- A wrong check found later is not corrected in place. The series ends, the fault is documented and a new lock starts another one.
