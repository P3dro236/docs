// Runs code blocks taken from the current articles. usage: node snippets.mjs REPO_ROOT
// Needs, in the working directory: npm i pg pino express esbuild typescript @types/node @types/pg @types/express
// and PostgreSQL 17 on localhost:5517 (user postgres, password x).
import { readFileSync, writeFileSync, mkdirSync, rmSync } from "node:fs";
import { spawn, execFileSync } from "node:child_process";
import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";
import http from "node:http";
import assert from "node:assert/strict";
const root = process.argv[2], cwd = process.cwd(), require = createRequire(cwd + "/x.js");
const esbuild = require("esbuild"), pg = require("pg");
rmSync(cwd + "/gen", { recursive: true, force: true }); mkdirSync(cwd + "/gen");

const block = (article, lang, marker) =>
  [...readFileSync(`${root}/knowledge/${article}`, "utf8").matchAll(new RegExp("^```" + lang + "\\n([\\s\\S]*?)^```", "gm"))]
    .map((m) => m[1]).find((b) => b.includes(marker)) ?? assert.fail(`${article}: no block with ${marker}`);
async function load(name, source) {
  writeFileSync(`${cwd}/gen/${name}.ts`, source);
  writeFileSync(`${cwd}/gen/${name}.mjs`, esbuild.transformSync(source, { loader: "ts", format: "esm" }).code);
  return import(pathToFileURL(`${cwd}/gen/${name}.mjs`));
}
let failed = 0;
async function test(name, fn) {
  try { await fn(); console.log("PASS", name); } catch (e) { failed++; console.log("FAIL", name, "|", e.message); }
}

// GAP-023
const { Money, InvoiceAggregate } = await load("money", block("architecture/domain-model-and-transaction-script.md", "typescript", "class Money"));
await test("money: rejects unsafe, fractional and negative values", () => {
  for (const v of [2 ** 53 + 2, 1.5, -1, NaN]) assert.throws(() => Money.of(v, "BRL"));
});
await test("money: an overflowing sum is rejected", () =>
  assert.throws(() => Money.of(Number.MAX_SAFE_INTEGER, "BRL").add(Money.of(1, "BRL"))));
await test("invoice aggregate: void only once, never when paid", () => {
  const inv = new InvoiceAggregate("1", "open", Money.of(1, "BRL"), 1);
  inv.voidInvoice(); assert.throws(() => inv.voidInvoice());
  assert.throws(() => new InvoiceAggregate("1", "paid", Money.of(1, "BRL"), 1).voidInvoice());
});

// GAP-035
const { authorizeInvoice } = await load("policy", block("security/authorization-and-access-control.md", "typescript", "authorizeInvoice"));
await test("policy: tenant, permission and state matrix", () => {
  const actor = (t, ...p) => ({ id: "a", tenantId: t, permissions: new Set(p) });
  const inv = (status) => ({ id: "i", tenantId: "t1", ownerId: "o", status });
  assert.equal(authorizeInvoice(actor("t1", "invoice:void"), "invoice:void", inv("open")), true);
  for (const s of ["paid", "void"]) assert.equal(authorizeInvoice(actor("t1", "invoice:void"), "invoice:void", inv(s)), false);
  assert.equal(authorizeInvoice(actor("t2", "invoice:void"), "invoice:void", inv("open")), false);
  assert.equal(authorizeInvoice(actor("t1", "invoice:read"), "invoice:void", inv("open")), false);
});

const cfg = { host: "localhost", port: 5517, user: "postgres", password: "x" };
const pool = new pg.Pool({ ...cfg, max: 2 });
await pool.query("DROP SCHEMA IF EXISTS snip CASCADE; CREATE SCHEMA snip; DROP ROLE IF EXISTS moderation_app; DROP ROLE IF EXISTS moderation_purge");
pool.on("connect", (c) => c.query("SET search_path = snip"));
await pool.query("SET search_path = snip");

await test("invoice void: conditional update succeeds once under a race", async () => {
  await pool.query("CREATE TABLE invoices (id int, tenant_id int, status text); INSERT INTO invoices VALUES (1, 1, 'open')");
  const sql = block("security/authorization-and-access-control.md", "sql", "UPDATE invoices");
  const r = await Promise.all([1, 2, 3, 4].map(() => pool.query(sql, [1, 1])));
  assert.equal(r.reduce((n, x) => n + x.rowCount, 0), 1);
});

// GAP-026
const txSource = `import type { Pool as PgPool, PoolClient as PgClient } from "pg";\n` +
  block("data/transactions-and-isolation.md", "typescript", "withSerializableTx");
const { withSerializableTx } = await load("tx", txSource);
await test("serializable: 1-connection pool stays available during the backoff", async () => {
  const one = new pg.Pool({ ...cfg, max: 1 });
  let calls = 0, idleDuringBackoff = false;
  const run = withSerializableTx(one, async () => {
    if (++calls < 4) { setTimeout(() => { idleDuringBackoff ||= one.idleCount === 1; }, 5); throw Object.assign(new Error("x"), { code: "40001" }); }
    return "ok";
  });
  const random = Math.random; Math.random = () => 0.9;
  try { assert.equal(await run, "ok"); } finally { Math.random = random; }
  assert.equal(calls, 4); assert.ok(idleDuringBackoff); await one.end();
});
await test("serializable: write skew is prevented and the loser retries", async () => {
  await pool.query("CREATE TABLE oncall (id int, on_shift bool); INSERT INTO oncall VALUES (1, true), (2, true)");
  let runs = 0; const barrier = []; const gate = new Promise((r) => barrier.push(r));
  const leave = (id) => withSerializableTx(pool, async (tx) => {
    const { rows } = await tx.query("SELECT count(*)::int n FROM oncall WHERE on_shift");
    if (++runs === 2) barrier[0](); await gate;
    if (rows[0].n < 2) return "refused";
    await tx.query("UPDATE oncall SET on_shift = false WHERE id = $1", [id]); return "left";
  });
  assert.deepEqual((await Promise.all([leave(1), leave(2)])).sort(), ["left", "refused"]); assert.ok(runs >= 3);
});
await test("serializable: a broken connection is discarded", async () => {
  const one = new pg.Pool({ ...cfg, max: 1 }); one.on("error", () => {});
  await assert.rejects(withSerializableTx(one, async (tx) => {
    tx.on("error", () => {});
    const { rows } = await tx.query("SELECT pg_backend_pid() p");
    await pool.query("SELECT pg_terminate_backend($1)", [rows[0].p]); await new Promise((r) => setTimeout(r, 100));
    await tx.query("SELECT 1");
  }));
  assert.equal((await one.query("SELECT 1 a")).rows[0].a, 1); await one.end();
});

// GAP-024
await test("idempotency DDL loads; opposite transfers complete with ordered locks", async () => {
  await pool.query(block("data/concurrency-locks-and-idempotency.md", "sql", "idempotency_keys"));
  await pool.query("CREATE TABLE accounts (id int PRIMARY KEY, balance_cents bigint); INSERT INTO accounts VALUES (1, 1000), (2, 1000)");
  const move = async (from, to) => {
    const c = await pool.connect();
    try {
      await c.query("BEGIN");
      await c.query("SELECT id, balance_cents FROM accounts WHERE id IN ($1, $2) ORDER BY id ASC FOR UPDATE", [from, to]);
      await c.query("UPDATE accounts SET balance_cents = balance_cents - 1 WHERE id = $1", [from]);
      await c.query("UPDATE accounts SET balance_cents = balance_cents + 1 WHERE id = $1", [to]);
      await c.query("COMMIT");
    } finally { c.release(); }
  };
  await Promise.all(Array.from({ length: 200 }, (_, i) => (i % 2 ? move(1, 2) : move(2, 1))));
  assert.deepEqual((await pool.query("SELECT balance_cents::int b FROM accounts ORDER BY id")).rows, [{ b: 1000 }, { b: 1000 }]);
});

// GAP-025
await test("retention: DDL loads; an expired row exists until cleanup but is not readable", async () => {
  await pool.query(block("data/retention-and-sync.md", "sql", "webhook_deliveries"));
  await pool.query("CREATE TABLE sessions (id int, expires_at timestamptz); INSERT INTO sessions VALUES (1, now() - interval '1 second')");
  assert.equal((await pool.query("SELECT 1 FROM sessions WHERE id = 1")).rowCount, 1);
  assert.equal((await pool.query("SELECT 1 FROM sessions WHERE id = 1 AND expires_at > now()")).rowCount, 0);
});

// GAP-039
await test("moderation evidence: append-only for the app, early purge refused, due purge allowed", async () => {
  await pool.query(block("products/consumer-and-social.md", "sql", "moderation_reports"));
  await pool.query("GRANT USAGE ON SCHEMA snip TO moderation_app, moderation_purge");
  const as = async (role, sql) => {
    const c = await pool.connect();
    try { await c.query("BEGIN; SET LOCAL ROLE " + role); const r = await c.query(sql); await c.query("COMMIT"); return r.rowCount; }
    catch (e) { await c.query("ROLLBACK"); throw e; } finally { c.release(); }
  };
  const insert = (id, created, purge) => `INSERT INTO moderation_reports (id, reporter_id, target_type, target_id, reason_code, content_snapshot, created_at, purge_after)
    VALUES ('00000000-0000-0000-0000-00000000000${id}', gen_random_uuid(), 'post', gen_random_uuid(), 'spam', '{"t":"x"}', ${created}, ${purge})`;
  await as("moderation_app", insert(1, "now()", "now() + interval '30 days'"));
  await as("moderation_app", insert(2, "now() - interval '60 days'", "now() - interval '1 day'"));
  assert.equal(await as("moderation_app", "UPDATE moderation_reports SET status = 'actioned'"), 2);
  for (const sql of ["UPDATE moderation_reports SET content_snapshot = '{}'", "UPDATE moderation_reports SET purge_after = now()", "DELETE FROM moderation_reports"])
    await assert.rejects(as("moderation_app", sql), /permission denied/);
  await assert.rejects(as("moderation_purge", "DELETE FROM moderation_reports"), /under retention/);
  await assert.rejects(as("moderation_purge", "TRUNCATE moderation_reports"), /permission denied/);
  assert.equal(await as("moderation_purge", "DELETE FROM moderation_reports WHERE purge_after <= now()"), 1);
});
await pool.query("DROP SCHEMA snip CASCADE; DROP ROLE moderation_app; DROP ROLE moderation_purge"); await pool.end();

// GAP-040
await test("logger: allowlist drops unknown fields; redaction covers root plus three levels only", () => {
  writeFileSync(cwd + "/gen/logger.ts", block("quality/observability-and-logging.md", "typescript", "import pino"));
  writeFileSync(cwd + "/gen/logger.mjs", esbuild.transformSync(readFileSync(cwd + "/gen/logger.ts", "utf8"), { loader: "ts" }).code);
  writeFileSync(cwd + "/gen/logger-use.mjs", `import { logger, logRequest } from "./logger.mjs"; const S = "s3cr3t";
    logger.info({ password: S, token: S }); logger.info({ a: { password: S } }); logger.info({ req: { body: { user: { password: S } } } });
    logger.info({ req: { headers: { authorization: S, cookie: S, "set-cookie": S } } });
    logRequest({ status: 200, route: "/v1/x/:id", password: S, body: { deep: S } });
    logger.info({ a: { b: { c: { d: { password: S } } } } }); logger.info("url ?token=" + S);`);
  const lines = execFileSync("node", [cwd + "/gen/logger-use.mjs"], { encoding: "utf8" }).trim().split("\n");
  assert.equal(lines.length, 7);
  lines.slice(0, 5).forEach((l, i) => assert.ok(!l.includes("s3cr3t"), `line ${i} leaked: ${l}`));
  assert.ok(lines[4].includes('"status":200') && !lines[4].includes("body"));
  assert.ok(lines[5].includes("s3cr3t") && lines[6].includes("s3cr3t"), "documented limits no longer hold; update the article");
});

// GAP-031
await test("shutdown: readiness fails first, active request finishes, process exits 0", async () => {
  const src = block("operations/monitoring-and-health-checks.md", "typescript", "LB_DRAIN_MS").replace("5_000", "500");
  writeFileSync(cwd + "/gen/health.ts", `import express from "express";\nconst app = express();\nlet dbUp = true;\nconst db = { queryWithTimeout: async (_q: string, _ms: number) => { if (!dbUp) throw new Error("down"); }, end: async () => console.log("db closed") };\n` +
    `app.get("/slow", (_q, r) => { setTimeout(() => r.send("done"), 1500); });\napp.get("/dbdown", (_q, r) => { dbUp = false; r.send("x"); });\napp.get("/dbup", (_q, r) => { dbUp = true; r.send("x"); });\n` + src);
  writeFileSync(cwd + "/gen/health.mjs", esbuild.transformSync(readFileSync(cwd + "/gen/health.ts", "utf8"), { loader: "ts" }).code);
  const child = spawn("node", [cwd + "/gen/health.mjs"]); let out = ""; child.stdout.on("data", (d) => (out += d));
  const agent = new http.Agent({ keepAlive: true });
  const get = (path) => new Promise((ok, no) => http.get({ port: 3000, path, agent }, (r) => { let b = ""; r.on("data", (d) => (b += d)).on("end", () => ok([r.statusCode, b])); }).on("error", no));
  for (let i = 0; i < 50; i++) { try { await get("/livez"); break; } catch { await new Promise((r) => setTimeout(r, 100)); } }
  assert.equal((await get("/readyz"))[0], 200);
  await get("/dbdown"); assert.equal((await get("/readyz"))[0], 503); assert.equal((await get("/livez"))[0], 200); await get("/dbup");
  const slow = get("/slow"); await new Promise((r) => setTimeout(r, 100));
  const exit = new Promise((r) => child.on("exit", (code, sig) => r([code, sig]))); const t0 = Date.now(); child.kill("SIGTERM");
  await new Promise((r) => setTimeout(r, 100)); assert.equal((await get("/readyz"))[0], 503); assert.equal((await get("/livez"))[0], 200);
  await new Promise((r) => setTimeout(r, 700)); await assert.rejects(get("/livez"), /ECONNREFUSED|ECONNRESET/);
  assert.deepEqual(await slow, [200, "done"]); assert.deepEqual(await exit, [0, null]); assert.ok(out.includes("db closed"));
  const ms = Date.now() - t0; console.log(`     exited after ${ms} ms`); assert.ok(ms < 3000, "waited for an idle keep-alive socket");
});

await test("tsc --strict accepts every extracted TypeScript block", () => {
  execFileSync("npx", ["tsc", "--noEmit", "--strict", "--skipLibCheck", "--target", "es2023", "--module", "nodenext", "--types", "node",
    ...["money", "policy", "tx", "logger", "health"].map((n) => `gen/${n}.ts`)], { encoding: "utf8", stdio: "pipe" });
});
console.log(failed ? `${failed} FAILED` : "all passed"); process.exit(failed ? 1 : 0);
