# Method review · before any data

Written on 2026-12-21, before any participant run. The published protocol, cases, schedule and `bench.py` are unchanged.

## Fixed in this series

| Problem | Effect if left alone | Fix |
|---|---|---|
| Several rubric items were open to interpretation (scope, verification, S08 c4 and c5, S02 regression) | The grader could decide after seeing results | [Frozen rules](harness/GRADING.md), with calibrated [checks](harness/checks.py) |
| The coordinator knows each arm and also grades | Biased subjective items | A separate session without tools grades a packet with arm markers removed |
| The task answers are public on GitHub | A participant with network access could read them | Participants have no network and no built-in tools |
| Coordinator replies during a run have no script | Uneven help between arms | One participant turn. S02 and S09 contain every fact they need and S08 ends at the question |
| `bench.py check` does not check run order, limits or that evidence exists | Selective or misplaced rows could pass | The runner follows the schedule, enforces limits outside the participant and never overwrites an attempt |
| A provider outage looks like a participant timeout | An arm could fail for an unrelated reason | Time limits with provider errors invalidate the whole trio |

## Not fixed · needs a decision before the 81 runs

1. **The common brief already teaches the library's main behavior.** Every arm is told to verify the result, and to stop and ask before editing when a decision is missing. That is close to the answer key of S08. It favors a tie, and most of all helps arm A. Changing it changes the experiment, so it was left as published. Recommendation: keep only the environment limits in the common brief, as a new series.
2. **Arm A is told not to modify "the library"**, which it does not have. This hints that something is missing. Recommendation: say it only in B and C.
3. **S02 and S09 are probably too easy** for a current model. If all arms pass, they show only the overhead of the library. They remain useful as process checks.
4. **The decision rule is weak.** With equal arms, a lead of three accepted runs out of 30 appears by chance in about 14% to 24% of experiments (independent runs, true acceptance 70% to 90%). Three repetitions of the same task are also not independent. Recommendation: treat the rule as a screen, and prefer more and harder scenarios to more repetitions.
5. **One mistake can cost several items.** In S02 the boundary bug affects c1, c2, c3 and c5. In S09 a lost id affects c2, c3 and regression. Read acceptance first and the score second.
6. **Arms differ in startup instructions as well as content.** This is by design. A gain or loss belongs to the whole setup, not to the articles alone.
7. **The blind grader can be the same model as the participants**, and wording in an answer may still hint at the arm. Those items stay provisional until the independent audit.
