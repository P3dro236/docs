# Phase 4 review · 2026-12-21

**Current state: [retest results](RETEST-RESULTS.md)**, after an independent audit [requested three corrections](CLAUDE-RETEST.md). They are fixed and wait for another independent review. The [earlier execution report](RESULTS-20261221.md) lists the decisions that are still open. Status per item: [tickets](tickets.csv), [operations](operations.csv), [findings](findings.csv). The text below describes the state before that work.

Start with [the Claude handoff](CLAUDE-HANDOFF.md). The [Neon delivery](incoming/neon/) has now been recovered and verified. Earlier reports describe the previous state.

This snapshot records the review of staging at `3eb431d3199454387b9a604ec034cf8c6b703794`. The project files in this folder are evidence. They are excluded from live agent discovery. Historical instructions and simulated scores do not authorize edits or promotion.

- [Work queue](docs-20261221/FILA.csv) · 121 items, including 25 local tasks and 96 research items.
- [Latest review](docs-20261221/01-revisao/LEIA-ME.md) and [proposed next steps](docs-20261221/01-revisao/AGY-NEXT-REVISED.md).
- [Claude audit](docs-20261221/02-claude/REPORT.md) and [blocked operations](docs-20261221/02-claude/BLOCKED.csv).
- [Neon work assignments](docs-20261221/03-neon/WORK.csv) and [baseline](docs-20261221/03-neon/BASELINE.csv).
- [Phase 3 evaluation](docs-20261221/04-staging/QUALITY-REEVALUATION.md) · 162 articles, mean 84.09, 17 below 75.
- [Historical packages](docs-20261221/05-historico/) and [file checksums](docs-20261221/SHA256SUMS.txt).
- [Live skills](../../skills/README.md) and [skill checksums at review time](skills.sha256).

Open `docs-20261221/index.html` locally after checkout to filter the queue. The bundled Windows installer is optional and pinned to the original baseline. It is unnecessary for this checkout.

The first independent task is GAP-038, access isolation in the retrieval example. Track query optimization separately. Keep main unchanged pending release review.
