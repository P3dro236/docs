// Synthetic API for the suite published in appsec-audit-vectors.md. DEFECT=<name> disables one control.
import http from "node:http";
import { createHmac, timingSafeEqual } from "node:crypto";
import type { AddressInfo } from "node:net";

const defect = process.env.DEFECT;
const off = (name: string) => defect === name;
const KEY = "synthetic-key";
export const QUOTA = 3;
const b64 = (v: unknown) => Buffer.from(typeof v === "string" ? v : JSON.stringify(v)).toString("base64url");
const sign = (data: string) => createHmac("sha256", KEY).update(data).digest("base64url");
const now = Math.floor(Date.now() / 1000);
const token = (claims: object, alg = "HS256") => {
  const data = `${b64({ alg })}.${b64({ sub: "u-a", tenant: "a", aud: "api", exp: now + 600, ...claims })}`;
  return `${data}.${alg === "none" ? "" : sign(data)}`;
};
const good = token({});
export const tokens = {
  tenantA: good,
  tenantB: token({ sub: "u-b", tenant: "b" }),
  altered: good.slice(0, -4) + (good.endsWith("AAAA") ? "BBBB" : "AAAA"),
  algNone: token({}, "none"),
  expired: token({ exp: now - 60 }),
  wrongAudience: token({ aud: "other" }),
};

const db = {
  invoices: { "a-1": { tenant: "a", status: "open" } } as Record<string, { tenant: string; status: string }>,
  users: { "u-a": { displayName: "A", role: "user" }, "u-b": { displayName: "B", role: "user" } } as Record<string, any>,
  refunds: [] as string[], jobs: [] as string[], webhooks: [] as string[],
};
let internalHits = 0;
const listen = (h: http.RequestListener) => new Promise<number>((done) => {
  const s = http.createServer(h).listen(0, "127.0.0.1", () => done((s.address() as AddressInfo).port)); s.unref();
});
const internalPort = await listen((_q, r) => { internalHits++; r.end(); });
const redirectPort = await listen((_q, r) => { r.writeHead(302, { location: `http://127.0.0.1:${internalPort}/` }).end(); });
export const urls = { internal: `http://127.0.0.1:${internalPort}/`, redirectToInternal: `http://localhost:${redirectPort}/` };

function claims(header = ""): any {
  const [h, p, s] = header.replace("Bearer ", "").split(".");
  const { alg } = JSON.parse(Buffer.from(h, "base64url").toString());
  const want = Buffer.from(sign(`${h}.${p}`)), have = Buffer.from(s ?? "");
  const valid = want.length === have.length && timingSafeEqual(want, have);
  if (alg === "none" ? !off("alg-none") : !valid && !off("signature")) return null;
  const c = JSON.parse(Buffer.from(p, "base64url").toString());
  if (c.exp < Date.now() / 1000 && !off("expiry")) return null;
  if (c.aud !== "api" && !off("audience")) return null;
  return c;
}
const port = await listen(async (req, res) => {
  let raw = ""; for await (const c of req) raw += c;
  const body = raw ? JSON.parse(raw) : {}, end = (s: number, b: unknown = {}) => res.writeHead(s).end(JSON.stringify(b));
  const me = claims(req.headers.authorization); if (!me) return end(401);
  const route = `${req.method} ${req.url}`;
  if (req.url!.startsWith("/invoices/")) {
    const inv = db.invoices[req.url!.split("/")[2]], foreign = !inv || inv.tenant !== me.tenant;
    if (foreign && req.method === "PATCH" && off("write-then-404")) { Object.assign(inv, body); return end(404); }
    if (foreign && !off("tenant")) return end(404);
    if (req.method === "PATCH") Object.assign(inv, body);
    return end(200, inv);
  }
  if (route === "PATCH /users/me") {
    if (Object.keys(body).some((k) => k !== "displayName") && !off("mass-assignment")) return end(400);
    Object.assign(db.users[me.sub], body); return end(200);
  }
  if (route === "POST /admin/refunds") { if (db.users[me.sub].role !== "admin" && !off("role")) return end(403); db.refunds.push(body.invoiceId); return end(201); }
  if (route === "POST /exports") { if (db.jobs.length >= QUOTA && !off("quota")) return end(429); db.jobs.push(me.sub); return end(202); }
  if (route === "POST /webhooks") {
    // "localhost" stands for an allowed external host here; 127.0.0.1 stands for an internal address.
    if (new URL(body.url).hostname !== "localhost" && !off("ssrf")) return end(422);
    const r = await fetch(body.url, { redirect: off("redirect") ? "follow" : "manual" });
    if (r.status >= 300) return end(422);
    db.webhooks.push(body.url); return end(201);
  }
  return end(404);
});
export const snapshot = async () => structuredClone({ ...db, internalHits });
export const api = (method: string, path: string, tok: string, body?: unknown) =>
  fetch(`http://127.0.0.1:${port}${path}`, { method, headers: { authorization: `Bearer ${tok}` }, body: body === undefined ? undefined : JSON.stringify(body) });
