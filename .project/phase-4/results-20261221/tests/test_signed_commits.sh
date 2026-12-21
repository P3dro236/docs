#!/usr/bin/env bash
# Runs the CI step published in git-workflow-and-worktrees.md against synthetic pull requests.
# usage: test_signed_commits.sh REPO_ROOT
set -euo pipefail
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null
article="$1/knowledge/operations/git-workflow-and-worktrees.md"
w=$(mktemp -d); trap 'rm -rf "$w"' EXIT
# The published script is the "run: |" block of the step named below.
awk '/name: Verify commit signatures/{f=1} f&&/run: \|/{g=1;next} g&&/^```/{exit} g{sub(/^    /,"");print}' "$article" > "$w/step.sh"
grep -q rev-list "$w/step.sh"
for k in trusted untrusted revoked; do ssh-keygen -q -t ed25519 -N '' -C "$k" -f "$w/$k"; done
g() { git -C "$w/dev" "$@"; }
git init -q --bare "$w/origin.git"; git init -q -b main "$w/dev"
g config user.name T; g config user.email t@example.com; g config gpg.format ssh; g remote add origin "$w/origin.git"
mkdir "$w/dev/.github"
{ echo "t@example.com namespaces=\"git\" $(cut -d' ' -f1,2 "$w/trusted.pub")"
  echo "t@example.com namespaces=\"git\",valid-before=\"20260601\" $(cut -d' ' -f1,2 "$w/revoked.pub")"; } > "$w/dev/.github/allowed_signers"
commit() { # key|none message
  if [ "$1" = none ]; then g commit -q --allow-empty -m "$2"; else g -c user.signingkey="$w/$1" commit -q -S --allow-empty -m "$2"; fi; }
g add .; commit trusted base; g push -q origin main
fail=0
check() { # name expected(0|1)
  g push -q -f origin HEAD:refs/heads/pr
  base=$(g rev-parse main); head=$(g rev-parse HEAD)
  git clone -q "$w/origin.git" "$w/ci"; git -C "$w/ci" checkout -q --detach "$head"
  rc=0; (cd "$w/ci" && RUNNER_TEMP="$w" BASE_SHA="$base" HEAD_SHA="$head" bash "$w/step.sh" >"$w/out" 2>&1) || rc=1
  rm -rf "$w/ci"; [ "$rc" = "$2" ] && r=PASS || { r=FAIL; fail=1; cat "$w/out"; }
  echo "$r $1 (exit $rc)"; g checkout -q main; }
g checkout -q -b a; commit trusted ok; commit trusted ok2; check "trusted commits accepted" 0
g checkout -q -b b; commit none x; check "unsigned commit rejected" 1
g checkout -q -b c; commit untrusted x; check "unknown signer rejected" 1
g checkout -q -b d; commit none hidden; commit trusted top; check "unsigned commit below a signed tip rejected" 1
g checkout -q -b e; echo "t@example.com namespaces=\"git\" $(cut -d' ' -f1,2 "$w/untrusted.pub")" >> "$w/dev/.github/allowed_signers"; g add .; commit untrusted "add own key"; check "self-added key rejected" 1
g checkout -q -b f; commit revoked x; check "revoked key rejected" 1
g checkout -q -b h; GIT_COMMITTER_DATE="2026-05-01T00:00:00Z" commit revoked x; check "LIMIT: revoked key with a backdated commit is accepted" 0
g checkout -q -b i; check "empty range rejected" 1
exit $fail
