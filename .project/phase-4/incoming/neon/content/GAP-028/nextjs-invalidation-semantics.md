<!-- Additive fragment for GAP-028 (A061: knowledge/frontend/nextjs.md) -->
<!-- Target heading: #### Five Non-Negotiable Next.js Production Security & Architecture Invariants -->

#### Immediate vs. Eventual Cache Invalidation (`updateTag` vs. `revalidateTag` in Next.js 16.x)

- **Realistic constraint**: A multi-tenant SaaS billing application running Next.js `16.5.x` Active LTS caches tenant invoice summaries with `'use cache'` + `cacheTag(\`invoices:\${tenantId}\`)`. After a user voids an invoice in a Server Action, the UI must immediately reflect the updated status (read-your-own-writes), whereas an asynchronous CMS catalog update can tolerate brief stale-while-revalidate serving to absorb traffic spikes.
- **Two viable choices (starting with the simplest adequate option)**:
  1. **Eventual stale-while-revalidate invalidation via `revalidateTag(tag, 'max')` (simplest adequate option for high-read content)**: Marks cached entries stale so the next request returns cached content immediately while triggering background revalidation (Next.js Official Documentation, `revalidateTag`, updated Nov 16, 2026). Ideal for blogs, documentation, and product catalogs; **does not** trigger immediate client-router cache refresh.
  2. **Immediate invalidation via `updateTag(tag)` (in Server Actions) or `revalidateTag(tag, { expire: 0 })` (in Route Handlers / webhooks)**: Expires cached entries immediately so the very next read blocks for fresh data—and `updateTag(tag)` inside a Server Action also triggers immediate client refresh for read-your-own-writes consistency. Note that **the single-argument `revalidateTag(tag)` form is deprecated in Next.js 16** (triggers a TypeScript error and may be removed in a future release).
- **Failure that changes the answer**:
  - **Using `revalidateTag(tag, 'max')` for financial or authorization mutations**: Immediately after voiding an invoice, the user reloads or navigates back and still sees `"status": "open"` (stale read), prompting duplicate void submissions or support escalations.
  - **Calling `updateTag(tag)` from a webhook Route Handler**: Fails because `updateTag` is scoped strictly to Server Actions; webhooks and Route Handlers requiring immediate expiration must use `revalidateTag(tag, { expire: 0 })` instead.
  - **Exceeding the 256-character tag limit**: Per Next.js docs, cache tags are case-sensitive and tags longer than 256 characters are silently never attached, turning invalidation into a no-op.
- **Cost of changing course**:
  - Switching between `revalidateTag(tag, 'max')`, `revalidateTag(tag, { expire: 0 })`, and `updateTag(tag)` is a one-line code change per mutation handler, provided cache tags are consistently namespaced (`invoices:${tenantId}`, `<= 256` chars) and multi-replica deployments share a distributed cache handler.

| Invalidation API (Next.js `16.x`) | Allowed Context | Semantics on Next Read | Best Fit |
|---|---|---|---|
| `updateTag(tag)` | Server Actions only | **Immediate** expiration + client refresh (read-your-own-writes) | User-initiated state mutations (billing, settings, permissions) |
| `revalidateTag(tag, 'max')` | Server Actions & Route Handlers | **Eventual** (stale-while-revalidate; serves stale once while refreshing in background) | High-traffic content catalogs, docs, blogs |
| `revalidateTag(tag, { expire: 0 })` | Server Actions & Route Handlers | **Immediate** server cache expiration (blocks next read; no automatic client refresh from Route Handlers) | External webhooks / Route Handlers requiring zero stale reads |
| `revalidateTag(tag)` *(1-arg)* | **Deprecated in Next.js 16** | TypeScript error; legacy `{ expire: 0 }` fallback | **Do not use**—migrate to `updateTag` or 2-arg `revalidateTag` |

The following unexecuted TypeScript Route Handler snippet demonstrates immediate webhook invalidation using the pinned two-argument `{ expire: 0 }` signature where `updateTag` is unavailable.

```typescript
import { NextResponse } from "next/server";
import { revalidateTag } from "next/cache";

export async function POST(req: Request) {
  const event = await verifySignedBillingWebhook(req);
  revalidateTag(`invoices:${event.tenantId}`, { expire: 0 });
  return NextResponse.json({ revalidated: true });
}
```

- **Observable acceptance test (stale-read check)**: Against a production build (`next build && next start`—never `next dev`), seed a cached route tagged `invoices:synth-tenant` returning `version: 1`:
  1. **Immediate path (`updateTag` / `{ expire: 0 }`)**: Mutate DB state to `version: 2`, invoke the Server Action (`updateTag`) or webhook Route Handler (`revalidateTag(tag, { expire: 0 })`), and issue an immediate `GET` request. Assert the **first** response already returns `version: 2` (`0` stale reads).
  2. **Eventual path (`revalidateTag(tag, 'max')`)**: Mutate DB state to `version: 3`, invoke `revalidateTag(tag, 'max')`, and confirm the first request may return stale `version: 2` while triggering background refresh, and a subsequent poll converges to `version: 3`. Also assert `tsc --noEmit` fails if any call site uses deprecated 1-arg `revalidateTag(tag)`.
