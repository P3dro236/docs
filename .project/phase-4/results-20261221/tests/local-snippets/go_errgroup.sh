#!/usr/bin/env bash
# usage: go_errgroup.sh REPO_ROOT
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$1" && pwd); tmp=$(mktemp -d); cd "$tmp"
python3 "$here/../extract.py" "$root/knowledge/languages/go.md" go FetchBatch > batch.go; cp "$here/batch_test.go.txt" batch_test.go
go mod init example.com/billing 2>/dev/null; go mod tidy 2>/dev/null; go version; grep x/sync go.mod
test -z "$(gofmt -l batch.go)" && echo "PASS gofmt"; go vet ./... && echo "PASS go vet"; go test -race ./... -v | grep -E '^(---|ok|FAIL|PASS)'
