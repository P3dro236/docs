// Second set of article blocks. usage and requirements: see snippets.mjs, plus npm i react@19 react-dom@19 and Playwright with Chromium.
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";
import { EventEmitter } from "node:events";
import assert from "node:assert/strict";
const root = process.argv[2], cwd = process.cwd(), require = createRequire(cwd + "/x.js");
const esbuild = require("esbuild"), pg = require("pg"); mkdirSync(cwd + "/gen2", { recursive: true });
const block = (a, lang, marker) => [...readFileSync(`${root}/knowledge/${a}`, "utf8").matchAll(new RegExp("^```" + lang + "\\n([\\s\\S]*?)^```", "gm"))]
  .map((m) => m[1]).find((b) => b.includes(marker)) ?? assert.fail(`${a}: no block with ${marker}`);
const load = async (name, src) => { writeFileSync(`${cwd}/gen2/${name}.mjs`, esbuild.transformSync(src, { loader: "ts", format: "esm" }).code); return import(pathToFileURL(`${cwd}/gen2/${name}.mjs`)); };
let failed = 0;
const test = async (n, f) => { try { await f(); console.log("PASS", n); } catch (e) { failed++; console.log("FAIL", n, "|", e.message); } };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const { runBoundedAgent } = await load("agent", "const truncateAndRedact = (s, n) => String(s).slice(0, n);\n" + block("ai/agents-and-harnesses.md", "typescript", "runBoundedAgent"));
const agent = async (results, limits = {}) => {
  let i = 0; const seen = [];
  const ctx = { allowedTools: [], isMutating: () => false, executeSandboxed: async () => results[i++],
    llm: { complete: async ({ messages, signal }) => { seen.push(structuredClone(messages)); assert.ok(signal); return { usage: { costUsd: 0.1 }, text: "t", toolCalls: i < results.length ? [{ id: "c" + i, name: "x", args: {} }] : [] }; } } };
  return { r: await runBoundedAgent("g", { maxSteps: 10, maxCostUsd: 5, timeoutMs: 1000, ...limits }, ctx), seen };
};
const bad = { ok: false, errorCode: "E", output: "" }, good = { ok: true, output: "" };
await test("agent: two failures separated by a success do not escalate", async () => assert.equal((await agent([bad, good, bad, good])).r.status, "completed"));
await test("agent: two consecutive failures escalate", async () => assert.equal((await agent([bad, bad])).r.status, "escalate_thrashing"));
await test("agent: each tool result follows an assistant turn", async () => assert.deepEqual((await agent([good])).seen[1].map((m) => m.role), ["user", "assistant", "tool"]));

const { completeWithFallback } = await load("fallback", block("ai/provider-adapters-routing-and-fallback.md", "typescript", "completeWithFallback"));
await test("fallback: eligible errors move on; a programming error and an empty chain surface", async () => {
  const fail = (e) => ({ complete: async () => { throw e; } }), ok = { complete: async () => "ok" };
  assert.equal(await completeWithFallback([fail({ kind: "timeout" }), ok], {}), "ok");
  await assert.rejects(completeWithFallback([fail(new TypeError("bug")), ok], {}), /bug/);
  await assert.rejects(completeWithFallback([], {}), /No provider/);
});

const { translateLegacyOrder } = await load("acl", block("architecture/ddd-and-bounded-contexts.md", "typescript", "translateLegacyOrder"));
await test("legacy amounts: exact cents; empty, hex, exponent and three decimals are refused", () => {
  const f = (s) => translateLegacyOrder({ ord_num: "1", amt_str: s, curr_cd: 986 }).totalCents;
  assert.deepEqual(["19.99", "7", "0.5", " 1.10 "].map(f), [1999, 700, 50, 110]);
  for (const s of ["", " ", "0x10", "1e3", "1.005", "-1", "1,50"]) assert.throws(() => f(s), s);
});

const { PluginKernel } = await load("plugin", block("architecture/microservices-serverless-and-plugins.md", "typescript", "PluginKernel"));
await test("plugin: the caller is released when a plugin ignores its signal", async () => {
  const k = new PluginKernel(), p = (id, execute) => k.register({ id, apiVersion: "1.0", capabilities: [], execute });
  p("fast", async () => ({ a: 1 })); p("stuck", () => new Promise(() => {}));
  assert.deepEqual(await k.invoke("fast", {}, 50), { a: 1 });
  const alive = setInterval(() => {}, 100); await assert.rejects(k.invoke("stuck", {}, 50), { name: "TimeoutError" }); clearInterval(alive);
});

const cur = await load("cursor", block("backend/error-contracts-validation-and-pagination.md", "typescript", "encodeCursor"));
await test("cursor: round trip keeps microseconds; garbage gives null", () => {
  const c = "2026-12-21 10:00:00.123456+00"; assert.deepEqual(cur.decodeCursor(cur.encodeCursor(c, "7")), { createdAt: c, id: "7" });
  for (const g of ["", "x", "bnVsbA", Buffer.from('{"c":1}').toString("base64url")]) assert.equal(cur.decodeCursor(g), null);
});

const { handleInvoiceStream } = await load("sse", block("backend/realtime-websockets-sse-and-mqtt.md", "typescript", "handleInvoiceStream"));
await test("sse: an event published during the replay arrives once; close releases the subscription", async () => {
  const log = [{ id: "1" }, { id: "2" }], subs = new Set();
  const publish = (id) => { log.push({ id }); subs.forEach((f) => f(id, "e", {})); };
  const bus = { subscribe: (_t, f) => { subs.add(f); return () => subs.delete(f); },
    replaySince: async (_t, last, send) => { const snap = log.filter((e) => e.id > last); publish("3"); await sleep(5); snap.forEach((e) => send(e.id, "e", {})); return last !== "0"; } };
  const req = Object.assign(new EventEmitter(), { headers: { "last-event-id": "1" } });
  const res = { out: "", writeHead() {}, write(s) { this.out += s; }, end() { this.writableEnded = true; } };
  await handleInvoiceStream(req, res, bus, "t"); publish("4");
  assert.deepEqual([...res.out.matchAll(/^id: (.)/gm)].map((m) => m[1]), ["2", "3", "4"]);
  req.emit("close"); assert.equal(subs.size, 0); assert.ok(res.writableEnded); assert.ok(!res.out.includes("resync"));
  const late = Object.assign(new EventEmitter(), { headers: { "last-event-id": "0" } }), r2 = { ...res, out: "", writableEnded: false };
  await handleInvoiceStream(late, r2, bus, "t"); late.emit("close"); assert.ok(r2.out.includes("event: resync"));
});

const { cachedFetch } = await load("cache", block("data/caching-in-memory-and-key-value.md", "typescript", "cachedFetch"));
await test("cache: one load for concurrent callers; a cache outage does not fail the request", async () => {
  let n = 0; const loader = async () => { n++; await sleep(5); return { v: 1 }; }, store = new Map();
  const up = { get: async (k) => store.get(k) ?? null, set: async (k, v) => void store.set(k, v) }, down = { get: async () => { throw 1; }, set: async () => { throw 1; } };
  await Promise.all(Array.from({ length: 5 }, () => cachedFetch(up, "t", "r", 60, loader))); assert.equal(n, 1);
  assert.deepEqual(await cachedFetch(up, "t", "r", 60, loader), { v: 1 }); assert.equal(n, 1);
  assert.deepEqual(await cachedFetch(down, "t", "r2", 60, loader), { v: 1 });
});

const db = new pg.Client({ host: "localhost", port: 5517, user: "postgres", password: "x" }); await db.connect();
await db.query("DROP SCHEMA IF EXISTS snip2 CASCADE; CREATE SCHEMA snip2; SET search_path = snip2");
await test("fencing: first write, repeated writes of one term, a new term, then a stale leader", async () => {
  const [ddl, upsert] = block("platforms/distributed-systems.md", "sql", "fencing_token").split(/-- Accept the current[^\n]*\n/);
  await db.query(ddl); const w = async (t) => (await db.query(upsert, ["r", { t }, t])).rowCount;
  assert.deepEqual([await w(5), await w(5), await w(6), await w(5), await w(6)], [1, 1, 1, 0, 1]);
});
await test("migration: validation in its own transaction holds no ACCESS EXCLUSIVE lock; in one file it does", async () => {
  const sql = block("data/migrations-and-seeds.md", "sql", "0014_expand"), [a, b] = sql.split("-- 0015_validate");
  const locks = async () => (await db.query("SELECT mode FROM pg_locks WHERE relation = 'invoices'::regclass AND pid = pg_backend_pid()")).rows.map((r) => r.mode);
  await db.query("CREATE TABLE invoices (id int); INSERT INTO invoices VALUES (1)");
  await db.query("BEGIN"); await db.query(a); await db.query("--" + b); assert.ok((await locks()).includes("AccessExclusiveLock")); await db.query("ROLLBACK");
  await db.query("BEGIN"); await db.query(a); await db.query("COMMIT");
  await db.query("BEGIN"); await db.query("--" + b); assert.ok(!(await locks()).includes("AccessExclusiveLock")); await db.query("COMMIT");
});
await test("rls: the table owner is filtered only with FORCE", async () => {
  await db.query("CREATE FUNCTION snip2.uuidv7() RETURNS uuid LANGUAGE sql AS 'SELECT gen_random_uuid()'"); // PostgreSQL 17 has no uuidv7()
  await db.query("DROP ROLE IF EXISTS snip_owner; CREATE ROLE snip_owner; GRANT ALL ON SCHEMA snip2 TO snip_owner; SET ROLE snip_owner");
  await db.query(block("data/postgres.md", "sql", "jobs_tenant_isolation"));
  await db.query("RESET ROLE; INSERT INTO jobs (tenant_id, payload) VALUES (gen_random_uuid(), '{}'); SET ROLE snip_owner");
  assert.equal((await db.query("SELECT 1 FROM jobs")).rowCount, 0);
  await db.query("ALTER TABLE jobs NO FORCE ROW LEVEL SECURITY"); assert.equal((await db.query("SELECT 1 FROM jobs")).rowCount, 1); await db.query("RESET ROLE");
});
await db.query("DROP SCHEMA snip2 CASCADE; DROP ROLE IF EXISTS snip_owner"); await db.end();

await test("react: a rejected name stays in the field after the action", async () => {
  writeFileSync(cwd + "/gen2/form.tsx", block("frontend/react.md", "tsx", "RenameProjectForm") +
    `\nimport { createRoot } from "react-dom/client";\ncreateRoot(document.getElementById("r")!).render(<RenameProjectForm initialName="Old name" onRename={async (n) => { if (n === "boom") throw 1; }} />);`);
  const js = esbuild.buildSync({ entryPoints: [cwd + "/gen2/form.tsx"], bundle: true, write: false, jsx: "automatic", define: { "process.env.NODE_ENV": '"production"' } }).outputFiles[0].text;
  const { chromium } = createRequire("/usr/lib/x.js")("playwright"); const browser = await chromium.launch(); const page = await browser.newPage();
  await page.setContent('<div id="r"></div>'); await page.addScriptTag({ content: js });
  const input = page.getByLabel("Project name"), save = page.getByRole("button");
  await input.fill("x"); await save.click(); await page.getByRole("alert").waitFor(); assert.equal(await input.inputValue(), "x");
  await input.fill("boom"); await save.click(); await page.getByText("Could not save").waitFor(); assert.equal(await input.inputValue(), "boom");
  await input.fill("New name"); await save.click(); await page.getByRole("alert").waitFor({ state: "detached" }); assert.equal(await input.inputValue(), "New name");
  await browser.close();
});
console.log(failed ? `${failed} FAILED` : "all passed"); process.exit(failed ? 1 : 0);
