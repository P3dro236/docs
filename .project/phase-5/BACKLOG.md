# Carryover from phase 4

The integration into staging was authorized for experimentation. [The retest](../phase-4/RETEST-RESULTS.md), [historical queue](../phase-4/tickets.csv), [findings](../phase-4/findings.csv) and [coverage overlay](../phase-4/retest/coverage-overlay.csv) remain historical evidence. Do not rewrite them to improve benchmark scores.

| Work | Next owner | Exit evidence |
|---|---|---|
| GAP-005 staging decision | Coordinator | Integrated through 64553f9. The earlier queue predates that decision. No main approval |
| GAP-001 | Pedro | Compare the eleven extended articles against any original local copies |
| GAP-002, 003, 004 | Pedro | Resolve licensing, provenance and legal review separately |
| GAP-011, 046, 062 | Research owner | Check the remaining 506 source rows by risk, resolve two unavailable references or mark limitations |
| GAP-012, F-09, F-14, F-19 | Pedro | Decide on stable citations, replacement of incorrect text, and independent sampling |
| GAP-017, 018 | CI owner | Observe the workflows in an authorized disposable repository |
| A004 | Knowledge owner | Reject whitespace-only user text and define normalization for multipart messages |
| Publication checks | Maintainer | Reconcile the 171 unassessed records, 11 partial articles and 382 historical partial topic rows using evidence |

After integration the 42 unit tests passed. Both strict index passes, validation, graph, duplicates, doctor and budget succeeded. The coverage, strict release and combined audits still returned exit 1 with 171, 11 and 564 findings respectively. These groups overlap. Keep the frozen experiment separate from remediation. Review changes in a future version of the experiment.
