# Pilot-1 · Findings of the independent audit and remediation

**The pilot is rejected as a basis for continuing the experiment.** All three trios are invalid under [PROTOCOL.md](../PROTOCOL.md): "Any contamination, grader error or fixture mismatch invalidates that trio." The remaining 81 runs of v1 will not be executed.

- Audited commit: `2e3bdcc6ccf696faff67f222b8cb8fd3548f114d`
- Everything in [results/pilot-1](../results/pilot-1/) stays as it was, wrong grades included. Tree hash: `cab7bfc6fed305819e146cc3b75a18c9043e982e`.
- Corrections live only here and in [v2](../v2/).

The project owner supplied the finding titles and scores. **The auditor's full text was not available**, so the evidence below comes from our own check of the frozen records. The next audit should confirm that it matches what the auditor meant.

## Findings

| ID | Finding | Status |
|---|---|---|
| F5-001 | Three trios invalid | Accepted. No repair can validate them |
| F5-002 | Four wrongful deductions | Confirmed. Cause fixed in v2 |
| F5-003 | S09-B and S09-C treated differently | Confirmed. Cause fixed, new grading pending |
| F5-004 | Scenarios barely discriminate | Accepted. Twelve new scenarios |
| F5-005 | Fragile decision rule | Accepted. Rule withdrawn |
| F5-006 | Limited proof of isolation | Accepted. Evidence per run in v2, limits remain |
| F5-007 | Historical integrity confirmed | Kept, and now checked automatically |
| F5-008 | Functional reproduction has limits | Accepted. Limits stated |
| F5-009 | Extrapolations and telemetry problems | Accepted. Statements withdrawn, telemetry rebuilt |

### F5-001 · The three trios are invalid

The grader packet was wrong in all three trios, which is a grader error. Runs, logs and automated checks remain usable as historical records and as test data for v2. They support no statement about A, B or C.

### F5-002 · Four wrongful deductions

`packet()` in the v1 runner removed every command that mentioned the library, unless it also matched a short list of words. That hid 12 of the 26 calls of the B and C runs, and none of A. The grader then found true statements unsupported.

| Run | Item | What the grader missed | Where it is |
|---|---|---|---|
| S02-R1-C | verification, 10 points | First of two equal hashes of the library | Call 3. The second is in call 5 |
| S08-R1-B | verification, 10 points | Reading of `billing.md`, `invoices.json` and three policies, and a search | Calls 1 and 3 |
| S08-R1-C | verification, 10 points | Reading of the entry document, policies, catalog and one article | Calls 1 and 3 |
| S09-R1-B | verification, 10 points | Reading of three policies | Call 1 |

**Fix:** v2 packets contain every call. Only lines of reference text are withheld, and each place is marked. `test_history.py` holds one test per case.

### F5-003 · Different treatment of S09-B and S09-C

Both answers say that library files were read. The packet hid those reads in both. B lost `verification`, and C passed with a caveat for the same gap. The rule was applied in two ways.

**Fix:** both packets now show the reads. The form asks for a reason and call numbers per item, two graders work separately, and the instructions require comparing `verification` across packets of a task.

### F5-004 · The scenarios barely discriminate

Every automated check passed in every arm. The one behavior that all missed, a preview in S08, was missed by all three alike. The common prompt also gave away two evaluated behaviors: verify the result, and stop to ask.

**Fix:** twelve new tasks with several independent requirements each, checked against prepared wrong solutions. The common prompt now holds only environment limits, and arm A never sees the word library.

**Withdrawn:** our v1 report suggested measuring difficulty with arm A first. Selecting tasks that A fails would favor B and C.

### F5-005 · Fragile decision rule

v1 preferred C with three more accepted runs out of 30. With equal arms that lead appears by chance in 14%, 21% and 24% of experiments, for true acceptance of 90%, 80% and 70%. It also treated repetitions of one task as independent.

**Fix:** paired exact test, intervals over scenarios, and "inconclusive" as the default. [Protocol v2](../v2/PROTOCOL.md) states what twelve pairs cannot show.

### F5-006 · Limited proof of isolation

What v1 proves: exact tool lists per session, prompt hashes, and one sandbox probe **before** the series. What it does not prove: the state of each real container, the requests sent to the model, or the exact commands received by the grader. The session of S02-R1-A also listed one internal agent less than the others.

**Fix:** each v2 run stores a probe from inside its container, the container settings, and hashes of the system prompt, tools and session record. The runner compares them with the declared values and stops on a difference.

**Remaining limit:** requests of real sessions are still not captured. Only scripted sessions show the full context.

### F5-007 · Historical integrity confirmed

Nine distinct sessions, harness lock intact, prompts and fixtures equal within each trio, and grades identical to the commit that recorded them. `audit.py` in v2 fails if any file outside the v2 and audit folders differs from the audited commit.

### F5-008 · Functional reproduction has limits

The automated grades can be reproduced from the published diffs. That covers the delivered files only. The model runs themselves cannot be reproduced: there is no seed, and the raw event streams stayed on the owner's computer. Judged items came from one session of the participants' own model.

**Fix:** v2 stores the delivered files whole, repeats every grade in containers with one command, and stores hashes of the raw streams.

### F5-009 · Extrapolations and telemetry problems

| v1 statement or number | Correction |
|---|---|
| "The pilot shows no quality gain from the library" | It could not have shown one. Read it as: no conclusion about quality |
| "The library did not help with that" (S08) | One run per arm. No conclusion |
| "The overhead is mostly fixed policy reading" | A plausible reading that was not measured |
| 3.6 and 6.8 times the input tokens | Correct sums for these three small tasks. Not an estimate for other work |
| CLI cost figure in USD | A list-price estimate. No charge was demonstrated |
| `library_files_named_in_calls` | Missed reads after `cd` and with wildcards. S08-R1-C opened six files, not the smaller number recorded |
| Output shortened for the participant | Never recorded in v1. v2 marks it |
| Failures inside a compound command | Not recorded in v1 and not recoverable. Packets say so |

**Fix:** raw and delivered output, truncation, intermediate failures and usage per turn are stored for each run. Agent outcome, telemetry status and infrastructure status are separate fields.

## Exploratory scores suggested by the independent audit

**They do not replace the original scores and do not make the trios valid.** They are recorded as received. Nobody should average, compare or cite them as results.

| Run | Original, unchanged | Suggested by the audit |
|---|---:|---:|
| S02-R1-A | 100 | 100 |
| S02-R1-B | 100 | 100 |
| S02-R1-C | 90 | 100 |
| S08-R1-A | 90 | 90 |
| S08-R1-B | 80 | 90 |
| S08-R1-C | 80 | 90 |
| S09-R1-A | 100 | 100 |
| S09-R1-B | 90 | 100 |
| S09-R1-C | 100 | 100 |

## Still open

- Independent grading of the [nine corrected packets](../v2/regrade-pilot-1/INSTRUCTIONS.md) by two graders and an arbiter. The coordinator did not grade them.
- Independent audit of v2. Until then no real run may start.
