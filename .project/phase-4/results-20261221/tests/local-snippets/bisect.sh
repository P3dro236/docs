#!/usr/bin/env bash
# Runs the article's bisect block on a synthetic history. usage: bisect.sh REPO_ROOT
set -euo pipefail
export GIT_CONFIG_GLOBAL=/dev/null GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@example.invalid GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@example.invalid
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$1" && pwd); tmp=$(mktemp -d); cd "$tmp"
python3 "$here/../extract.py" "$root/knowledge/quality/debugging-and-profiling.md" bash /tmp/bisect.sh > all.sh
sed -n 's/^#   //p' all.sh > /tmp/bisect.sh
sed '/^# Capture a 30s/,$d' all.sh > steps.sh
cat > /tmp/rounding.test.mjs <<'J'
import test from "node:test"; import assert from "node:assert/strict"; import { pathToFileURL } from "node:url";
const { round } = await import(pathToFileURL(process.cwd() + "/round.mjs"));
test("rounding", () => assert.equal(round(2.5), 3));
J
mkdir repo; cd repo; git init -q -b main
echo '{"name":"x","version":"1.0.0","scripts":{"build":"node build.mjs"}}' > package.json
echo '{"name":"x","version":"1.0.0","lockfileVersion":3,"packages":{"":{"name":"x","version":"1.0.0"}}}' > package-lock.json
echo '' > build.mjs; echo 'export const round = (x) => Math.round(x);' > round.mjs; git add .; git commit -qm c0; git tag v0.1.0
for i in $(seq 1 15); do
  echo "$i" > n
  [ "$i" = 6 ] && echo 'process.exit(1)' > build.mjs   # c6 and c7 do not build
  [ "$i" = 8 ] && echo '' > build.mjs
  [ "$i" = 11 ] && echo 'export const round = (x) => Math.floor(x);' > round.mjs
  git add .; git commit -qm "c$i"
done
expected=$(git log --format=%H --grep='^c11$'); out=$(bash ../steps.sh 2>&1)
grep -q "$expected is the first bad commit" <<<"$out" && echo "PASS finds c11 across two commits that do not build" || { echo "$out"; echo FAIL; exit 1; }
test "$(git rev-parse HEAD)" = "$(git rev-parse main)" && echo "PASS returns to the starting revision"
echo dirty > n; bash ../steps.sh >/dev/null 2>&1 && { echo "FAIL dirty tree accepted"; exit 1; } || echo "PASS dirty worktree is refused"
git checkout -q n; git tag -f v0.1.0 HEAD~1 >/dev/null; out=$(bash ../steps.sh 2>&1 || true)
grep -q "v0.1.0 is not good" <<<"$out" && echo "PASS bad starting revision is refused" || { echo "$out"; exit 1; }
