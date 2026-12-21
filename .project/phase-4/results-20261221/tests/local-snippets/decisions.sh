#!/usr/bin/env bash
# Behaviour behind the decision tables. usage: decisions.sh REPO_ROOT
# Needs psycopg and PostgreSQL 17 on localhost:5517, Go, lupa (pip), and TOFU=path to an OpenTofu binary.
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$1" && pwd); tmp=$(mktemp -d); cd "$tmp"
x() { python3 "$here/../extract.py" "$root/knowledge/$1" "$2" "$3"; }
ok() { if [ "$1" = 0 ]; then echo "PASS $2"; else echo "FAIL $2"; fi; }
python3 - "$root" "$here/../extract.py" <<'P'
import subprocess, sys, threading, time, psycopg, re
root, ex = sys.argv[1:]; DSN = "host=localhost port=5517 user=postgres password=x"
block = lambda f, m: subprocess.check_output([sys.executable, ex, f"{root}/knowledge/{f}", "sql", m], text=True)
con = lambda **k: psycopg.connect(DSN + " options='-c search_path=dec'", **k)
def check(name, good): print("PASS" if good else "FAIL", name)
with psycopg.connect(DSN, autocommit=True) as c: c.execute("DROP SCHEMA IF EXISTS dec CASCADE; CREATE SCHEMA dec")
with con(autocommit=True) as c: c.execute(block("data/concurrency-locks-and-idempotency.md", "CREATE TABLE idempotency_keys").split("-- Both")[0])
claim = re.sub(r"\$\d", "%s", block("data/concurrency-locks-and-idempotency.md", "INSERT INTO idempotency_keys"))
for key, commit in (("k1", True), ("k2", False)):
    a, b = con(), con(); t = "00000000-0000-0000-0000-000000000001"; out = {}
    a.execute(claim, (t, key, b"100"))
    def run(): out["row"] = b.execute(claim, (t, key, b"900")).fetchone(); out["t"] = time.monotonic()
    th = threading.Thread(target=run); th.start(); time.sleep(.3); waited = "row" not in out
    a.commit() if commit else a.rollback(); th.join()
    stored = bytes(b.execute("SELECT request_hash FROM idempotency_keys WHERE key = %s", (key,)).fetchone()[0]); b.rollback(); a.close(); b.close()
    check(f"idempotency key: B waits; after A {'commits, B sees the other hash' if commit else 'rolls back, B owns the key'}", waited and (out["row"] is None, stored) == ((True, b"100") if commit else (False, b"900")))
for level, expect in (("REPEATABLE READ", 0), ("SERIALIZABLE", 1)):
    with con(autocommit=True) as c: c.execute("DROP TABLE IF EXISTS oncall; CREATE TABLE oncall (id int, on_shift bool); INSERT INTO oncall VALUES (1, true), (2, true)")
    cs = [con(), con()]; failed = 0
    for c in cs: c.execute(f"SET TRANSACTION ISOLATION LEVEL {level}"); assert c.execute("SELECT count(*) FROM oncall WHERE on_shift").fetchone()[0] == 2
    for i, c in enumerate(cs):
        try: c.execute("UPDATE oncall SET on_shift = false WHERE id = %s", (i + 1,))
        except psycopg.errors.SerializationFailure: failed += 1; c.rollback()
    for c in cs:
        try: c.commit()
        except psycopg.errors.SerializationFailure: failed += 1
    with con() as c: left = c.execute("SELECT count(*) FROM oncall WHERE on_shift").fetchone()[0]
    check(f"write skew under {level}: {failed} aborted, {left} on call", (failed, left) == (expect, expect))
# inbox
ins, upd = [re.sub(r"\$\d", "%s", s) for s in re.findall(r"^(?:INSERT|UPDATE).*?;", block("platforms/distributed-systems.md", "processed_messages"), re.M)]
with con(autocommit=True) as c: c.execute("CREATE TABLE processed_messages (consumer text, message_id text, PRIMARY KEY (consumer, message_id)); CREATE TABLE accounts (id int, plan text, version int); INSERT INTO accounts VALUES (1, 'free', 1)")
def handle(mid, plan, ver, crash=None):
    c = con()
    if c.execute(ins, (mid,)).fetchone(): applied = c.execute(upd, (plan, ver, 1, ver)).rowcount
    else: applied = "skipped"
    if crash == "before": c.close(); return "crash"
    c.commit(); c.close(); return applied
r = [handle("a", "pro", 5, "before"), handle("a", "pro", 5), handle("a", "pro", 5), handle("b", "team", 4)]
with con() as c: final = c.execute("SELECT plan, version FROM accounts").fetchone()
check(f"inbox: crash before commit, redelivery, duplicate, late older message -> {r}", r == ["crash", 1, "skipped", 0] and final == ("pro", 5))
with psycopg.connect(DSN, autocommit=True) as c: c.execute("DROP SCHEMA dec CASCADE")
# Lua hosts
from lupa import lua54, lua55, luajit21
def ev(m, s):
    try: return str(m.LuaRuntime().execute(s))
    except Exception: return "error"
rows = {"return 7 // 2": "3 3 error", "local x <const> = 1 return x": "1 1 error", "global x; x = 1 return x": "error 1 error", "return tostring(4 / 2)": "2.0 2.0 2", "return table.unpack ~= nil": "True True False"}
for s, want in rows.items(): got = " ".join(ev(m, s) for m in (lua54, lua55, luajit21)); check(f"lua 5.4/5.5/LuaJIT: {s} -> {got}", got == want)
P
# CLI
mkdir cli; x platforms/cli-and-automation.md go 'package main' > cli/main.go; (cd cli; go mod init x 2>/dev/null; go vet . && go build -o ../mycli .)
[ "$(./mycli --json 2>/dev/null | python3 -c 'import json,sys;print(json.load(sys.stdin)["status"])')" = ok ]; ok $? "cli: json on stdout"
./mycli --json > /dev/full 2>/dev/null; [ $? = 1 ]; ok $? "cli: a failed write exits 1"
./mycli > /dev/full 2>/dev/null; [ $? = 1 ]; ok $? "cli: a failed write in text mode exits 1"
# Rollback script with stubs
x operations/rollback-and-deployment-safety.md bash CURRENT_DIGEST | sed "s#/srv/app#$tmp/app#g" > deploy.sh; mkdir app bin
echo '#!/bin/sh
echo "$API_IMAGE" >> calls; case "$BROKEN" in *"${API_IMAGE##*@}"*) exit 1;; esac' > bin/docker; printf '#!/bin/sh\nexit 0\n' > bin/curl; chmod +x bin/*
d() { : > calls; PATH="$tmp/bin:$PATH" BROKEN="$1" bash deploy.sh "$2" 2>err; echo $?; }
echo v1 > app/CURRENT_DIGEST
[ "$(d '' v2)" = 0 ] && [ "$(cat app/CURRENT_DIGEST)" = v2 ]; ok $? "deploy: success records the digest"
[ "$(d v3 v3)" = 1 ] && [ "$(cat app/CURRENT_DIGEST)" = v2 ] && tail -1 calls | grep '@v2' >/dev/null; ok $? "deploy: a failed release restores v2 and exits 1"
[ "$(d 'v3 v2' v3)" = 2 ] && grep 'ROLLBACK FAILED' err >/dev/null; ok $? "deploy: a failed rollback exits 2 and says so"
rm app/CURRENT_DIGEST; [ "$(d '' v2)" = 1 ] && [ ! -s calls ]; ok $? "deploy: without a recorded digest nothing is started"
# Partial apply
mkdir tf; cat > tf/main.tf <<'T'
variable "fail" { default = "1" }
resource "terraform_data" "a" {}
resource "terraform_data" "b" {
  depends_on = [terraform_data.a]
  provisioner "local-exec" { command = "exit ${var.fail}" }
}
resource "terraform_data" "c" { depends_on = [terraform_data.b] }
T
( cd tf; "$TOFU" init >/dev/null && ! "$TOFU" apply -auto-approve >/dev/null 2>&1; "$TOFU" show -no-color | grep -E '^# ' ; "$TOFU" plan -no-color -var fail=0 | grep -E 'must be|will be|Plan:' ) > tf.txt
sed 's/^/     /' tf.txt; grep 'Plan: 2 to add, 0 to change, 1 to destroy' tf.txt >/dev/null; ok $? "tofu: the next plan replaces the tainted resource, creates the third, leaves the first"
