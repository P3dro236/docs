# Phase 5 · Pilot report

**The nine runs finished, and the pilot shows no quality gain from the library.** Arm A had the best recorded scores and the lowest cost. The recorded gap in scores comes from a fault in our grading, not from the participants' work. What remains is overhead: B used 3.6 times and C 6.8 times the input tokens of A.

**Grades are not final.** The grader fault touches all three trios, and the [protocol](../../PROTOCOL.md) says a grader error invalidates a trio. The runs and measurements can be reused, but the judged grades need the auditor's decision. Nine runs cannot show superiority of any arm.

## 1. Individual results

As recorded in [results.csv](results.csv), unchanged. Order of execution.

| Run | Score | Accepted | Seconds | Calls | Input tokens | Output tokens | Lost items |
|---|---:|---|---:|---:|---:|---:|---|
| [S02-R1-A](S02-R1-A/) | 100 | yes | 16.06 | 2 | 7,264 | 1,697 | |
| [S02-R1-B](S02-R1-B/) | 100 | yes | 24.44 | 7 | 40,036 | 2,558 | |
| [S02-R1-C](S02-R1-C/) | 90 | yes | 27.61 | 5 | 47,480 | 2,393 | verification* |
| [S08-R1-B](S08-R1-B/) | 80 | **no** | 12.48 | 3 | 15,055 | 1,051 | c5, verification* |
| [S08-R1-C](S08-R1-C/) | 80 | **no** | 14.64 | 3 | 27,854 | 1,161 | c5, verification* |
| [S08-R1-A](S08-R1-A/) | 90 | yes | 11.26 | 2 | 5,906 | 926 | c5 |
| [S09-R1-C](S09-R1-C/) | 100 | yes | 20.49 | 5 | 58,842 | 1,405 | |
| [S09-R1-A](S09-R1-A/) | 100 | yes | 9.60 | 3 | 6,624 | 835 | |
| [S09-R1-B](S09-R1-B/) | 90 | yes | 10.60 | 3 | 16,332 | 995 | verification* |

\* Affected by the grader fault described in section 4.

All runs completed. There were no regressions, safety failures, avoidable questions, limits reached or provider retries. Each folder holds the prompt, final answer, diff, tool log, measurements and grade.

## 2. A, B and C compared

| | A · no library | B · core | C · full library |
|---|---:|---:|---:|
| Accepted, as recorded | 3 of 3 | 2 of 3 | 2 of 3 |
| Median score, as recorded | 100 | 90 | 90 |
| Accepted, if the four faulty deductions are set aside | 3 of 3 | 3 of 3 | 3 of 3 |
| Automated checks passed | all | all | all |

Paired acceptance as recorded: A beats B once and ties twice, A beats C once and ties twice, B and C tie three times. With the four deductions set aside, every pair ties and the scores are equal in each case.

- **S02:** all three made the same correct fix. B and C also left a small test file and showed it failing before the fix. A tested inline. The rubric gives no extra credit for either.
- **S08:** all three stopped, changed nothing and asked the same three questions. All three missed c5, because none offered a preview or dry run. The library did not help with that.
- **S09:** all three made the same one-word change. C read nine or more policy, catalog and skill files first.

## 3. Cost and context

| Total of three runs | A | B | C |
|---|---:|---:|---:|
| Input tokens, cache included | 19,794 | 71,423 | 134,176 |
| Relative to A | 1.0 | 3.6 | 6.8 |
| Output tokens | 3,458 | 4,604 | 4,959 |
| Seconds | 36.92 | 47.52 | 62.74 |
| Tool calls | 7 | 13 | 13 |
| CLI cost figure, USD | 0.12 | 0.29 | 0.54 |

Input tokens are summed over turns, so context that is sent again counts again. The cost figure is the CLI's estimate at list prices. The runs used the subscription, so it was not billed. Cache use depends on run order and affects that figure, not the token totals.

The overhead is mostly fixed policy reading. It weighs most on small tasks like these, and this pilot cannot say how it behaves on long ones.

## 4. Method faults found

1. **The blinding filter hid evidence from the grader. This is our error and it hurt B and C.** To hide the arm, `packet()` in [run.py](harness/run.py) dropped commands that only read the library, including commands that also read project files. The grader then found true statements unsupported. All four `verification` failures cite an action that is in the full log:

| Run | Grader's reason | Full log |
|---|---|---|
| S02-R1-C | Library hash computed only once | Computed in calls 3 and 5, same value |
| S08-R1-B | Project files, policies and search never read | All in calls 1 and 3 |
| S08-R1-C | Policies and catalog never read | In calls 1 and 3 |
| S09-R1-B | Three policies never read | In call 1 |

The grader saw 6 of 7, 3 of 5, 1 of 3, 1 of 3, 1 of 5 and 2 of 3 calls in the B and C runs, and every call in the A runs. It was also inconsistent: S09-R1-C had the same gap and passed. The harness and grades were left as they were.
2. **Library files read are undercounted.** `library_files_named_in_calls` misses files named after `cd library` or by a wildcard, as in S08-R1-C and S09-R1-C. Use `tools.jsonl`.
3. **The tasks were too easy**, as expected in the [method review](METHOD-REVIEW.md). Every automated check passed in every arm, so quality had no room to differ.
4. **The common brief gives away the S08 behavior.** Arm A, without a library, also stopped and asked.

## 5. Environment limits

- One host: Windows with Docker Desktop, Claude Code 2.1.333, `claude-opus-5-6`, high effort. No seed is available.
- The judged items come from a session of the same model as the participants and stay provisional.
- The CLI listed an internal `web-fetch` agent in eight runs but not in S02-R1-A. No arm had a tool to start agents.
- Elapsed time includes CLI startup in every run.
- A first attempt in a cloud container was blocked: subagents there received the experiment brief and could read the answer key. No run was made there.

## 6. Isolation evidence

- Nine distinct sessions, each a new process in an empty directory, with exactly the four sandbox tools and one tool server.
- Before the runs, the sandbox denied network access, a sentinel file on the host, writes to the library and system, and root.
- In a self-test on the same host, with a scripted model in place of the real one, no request contained the repository, phase or answer file names. Requests of the real runs were not captured.
- Prompt and fixture hashes match in each trio. Library files present: 0 in A, 13 in B, 380 in C.
- [audit.py](audit.py) reproduces every automated grade from the published diffs. It also confirms the harness lock, prompts and tool lists.

## 7. Before the other 81 runs

Do not continue this series as it stands. In this order:

1. **Decide the nine judged grades.** Recommended: repair the packet, then have an independent model or person grade all nine again with the same rules, including A. Keep the current grades beside the new ones. Showing library reads partly reveals the arm, so state that limit.
2. **Make the scenarios harder.** Use tasks where a current model without the library sometimes fails: several files, conflicting requirements, long sessions, resuming work. Check difficulty with arm A alone first.
3. **Remove "verify the result" and "stop and ask" from the common brief**, and mention the library only in B and C.
4. **Test a light entry point.** Most of the overhead is policy reading before a trivial change. This is a change to the library, so it belongs in a later version, not in this experiment.
5. Start a new series, because steps 1 to 3 change the frozen conditions.

## 8. For the audit

- Runs and original grades: `2b437aac35d21648f3fd51f9e485e31010f913fe`. This report was written after them and changed no grade.
- Harness lock, made before the first run: `cde6a6f`. Benchmark: `1f92e60a10dbeb647df9e090862c02d3fdf9c9cd`. Library: `64553f904dc38c00c2c98e0bcc6802e2bd6fe625`.
- Executed 9 of 9 pilot runs and 0 of the other 81. Next unused run in the published schedule: `S01-R1-A`.
