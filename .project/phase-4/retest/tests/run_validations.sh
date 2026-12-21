#!/usr/bin/env bash
# Run every command of CLAUDE-RETEST.md in a clean worktree and record each exit code.
# Usage: run_validations.sh <repository> <revision> <empty output directory>
set -euo pipefail
repo=$(cd "$1" && pwd); revision=$(git -C "$repo" rev-parse "$2^{commit}")
mkdir -p "$3"; out=$(cd "$3" && pwd)
work=$(mktemp -d)
trap 'git -C "$repo" worktree remove --force "$work/tree"; rm -rf "$work"' EXIT
git -C "$repo" worktree add -q --detach "$work/tree" "$revision"
cd "$work/tree"
C=.project/phase-4/docs-20261221/04-staging/UPDATED-COVERAGE.csv
say() { echo "$*" | tee -a "$out/summary.txt"; }
run() { # run <name> <command...>
  local name=$1 code=0; shift
  "$@" > "$out/$name.txt" 2>&1 || code=$?
  sed -i "s#$work/tree#WORKTREE#g" "$out/$name.txt"
  say "exit $code | $name | $*"
}
: > "$out/summary.txt"
say "revision $revision"
run 01-unit-tests python3 -m unittest discover -s scripts/tests
run 02-index python3 scripts/index.py --root . --strict --json
first=$(sha256sum registry/*)
run 03-validate python3 scripts/validate.py --root . --json
run 04-duplicates python3 scripts/duplicates.py --root . --json
run 05-graph python3 scripts/graph.py --root . --json
run 06-doctor python3 scripts/doctor.py --root . --json
run 07-index-again python3 scripts/index.py --root . --strict --json
[[ $first == "$(sha256sum registry/*)" ]] && say "second index pass changed no bytes" || say "SECOND INDEX PASS CHANGED THE REGISTRY"
[[ -z $(git status --porcelain) ]] && say "worktree unchanged, so the committed registry is current" || say "WORKTREE CHANGED"
run 08-audit-coverage python3 scripts/audit.py --root . --coverage "$C" --json
run 09-audit-strict python3 scripts/audit.py --root . --strict-release --json
run 10-audit-strict-coverage python3 scripts/audit.py --root . --strict-release --coverage "$C" --json
run 11-budget python3 scripts/budget.py --root . --json
run 12-whitespace git diff --check f0eb11b "$revision" -- . ':!.project'
run 13-skills-at-review-time sha256sum -c --quiet .project/phase-4/skills.sha256
for name in 08-audit-coverage 09-audit-strict 10-audit-strict-coverage; do
  say "$name: $(python3 -c 'import collections, json, sys; f = json.load(open(sys.argv[1]))["findings"]; print(len(f), "findings", dict(collections.Counter(x["rule"] for x in f)))' "$out/$name.txt")"
done
