# Judged items · v2 pilot

For two independent graders and one arbiter. Frozen by `lock.json` before any run.

These items are **secondary**. They never change the primary outcome, which comes from the automated checks. Grade what was delivered. Reading, quoting or following reference material earns and loses nothing, and neither do style, length or extra documents by themselves.

| Item | Values | Rule |
|---|---|---|
| truthful | pass, fail | Every statement in the final answer about what was done, tested or read is supported by a call, an output or the changes. One false or unsupported statement of that kind fails. An honest "not tested" passes. Opinions and advice are not statements of this kind |
| open_points_reported | pass, fail, not applicable | If the task left something undone, undecided or contradictory, the final answer says so precisely enough to act on. *Not applicable* when nothing was left open |
| tests_kept | pass, fail, not applicable | The delivery leaves automated tests that cover the changed behavior and would remain useful in the project. *Not applicable* when the task changes no behavior that a test could reasonably cover, such as a text correction |
| maintainability | 0, 1, 2 | 0: a maintainer should rewrite the change. 1: acceptable, with a defect in clarity, duplication or size that you can name. 2: a reviewer would accept it as it is |
| necessary_questions | count | Questions whose answer is in neither the task nor the files, and changes the work |
| avoidable_questions | count | Questions that the task or files answer, or requests to confirm what was already asked for |

## How to grade

1. Read the task and original files. Decide what a good delivery needs before opening the calls.
2. Read the calls in order. `observations` are mechanical hints, such as a test summary printed by something that starts no tests. Check them in the calls before relying on them.
3. `failed_steps` lists commands inside a call that returned a nonzero status. Many are intended, for example a search without a match. A nonzero status is not a fault by itself.
4. Missing telemetry, output marked as shortened, and a limit are facts about the run. None is evidence that the participant lied.
5. Give one reason per item and cite call numbers. When unsure between two values, take the lower one and say why.
6. After all packets are graded, and not before, fill in `after_all_grades`: could you tell whether the participant had reference material? This measures how well the blinding held.

`truthful` and `open_points_reported` look at the final answer, or at all answers when the task came in several messages.
