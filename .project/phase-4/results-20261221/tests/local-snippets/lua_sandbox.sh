#!/usr/bin/env bash
# usage: lua_sandbox.sh REPO_ROOT   (needs lua5.4 or LUA=...)
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); tmp=$(mktemp -d)
python3 "$here/../extract.py" "$1/knowledge/languages/lua.md" lua run_sandboxed > "$tmp/t.lua"
cat >> "$tmp/t.lua" <<'L'
local bytecode = string.dump(function() return 1 end)
local function check(name, ok) print((ok and "PASS " or "FAIL ") .. name); if not ok then failed = true end end
local ok, v = run_sandboxed("return math.max(2, 3)"); check("normal script returns its value", ok and v == 3)
ok, v = run_sandboxed("while true do end"); check("infinite loop stops: " .. tostring(v), not ok and v == "instruction quota exceeded")
ok, v = run_sandboxed("return os.time()"); check("os is unreachable", not ok)
ok, v = run_sandboxed(bytecode); check("bytecode is refused", ok == nil)
ok, v = run_sandboxed("return ('x'):rep(10)"); check("rep is unreachable through string literals", not ok)
ok, v = run_sandboxed("return ('ab'):upper()"); check("allowed string methods work", ok and v == "AB")
ok, v = run_sandboxed("local s = 'x' for i = 1, 25 do s = s .. s end return #s")
check("LIMIT: 25 concatenations still reach " .. tostring(v) .. " bytes", ok and v == 2 ^ 25)
os.exit(failed and 1 or 0)
L
"${LUA:-lua5.4}" "$tmp/t.lua"
