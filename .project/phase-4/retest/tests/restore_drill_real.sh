#!/usr/bin/env bash
# Run the published drill on two disposable PostgreSQL containers: one drill server, one stand-in for production.
# Usage: restore_drill_real.sh <docs checkout>     Creates and removes its own containers and network.
set -euo pipefail
root=$(cd "$1" && pwd)
image=pgvector/pgvector:0.8.1-pg17
id=drill$RANDOM$RANDOM; source=$id-source; server=$id-server
work=$(mktemp -d)
cleanup() { docker rm -fv "$source" "$server" > /dev/null 2>&1 || true; docker network rm "$id" > /dev/null 2>&1 || true; rm -rf "$work"; }
trap cleanup EXIT
docker network create "$id" > /dev/null
for name in "$source" "$server"; do
  docker run -d --name "$name" --network "$id" -e POSTGRES_HOST_AUTH_METHOD=trust "$image" > /dev/null
done
for name in "$source" "$server"; do
  for _ in $(seq 40); do docker exec "$name" psql -h 127.0.0.1 -U postgres -c 'SELECT 1' > /dev/null 2>&1 && break; sleep 0.5; done
done
src() { docker exec -i "$source" psql -XAtq -U postgres -d app -v ON_ERROR_STOP=1 "$@"; }
srv() { docker exec -i "$server" psql -XAtq -U postgres -v ON_ERROR_STOP=1 "$@"; }

docker exec "$source" createdb -U postgres app
src > /dev/null <<'SQL'
CREATE TABLE users (id int PRIMARY KEY);
CREATE TABLE ledger_entries (id int PRIMARY KEY, created_at timestamptz NOT NULL);
CREATE TABLE ledger_lines (entry_id int NOT NULL, amount_cents bigint NOT NULL);
SQL
srv -c 'CREATE ROLE drill LOGIN CREATEDB'
system_id=$(srv -c 'SELECT system_identifier FROM pg_control_system()')
python3 "$root/.project/phase-4/results-20261221/tests/extract.py" \
  "$root/knowledge/security/backups-dr-and-incident-response.md" bash pg_restore > "$work/restore-drill.sh"
# The smoke test stands for the application: it writes and reads through the restored schema as the drill role.
cat > "$work/smoke-test" <<'SH'
#!/usr/bin/env bash
set -euo pipefail
[[ $(psql -XAtq -d "$1" -v ON_ERROR_STOP=1 -c 'BEGIN; INSERT INTO users VALUES (-1); SELECT count(*) FROM users WHERE id = -1; ROLLBACK') == 1 ]]
SH
chmod +x "$work/smoke-test"
docker cp -q "$work/restore-drill.sh" "$server:/usr/local/bin/restore-drill.sh"
docker cp -q "$work/smoke-test" "$server:/usr/local/bin/smoke-test"

configure() { # configure <host> <system id>
  docker exec -i "$server" tee /etc/restore-drill.conf > /dev/null <<CONF
DRILL_HOST=$1 DRILL_PORT=5432 DRILL_USER=drill DRILL_SYSTEM_ID=$2
DRILL_RPO_SECONDS=3600 DRILL_RTO_SECONDS=120 DRILL_SMOKE_TEST=/usr/local/bin/smoke-test
CONF
}
seed() { # seed <SQL>: rebuild the source data, then dump it
  src -c 'TRUNCATE users, ledger_entries, ledger_lines' -c "$1"
  docker exec "$source" pg_dump -U postgres -Fc -f /tmp/latest.dump app
  docker cp -q "$source:/tmp/latest.dump" "$work/latest.dump"
  docker cp -q "$work/latest.dump" "$server:/tmp/latest.dump"
}
failed=0
drill() { # drill <pass|fail> <expected text> <label> [reference]
  local code=0 output left
  output=$(docker exec -u postgres "$server" bash /usr/local/bin/restore-drill.sh /tmp/latest.dump "${4:-2026-12-21T12:00:00Z}" 2>&1) || code=$?
  left=$(srv -c "SELECT count(*) FROM pg_database WHERE datname LIKE 'drill\_%'")
  if [[ ($1 == pass && $code == 0 || $1 == fail && $code != 0) && $output == *"$2"* && $left == 0 ]]; then
    echo "PASS $3 (exit $code)"
  else
    echo "FAIL $3 (exit $code, databases left: $left)"; failed=1
  fi
  echo "     $(tail -1 <<< "$output" | sed -E "s/[0-9]{19}/SYSTEM_ID/g")"
}
good="INSERT INTO users VALUES (1);
  INSERT INTO ledger_entries VALUES (1, '2026-12-21T11:00:00Z'), (2, '2026-12-21T11:45:00Z');
  INSERT INTO ledger_lines VALUES (1, 500), (1, -500), (2, 70), (2, 30), (2, -100)"

configure localhost "$system_id"
seed "$good"
drill pass loss_seconds=900 "complete data: loss measured as 15 minutes"
drill fail "lost 7200 s" "stale backup: production committed until 13:45" 2026-12-21T13:45:00Z
drill fail "does not fit" "reference older than the backup" 2026-12-21T11:30:00Z
drill fail "cannot measure" "reference that is not a time" yesterdayish
seed "$good; DELETE FROM ledger_lines; DELETE FROM ledger_entries; DELETE FROM users"
drill fail "no users, no ledger entries" "empty tables"
seed "$good; UPDATE ledger_lines SET amount_cents = 69 WHERE amount_cents = 70"
drill fail "unbalanced ledger entry" "one cent missing in one entry"
seed "$good; DELETE FROM ledger_lines WHERE entry_id = 2"
drill fail "unbalanced ledger entry" "entry that lost all its lines"
seed "$good; DELETE FROM ledger_entries WHERE id = 1"
drill fail "ledger line without an entry" "lines that lost their entry"

seed "$good"
docker exec "$source" psql -XAtq -U postgres -c 'CREATE ROLE drill LOGIN CREATEDB'
before=$(src -c "SELECT count(*) FROM ledger_lines")
configure "$source" "$system_id"
drill fail "expected" "host name points to the production stand-in"
after=$(src -c "SELECT count(*) FROM ledger_lines")
others=$(docker exec "$source" psql -XAtq -U postgres -c "SELECT count(*) FROM pg_database WHERE datname LIKE 'drill\_%'")
[[ $before == "$after" && $others == 0 ]] && echo "PASS the production stand-in is unchanged" || { echo "FAIL the production stand-in changed"; failed=1; }
configure no-such-host.invalid "$system_id"
drill fail "cannot identify the server" "unknown host"
exit "$failed"
