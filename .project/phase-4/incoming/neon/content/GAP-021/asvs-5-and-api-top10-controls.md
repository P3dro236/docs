<!-- Additive fragment for GAP-021 (A151: knowledge/security/appsec-audit-vectors.md) -->
<!-- Target heading: ### Practical Implementation (Unexecuted BOLA / Mass-Assignment Negative Test) -->

#### Decision Trade-Off: Automated CI Negative Suite vs. Full OWASP ASVS `5.0.0` Verification Matrix

- **Realistic constraint**: A multi-tenant billing and webhook API is preparing for first external release under `core/security-policy.md`. Engineering needs every pull request to verify high-impact authorization, authentication, rate-limit, and SSRF invariants automatically using synthetic fixtures only, without requiring manual penetration testing on every sprint.
- **Two viable choices (starting with the simplest adequate option)**:
  1. **Automated CI Negative Security Suite with State-Unchanged Assertions (simplest adequate option for continuous PR regression)**: Integration tests mapped directly to high-risk OWASP ASVS `5.0.0` L1/L2 runtime controls and OWASP API Security Top 10:2023 (`API1`, `API2`, `API3`, `API4`, `API5`, `API7`), asserting both rejection status codes and unchanged persisted/outbound state on synthetic fixtures.
  2. **Full OWASP ASVS `5.0.0` Target-Level Verification Matrix (required for formal first-publication or regulated L2/L3 audits)**: Combines the CI negative suite with a per-requirement worksheet citing versioned IDs (`v5.0.0-x.y.z`), evidence method (`Runtime`, `Code review`, `Configuration review`, `Design review`), and explicit `Pass | Fail | Not Applicable | Not Tested` disposition. OWASP ASVS `5.0.0` (published May 30, 2025; 345 requirements across 17 chapters: 70 L1, 253 cumulative L2, 345 L3) scopes levels by risk reduction versus implementation effort rather than black-box testability alone.
- **Failure that changes the answer**:
  - A handler returns HTTP `400` or `403` *after* mutating a database field or issuing an outbound HTTP request (passing status-only tests while corrupting state or leaking internal metadata via SSRF), or an audit claims ASVS compliance using only black-box tests while missing code/design controls such as `v5.0.0-8.3.1` (trusted service-layer enforcement) or `v5.0.0-13.2.4` (egress allowlist).
- **Cost of changing course**:
  - Adding pre/post state snapshot assertions and a local loopback spy server to existing API integration tests takes hours; retrofitting a complete ASVS `5.0.0` L2 (253 requirements) or L3 (345 requirements) audit trail after release requires threat inventory, role/object authorization matrices (`v5.0.0-8.1.x`), and independent reviewer sign-off.

#### Per-Control OWASP ASVS `5.0.0` and API Security Top 10:2023 Matrix

| API Top 10:2023 | OWASP ASVS `5.0.0` Control IDs (Level) | Mandatory Negative Test & State-Unchanged Invariant |
|---|---|---|
| `API1:2023` BOLA / IDOR | `v5.0.0-8.2.2` (L1), `v5.0.0-8.3.1` (L1) | Cross-tenant read/mutate returns `403`/`404`; post-check verifies target object snapshot and `updated_at` are unchanged |
| `API2:2023` Broken Authentication | `v5.0.0-9.1.1`, `v5.0.0-9.1.2`, `v5.0.0-9.2.1`, `v5.0.0-9.2.3` | Reject `alg: "none"`, tampered signature, expired `exp`, or wrong `aud` token with `401`; zero session/audit mutations |
| `API3:2023` BOPLA (Mass Assignment) | `v5.0.0-8.2.3` (L2), `v5.0.0-15.3.1`, `v5.0.0-15.3.3` | Reject privileged fields (`role`, `planTier`) on self-update; re-read record from store confirming both privileged and non-privileged fields are unchanged |
| `API4:2023` Unrestricted Resource Consumption | `v5.0.0-2.4.1` (L2) | Burst exceeding quota returns `429` with bounded payload/page size; no excess billable jobs are enqueued |
| `API5:2023` BFLA | `v5.0.0-8.2.1` (L1), `v5.0.0-8.3.1` (L1) | Standard user calling admin-only endpoint (`POST /v1/admin/refunds`) receives `403`; refund table count and ledger balance remain identical |
| `API7:2023` SSRF (`A01:2025`) | `v5.0.0-1.3.6` (L2), `v5.0.0-13.2.4`, `v5.0.0-15.3.2` | Reject loopback/link-local targets (`169.254.169.254`, `127.0.0.1`) and 302 redirects to internal hosts; local spy server receives `0` requests and webhook config is unchanged |

The following unexecuted TypeScript Vitest suite demonstrates defensive per-control negative tests with explicit state-unchanged assertions using synthetic fixtures only.

```typescript
import { describe, expect, test } from "vitest";

describe("OWASP ASVS 5.0.0 and API Security Top 10:2023 negative controls", () => {
  test("API1:2023 (v5.0.0-8.2.2) and API3:2023 (v5.0.0-15.3.3): blocks BOLA/BOPLA with state unchanged", async () => {
    const beforeInvoice = await testRepo.getInvoiceSnapshot(SYNTH_TENANT_A_INVOICE_ID);
    const bolaRes = await fetch(`${BASE_URL}/v1/invoices/${SYNTH_TENANT_A_INVOICE_ID}`, {
      method: "PATCH",
      headers: { Authorization: `Bearer ${SYNTH_TENANT_B_TOKEN}`, "Content-Type": "application/json" },
      body: JSON.stringify({ status: "void" }),
    });
    expect([403, 404]).toContain(bolaRes.status);
    expect(await testRepo.getInvoiceSnapshot(SYNTH_TENANT_A_INVOICE_ID)).toEqual(beforeInvoice);

    const beforeUser = await testRepo.getUserSnapshot(SYNTH_STANDARD_USER_ID);
    const boplaRes = await fetch(`${BASE_URL}/v1/users/me`, {
      method: "PATCH",
      headers: { Authorization: `Bearer ${SYNTH_STANDARD_TOKEN}`, "Content-Type": "application/json" },
      body: JSON.stringify({ displayName: "Synthetic-Edit", role: "admin" }),
    });
    expect(boplaRes.status).toBe(400);
    expect(await testRepo.getUserSnapshot(SYNTH_STANDARD_USER_ID)).toEqual(beforeUser);
  });

  test("API2:2023 (v5.0.0-9.1.2, v5.0.0-9.2.1): rejects unsigned alg:none and expired JWTs", async () => {
    const unsignedRes = await fetch(`${BASE_URL}/v1/users/me`, {
      headers: { Authorization: `Bearer ${SYNTH_ALG_NONE_JWT}` },
    });
    expect(unsignedRes.status).toBe(401);

    const expiredRes = await fetch(`${BASE_URL}/v1/users/me`, {
      headers: { Authorization: `Bearer ${SYNTH_EXPIRED_JWT}` },
    });
    expect(expiredRes.status).toBe(401);
  });

  test("API5:2023 (v5.0.0-8.2.1): blocks BFLA on admin refund action without mutating ledger", async () => {
    const beforeCount = await testRepo.countRefunds();
    const res = await fetch(`${BASE_URL}/v1/admin/refunds`, {
      method: "POST",
      headers: { Authorization: `Bearer ${SYNTH_STANDARD_TOKEN}`, "Content-Type": "application/json" },
      body: JSON.stringify({ invoiceId: SYNTH_TENANT_A_INVOICE_ID, amountCents: 100 }),
    });
    expect(res.status).toBe(403);
    expect(await testRepo.countRefunds()).toBe(beforeCount);
  });

  test("API4:2023 (v5.0.0-2.4.1): enforces rate limit and prevents excess job creation", async () => {
    const beforeJobs = await testRepo.countExportJobs(SYNTH_STANDARD_USER_ID);
    const statuses: number[] = [];
    for (let i = 0; i < RATE_LIMIT_THRESHOLD + 2; i += 1) {
      const res = await fetch(`${BASE_URL}/v1/exports`, {
        method: "POST",
        headers: { Authorization: `Bearer ${SYNTH_STANDARD_TOKEN}` },
      });
      statuses.push(res.status);
    }
    expect(statuses.slice(-2)).toEqual([429, 429]);
    expect(await testRepo.countExportJobs(SYNTH_STANDARD_USER_ID)).toBe(beforeJobs + RATE_LIMIT_THRESHOLD);
  });

  test("API7:2023 (v5.0.0-1.3.6, v5.0.0-15.3.2): blocks SSRF metadata IP and redirect to internal spy", async () => {
    const beforeWebhooks = await testRepo.listWebhooks(SYNTH_TENANT_A_ID);
    localInternalSpy.resetHits();

    const metaRes = await fetch(`${BASE_URL}/v1/webhooks/test`, {
      method: "POST",
      headers: { Authorization: `Bearer ${SYNTH_TENANT_A_TOKEN}`, "Content-Type": "application/json" },
      body: JSON.stringify({ targetUrl: "http://169.254.169.254/latest/meta-data/" }),
    });
    expect([400, 422]).toContain(metaRes.status);

    const redirectRes = await fetch(`${BASE_URL}/v1/webhooks/test`, {
      method: "POST",
      headers: { Authorization: `Bearer ${SYNTH_TENANT_A_TOKEN}`, "Content-Type": "application/json" },
      body: JSON.stringify({ targetUrl: `${LOCAL_REDIRECTOR_TO_INTERNAL_SPY}` }),
    });
    expect([400, 422, 502]).toContain(redirectRes.status);
    expect(localInternalSpy.hitCount()).toBe(0);
    expect(await testRepo.listWebhooks(SYNTH_TENANT_A_ID)).toEqual(beforeWebhooks);
  });
});
```

- **Observable acceptance test**: Execute the suite against an isolated containerized instance seeded strictly with synthetic tenants and a local loopback spy server. Every negative test must reject with the expected `4xx` status and pass its state-unchanged snapshot check (`toEqual(beforeSnapshot)` / `hitCount() === 0`). Intentionally disabling the `v5.0.0-8.2.1` role guard or enabling automatic redirect following in a mutation check must cause the suite to fail.
