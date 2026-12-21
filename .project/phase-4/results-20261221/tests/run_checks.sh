#!/usr/bin/env bash
# Run the handoff checks on the original base and on a candidate, each in a clean worktree,
# then replay the integration twice on the base.
# Usage: run_checks.sh <repository> <candidate revision> <empty output directory>
set -euo pipefail
repo=$(cd "$1" && pwd)
candidate=$(git -C "$repo" rev-parse "$2^{commit}")
mkdir -p "$3"
out=$(cd "$3" && pwd)
base=cb00191550a583c003092e2d929232110e7159c1
work=$(mktemp -d)
cleanup() {
  git -C "$repo" worktree remove --force "$work/base" || true
  git -C "$repo" worktree remove --force "$work/candidate" || true
  rm -rf "$work"
}
trap cleanup EXIT
git -C "$repo" -c core.autocrlf=false worktree add -q --detach "$work/base" "$base"
git -C "$repo" -c core.autocrlf=false worktree add -q --detach "$work/candidate" "$candidate"
evidence=$work/candidate/.project/phase-4 # the base has no .project directory

run() { # run <tree> <name> <command...>
  local tree=$1 name=$2 status=0
  shift 2
  (cd "$work/$tree" && "$@") > "$out/$tree-$name.txt" 2>&1 || status=$?
  printf '%-10s %-22s exit %s\n' "$tree" "$name" "$status" | tee -a "$out/summary.txt"
}

: > "$out/summary.txt"
printf 'base %s\ncandidate %s\n' "$base" "$candidate" | tee -a "$out/summary.txt"
(cd "$evidence/incoming" && sha256sum -c SHA256SUMS) > "$out/incoming-sha256.txt" 2>&1 \
  && echo "incoming checksums      exit 0" | tee -a "$out/summary.txt"
for tree in base candidate; do
  run "$tree" skills-sha256 sha256sum -c "$evidence/skills.sha256"
  run "$tree" patch-pilot-9 git apply --check "$evidence/incoming/pilot-9.patch"
  run "$tree" patch-subset-11 git apply --check "$evidence/incoming/subset-11.patch"
  run "$tree" index-first python3 scripts/index.py --root . --strict --json
  first=$(cd "$work/$tree" && sha256sum registry/* | sha256sum)
  for check in validate duplicates graph doctor; do
    run "$tree" "$check" python3 "scripts/$check.py" --root . --json
  done
  run "$tree" audit python3 scripts/audit.py --root . \
    --coverage "$evidence/docs-20261221/04-staging/UPDATED-COVERAGE.csv" --json
  run "$tree" index-second python3 scripts/index.py --root . --strict --json
  second=$(cd "$work/$tree" && sha256sum registry/* | sha256sum)
  [[ $first == "$second" ]] && stable=yes || stable=NO
  [[ -z $(git -C "$work/$tree" status --porcelain -- registry) ]] && committed=yes || committed=NO
  echo "$tree registry: second pass identical $stable, committed copy current $committed" | tee -a "$out/summary.txt"
done
run candidate unit-tests python3 -m unittest discover -s scripts/tests
run candidate audit-strict python3 scripts/audit.py --root . --strict-release --json
run candidate whitespace git diff --check "$base" "$candidate" -- . ':!.project'

# Replay: apply the whole change once, then again behind a guard.
git -C "$work/base" checkout -q -- .
git -C "$repo" diff --binary "$base" "$candidate" -- . ':!.project' > "$work/integration.patch"
replay() {
  if git -C "$work/base" apply --check --reverse "$work/integration.patch" 2> /dev/null; then
    echo "already applied, nothing to do"
  else
    git -C "$work/base" apply --index "$work/integration.patch"
    echo "applied"
  fi
}
for pass in 1 2; do
  echo "replay $pass: $(replay), tree $(git -C "$work/base" add -A && git -C "$work/base" write-tree)" | tee -a "$out/summary.txt"
done
git -C "$work/candidate" checkout -q -- .
if git -C "$work/base" diff --cached --quiet "$candidate" -- . ':!.project'; then
  echo "replayed tree equals the candidate outside .project" | tee -a "$out/summary.txt"
else
  echo "REPLAYED TREE DIFFERS" | tee -a "$out/summary.txt"; exit 1
fi
