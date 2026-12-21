# Instructions for the two graders and the arbiter

Nine packets from the rejected pilot are ready to be graded again with the **original frozen rubric**. The coordinator (Claude) prepared them and must not grade them.

**The new grades do not make the pilot valid.** The three trios stay invalid. The grades show how much the packet fault changed.

## Who

- Two graders who do not see each other's work. Each is a person or a model session that took no part in the pilot or its audit. At least one should not be a Claude model, because the participants were.
- A third person or model as arbiter.
- Give a grader only this file, `RUBRIC.md`, `form.json` and `packets/`. **Not the repository**, which shows runs, groups and old grades. A model session needs no tools, no network and no memory of this project.

## Grading

1. Copy `form.json`. Fill in who you are and when you start.
2. Take the packets in the order of your copy. The names are random and mean nothing.
3. Each packet names its rubric sections in `rubric` and the allowed values in `form`. Use nothing else. The rubric's automated part was already checked by programs.
4. For every item give a value, a reason and the call numbers you relied on.
5. The same evidence must lead to the same grade in every packet. Before you finish, compare your `verification` reasons across packets of the same task.
6. Fill in `after_all_grades` last: `with reference`, `without reference` or `cannot tell`, and why.
7. Check the form, then hand it over. It cannot change after the other grader's form is known.

What a packet contains:

- Every recorded call, in order. Text of reference files is replaced by `[REFERENCE TEXT WITHHELD]`, and file names by `REF01`, `REF02` and so on. The reads remain visible, so you can check statements about them.
- `observations` are computed hints. `step_status_recorded: false` means that this pilot did not record failures inside a compound command. That is a gap in the records, not a fault of the participant.
- The blinding is partial. Reads of reference files show that some material existed. That is why the last step asks for your guess.

## Disagreements

The coordinator runs, in `v2/harness/`:

```
python3 adjudicate.py check   ../regrade-pilot-1 FORM
python3 adjudicate.py compare ../regrade-pilot-1 FIRST SECOND
python3 adjudicate.py finish  ../regrade-pilot-1 ARBITER_SHEET
python3 packets.py reveal KEY_FILE ../regrade-pilot-1
```

- `compare` stores both forms unchanged, writes agreement and kappa per item, and lists every disagreement in `arbiter-sheet.json` with both reasons and no names.
- The arbiter gets that sheet, the rubric and the packets, decides each point with a reason, and may choose any allowed value. Points on which the graders agree are not reopened.
- `finish` writes `final.json`. Only then is the group key used. `index.json` holds the key's hash since the packets were made, so it cannot be exchanged.
- `audit.py` recomputes all of this.
