#!/usr/bin/env bash
# Rust, Python, OpenSSH, pg_restore and workflow blocks. usage: system.sh REPO_ROOT
# Needs cargo's rustc, openssh-server, Docker container pg17 (see ../README.md), actionlint, systemd-analyze. Run as root in a disposable machine.
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$1" && pwd); tmp=$(mktemp -d); cd "$tmp"
x() { python3 "$here/../extract.py" "$root/knowledge/$1" "$2" "$3"; }
ok() { if [ "$1" = 0 ]; then echo "PASS $2"; else echo "FAIL $2"; fi; }
{ x languages/rust.md rust BillingError; echo '#[test] fn t() { let m = |c| Money::new(c, *b"BRL").unwrap(); assert_eq!(m(1).checked_add(m(2)), Ok(m(3))); assert_eq!(m(i64::MAX).checked_add(m(1)), Err(BillingError::Overflow)); assert!(m(1).checked_add(Money::new(1, *b"USD").unwrap()).is_err()); }'; } > money.rs
rustc --edition 2024 --test -A dead_code money.rs -o money 2>&1 | grep -E '^error' ; ./money >/dev/null; ok $? "rust money: overflow is an error"
{ x platforms/audio-dsp-and-midi.md rust GainProcessor; echo '#[test] fn t() { let ui = Arc::new(AtomicU32::new(1f32.to_bits())); let mut p = GainProcessor { target_bits: ui.clone(), current_gain: 0.0, coeff: 0.5 }; let mut b = [0.5f32; 64]; p.process_block(&mut b); ui.store(f32::NAN.to_bits(), Ordering::Relaxed); p.process_block(&mut b); ui.store(1f32.to_bits(), Ordering::Relaxed); let mut b = [0.5f32; 64]; p.process_block(&mut b); assert!((b[63] - 0.5).abs() < 1e-3); }'; } > gain.rs
rustc --edition 2024 --test gain.rs -o gain 2>&1 | grep -E '^error'; ./gain >/dev/null; ok $? "audio gain: the UI thread can write, and a NaN target does not mute the output for good"
x languages/c-and-cpp.md cpp parse_header > h.cpp; echo 'int main(){ const uint8_t b[]={0xA5,1,2,3}; auto r=parse_header(b); return !(r && r->payload_len==515 && !parse_header({})); }' >> h.cpp
g++ -std=c++23 -Wall -Wextra -Werror h.cpp -o h && ./h; ok $? "c++ header parser compiles without warnings"
{ x data/object-storage-and-flat-files.md python atomic_write_bytes; cat <<'P'
p = "cfg"; open(p, "w").write("old"); os.chmod(p, 0o640); atomic_write_bytes(p, b"new")
assert open(p).read() == "new" and stat.S_IMODE(os.stat(p).st_mode) == 0o640
atomic_write_bytes("fresh", b"1"); assert [f for f in os.listdir(".") if f.startswith(".tmp-")] == []
P
} > w.py; python3 w.py; ok $? "atomic write keeps the file mode and leaves no temporary file"
{ x ai/fine-tuning.md python validate_sft_split; echo 'json.dump({"messages":[{"role":"user","content":"a"},{"role":"assistant","content":None}]}, open("a.jsonl","w")); json.dump({"messages":[{"role":"user","content":"b"},{"role":"assistant","content":"c"}]}, open("b.jsonl","w")); assert validate_sft_split("a.jsonl","b.jsonl")["leakage"] == 0'; } > f.py; python3 f.py; ok $? "dataset check accepts a null content field"
# OpenSSH precedence, with the article's file content
python3 -c "import re,sys,yaml;t=yaml.safe_load(sys.stdin);print(t[0]['ansible.builtin.copy']['content'])" < <(x operations/iac-terraform-and-ansible.md yaml ssh.yml) > hard.conf
ssh-keygen -q -t ed25519 -N '' -f hk; mkdir -p d /run/sshd; echo 'PasswordAuthentication yes' > d/50-cloud-init.conf; printf 'HostKey %s/hk\nInclude %s/d/*.conf\n' "$tmp" "$tmp" > sshd_config
cp hard.conf d/99-hardening.conf; echo "     99- prefix: $(/usr/sbin/sshd -T -f sshd_config | grep '^passwordauthentication')"
/usr/sbin/sshd -T -f sshd_config | grep '^passwordauthentication yes' >/dev/null; ok $? "defect reproduced: the 99- file loses to 50-cloud-init.conf"
mv d/99-hardening.conf d/00-hardening.conf; /usr/sbin/sshd -T -f sshd_config | grep '^passwordauthentication no' >/dev/null; ok $? "the 00- file wins"
# Restore drill
x security/backups-dr-and-incident-response.md bash ISOLATED_DRILL > drill.sh
q() { docker exec -i -e PGPASSWORD=x pg17 psql -U postgres -qAt "$@"; }
for d in src drill; do q -c "DROP DATABASE IF EXISTS snip_$d" -c "CREATE DATABASE snip_$d" 2>/dev/null; done
q -d snip_src -c "CREATE TABLE users (id int); CREATE TABLE ledger_entries (created_at timestamptz); INSERT INTO users VALUES (1); INSERT INTO ledger_entries VALUES (now())"
drill() { docker exec pg17 pg_dump -U postgres -Fc -f /tmp/latest.dump snip_src; docker cp -q drill.sh pg17:/tmp/drill.sh; docker exec -w /tmp -e ISOLATED_DRILL_DB_URL=postgresql://postgres:x@localhost/snip_drill pg17 bash drill.sh >/dev/null 2>&1; }
drill; ok $? "restore drill passes on fresh data"
q -d snip_src -c "UPDATE ledger_entries SET created_at = now() - interval '3 days'"; drill; [ $? != 0 ]; ok $? "restore drill fails on stale data"
q -d snip_src -c "DELETE FROM users"; drill; [ $? != 0 ]; ok $? "restore drill fails on an empty table"
for d in src drill; do q -c "DROP DATABASE snip_$d"; done
mkdir -p .github/workflows; x operations/ci-cd-and-github-actions.md yaml ci-cd.yml | sed 's/PIN_FULL_COMMIT_SHA/0000000000000000000000000000000000000000/' > .github/workflows/c.yml
"${ACTIONLINT:-actionlint}" .github/workflows/c.yml; ok $? "ci-cd workflow passes actionlint"
x operations/linux-vps-and-home-server.md ini pg-backup > pg-backup.service; sed -i 's#^User=.*#User=root#; s#/usr/local/bin/run-pg-backup.sh#/bin/true#' pg-backup.service
systemd-analyze verify ./pg-backup.service 2>&1 | grep -i 'pg-backup'; [ "${PIPESTATUS[1]}" != 0 ]; ok $? "systemd unit verifies"
