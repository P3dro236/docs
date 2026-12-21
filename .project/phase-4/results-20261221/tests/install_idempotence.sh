#!/usr/bin/env bash
# Install every adapter twice into a project that already has instructions.
# Usage: install_idempotence.sh <docs checkout>
set -euo pipefail
docs=$(cd "$1" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

tree() { find "$1" -type f -exec sha256sum {} + | sort | sha256sum; }

for template in "$docs"/adapters/*/*.tmpl; do
  adapter=$(basename "$(dirname "$template")")
  case $adapter in
    claude-code) entry=CLAUDE.md ;;
    gemini-cli) entry=GEMINI.md ;;
    *) entry=AGENTS.md ;;
  esac
  target=$work/$adapter
  mkdir "$target"
  printf '# Mine\n\nKeep this line.\n' > "$target/$entry"
  install=(python3 "$docs/scripts/install.py" --root "$docs" --target "$target"
    --adapter "$adapter" --backup-dir "$work/backup-$adapter")

  before=$(tree "$target")
  "${install[@]}" --dry-run > /dev/null
  [[ $(tree "$target") == "$before" ]] || { echo "FAIL $adapter: dry run wrote files"; exit 1; }
  "${install[@]}" > /dev/null
  first=$(tree "$target")
  [[ $first != "$before" ]] || { echo "FAIL $adapter: nothing installed"; exit 1; }
  "${install[@]}" > /dev/null
  [[ $(tree "$target") == "$first" ]] || { echo "FAIL $adapter: second run changed files"; exit 1; }
  grep -q 'Keep this line.' "$target/$entry" || { echo "FAIL $adapter: existing text lost"; exit 1; }
  echo "PASS $adapter: dry run writes nothing, second run is identical, existing text kept"
done
