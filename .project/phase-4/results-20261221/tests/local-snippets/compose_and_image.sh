#!/usr/bin/env bash
# Builds the article's Dockerfile with a trivial app and validates both Compose files. usage: compose_and_image.sh REPO_ROOT
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$1" && pwd); tmp=$(mktemp -d); cd "$tmp"; zero=$(printf '0%.0s' {1..64})
x() { python3 "$here/../extract.py" "$root/knowledge/$1" "$2" "$3"; }
x operations/docker-and-compose.md dockerfile 'AS build' > Dockerfile.raw
grep -c REPLACE_WITH_DIGEST Dockerfile.raw | sed 's/^/digest placeholders: /'
docker build -q -f Dockerfile.raw . >/dev/null 2>&1 && { echo "FAIL placeholder accepted"; exit 1; } || echo "PASS placeholder digest fails the build"
sed 's/@sha256:REPLACE_WITH_DIGEST//' Dockerfile.raw > Dockerfile
mkdir src; echo '{"compilerOptions":{}}' > tsconfig.json
echo '{"name":"x","version":"1.0.0","scripts":{"build":"mkdir -p dist && cp src/server.js dist/"}}' > package.json
echo '{"name":"x","version":"1.0.0","lockfileVersion":3,"packages":{"":{"name":"x","version":"1.0.0"}}}' > package-lock.json
echo 'console.log(process.version, "uid", process.getuid())' > src/server.js; mkdir -p src node_modules; mkdir -p .keep
sed -i 's/npm prune --omit=dev/npm prune --omit=dev \&\& mkdir -p node_modules/' Dockerfile
docker build -q -t phase4-snippet . >/dev/null; docker run --rm phase4-snippet | sed 's/^/PASS image runs: /'
mkdir secrets; echo x > secrets/db_password
x operations/docker-and-compose.md yaml 'compose.prod.yaml' | sed "s/REPLACE_WITH_DIGEST/$zero/" > a.yaml
x security/container-and-network-hardening.md yaml 'compose.hardened.yaml' | sed "s/REPLACE_WITH_DIGEST/$zero/" > b.yaml
for f in a b; do docker compose -f $f.yaml config -q && echo "PASS $f.yaml is valid"; done
sed 's/postgres:19-alpine@sha256:0*/postgres:19-alpine/' a.yaml | docker compose -p phase4snip -f - --project-directory . up -d --wait --wait-timeout 60 db >/dev/null 2>&1 \
  && echo "PASS db service becomes healthy" || { echo "FAIL db service"; docker compose -p phase4snip -f a.yaml logs db | tail -5; }
sed 's/postgres:19-alpine@sha256:0*/postgres:19-alpine/' a.yaml | docker compose -p phase4snip -f - --project-directory . down -v >/dev/null 2>&1
docker rmi -f phase4-snippet >/dev/null
