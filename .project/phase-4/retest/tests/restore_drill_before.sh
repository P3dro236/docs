#!/usr/bin/env bash
# Reproduce the reported defect with stubs: the earlier script restores into any non-empty URL.
# Usage: restore_drill_before.sh <docs checkout>     No server is contacted.
set -euo pipefail
article=$(git -C "$1" show f0eb11b:knowledge/security/backups-dr-and-incident-response.md)
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT; mkdir "$work/bin"
awk '/^```bash$/ {on=1; next} /^```$/ {on=0} on' <<< "$article" > "$work/drill.sh"
for tool in psql pg_restore; do
  printf '#!/usr/bin/env bash\n[[ $(basename "$0") == pg_restore ]] && echo "CALLED pg_restore $*"\nexit 0\n' > "$work/bin/$tool"
  chmod +x "$work/bin/$tool"
done
for url in '' postgresql://outside.invalid/other; do
  echo "ISOLATED_DRILL_DB_URL='$url'"
  code=0; PATH=$work/bin:$PATH ISOLATED_DRILL_DB_URL=$url bash "$work/drill.sh" 2>&1 | sed "s#$work#WORK#" || code=$?
  echo "exit $code"
done
