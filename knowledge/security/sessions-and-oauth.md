---
id: knowledge.security.sessions
title: "Session Management, Token Boundaries, and OAuth 2.0 / OIDC (RFC 9700)"
kind: knowledge
domain: security
status: active
version: 0.1.0
aliases: [sessions, cookies, jwt, bff, oauth, oauth2, oidc, pkce, rfc-9700, knowledge.security.oauth]
covers: [knowledge.security.sessions, knowledge.security.oauth]
tags: [security, sessions, oauth, oidc, tokens]
depends_on: [core.security-policy, knowledge.security.authentication]
related: [knowledge.security.cors, knowledge.security.authorization]
sources: ["https://datatracker.ietf.org/doc/html/rfc9700", "https://asvs.owasp.org/", "https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html", "https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html"]
updated: 2026-12-21
---

# Session Management, Token Boundaries, and OAuth 2.0 / OIDC (RFC 9700)

## Problem, Applicability, and Counterexamples

Maintains authenticated caller state safely across browsers, native clients, and delegated API integrations without exposing tokens to XSS, CSRF, session fixation, or OAuth redirect hijacking.

**When to use**: Every browser web app, mobile/desktop client, BFF proxy, or third-party integration issuing or validating sessions, JWTs, or OAuth 2.0/OIDC grants.

**When to avoid / Counterexamples**:
- Do not use long-lived stateless JWTs for browser sessions when immediate logout, admin revocation, or role-change enforcement is expected—server-backed opaque sessions are simpler and immediately revocable.
- Do not build a custom OAuth 2.0 Authorization Server unless third-party applications genuinely need scoped delegated access to user resources.

## Mechanism and Worked Example

### Session Lifecycle, Cookies, and CSRF Protection
- **Opaque session identifiers**: Generate >= 128 bits (prefer 256 bits) of CSPRNG entropy, persist only `SHA-256(raw_token)` server-side (so read-only DB exposure cannot hijack live sessions), and send via `__Host-sid` cookie with `HttpOnly; Secure; SameSite=Lax; Path=/` (no `Domain` attribute).
- **Rotation & expiration**: Rotate the session ID on every login and privilege elevation (prevents session fixation). Enforce both **idle timeout** (e.g., 30–120 min) and **absolute lifetime** (e.g., 8–24h). Revoke all user sessions on password reset or compromise.
- **CSRF defense**: Combine `SameSite=Lax` cookies with **Fetch Metadata validation** (`Sec-Fetch-Site: same-origin` / `same-site`) and/or synchronizer anti-CSRF tokens on all state-changing HTTP methods (`POST`, `PUT`, `PATCH`, `DELETE`). Never mutate state on `GET`.

### OAuth 2.0 and OIDC Flows per RFC 9700 (BCP 240)
Per **RFC 9700** (January 2025, OAuth 2.0 Security Best Current Practice):
- **Mandatory PKCE (`S256`)**: Use Authorization Code Flow + PKCE (`S256`) for *all* clients as defense-in-depth policy (note: **RFC 9700 §2.1.1** specifies PKCE as **MUST** for public clients and **RECOMMENDED** for confidential clients) to prevent authorization-code interception and injection.
- **Deprecated grants**: Never implement **Implicit Grant** (`response_type=token`) or **Resource Owner Password Credentials (ROPC)** grant.
- **Exact redirect URI validation**: Perform exact string comparison against pre-registered redirect URIs (no wildcards or open redirectors).
- **Mix-up defense & refresh token hygiene**: Clients using multiple authorization servers must prevent mix-up attacks (via `iss` parameter / RFC 9207). For public clients, rotate refresh tokens on every use and revoke the entire token family immediately on reuse detection; prefer a **Backend-for-Frontend (BFF)** so browsers hold only `HttpOnly` session cookies while OAuth tokens stay server-side.
- **Strict JWT validation**: For OIDC ID tokens or short-lived access JWTs (<= 5–15 min), pin expected asymmetric algorithms explicitly (reject `alg: none` and RS256-to-HS256 confusion) and validate `iss`, `aud`, `exp`, `nbf`, and `nonce`.

### Objective Decision Criteria
| Client Archetype | Recommended Pattern | Anti-Pattern |
|---|---|---|
| Browser Web App (SSR / SPA) | Server-backed opaque `__Host-` `HttpOnly` cookie (+ BFF for external OAuth APIs) | Storing access/refresh JWTs in `localStorage` |
| Native Mobile / Desktop | OAuth Auth Code + PKCE (`S256`) in system browser (Custom Tabs / ASWebAuthenticationSession) + OS Keychain/Keystore | Embedded WebView login screens |
| Service-to-Service (M2M) | OAuth `client_credentials` with short-lived scoped tokens or mTLS | Perpetual shared static API keys |

**Worked Example (unexecuted hashed opaque session minting + `__Host-` cookie config in TypeScript):**

```typescript
// Unexecuted example — store only SHA-256(rawSessionToken) in DB/Redis
import crypto from "node:crypto";

export function mintSessionToken(): { rawCookieValue: string; tokenHashHex: string } {
  const raw = crypto.randomBytes(32).toString("base64url");
  const tokenHashHex = crypto.createHash("sha256").update(raw).digest("hex");
  return { rawCookieValue: raw, tokenHashHex };
}

export const HOST_SESSION_COOKIE = {
  name: "__Host-sid",
  httpOnly: true,
  secure: true,
  sameSite: "lax" as const,
  path: "/",
  maxAgeSec: 60 * 60 * 8,
};
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for database/Redis opaque sessions and BFF middleware; Medium for OIDC/OAuth relying-party integration with JWKS caching and refresh-token reuse detection.
- **Performance & scalability**: Session lookups in Redis or indexed PostgreSQL add ~0.5–2 ms per request and scale horizontally across stateless app replicas.
- **Testing strategy**: Integration tests asserting session ID rotation on login, immediate rejection after logout, cross-origin CSRF rejection, PKCE `code_verifier` mismatch rejection, and tampered JWT `alg`/`aud`/`iss` rejection.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Storing JWTs in `localStorage` (one XSS steals persistent sessions); relying solely on `SameSite=Lax` when untrusted sibling subdomains exist; wildcard OAuth `redirect_uri`; skipping `state`/`nonce`/`iss` verification; logging `Cookie` or `Authorization` headers.
- **Multi-agent guidance**: Isolate session and OAuth callback modules (`src/modules/auth/sessions.ts`, `oauth-callback.ts`) and require independent security review on any cookie-flag or token-validation change.
- **Compatible approaches**: Pair with [Authentication and Password Storage](./authentication-and-password-storage.md) and [CORS, Input, Output, and Uploads](./web-input-output-and-cors.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: PostgreSQL-backed opaque `__Host-sid` cookies storing only `SHA-256(token)`, with idle/absolute TTLs and `Sec-Fetch-Site` + CSRF token checks.
- **Migration path**: Postgres session table -> Redis session cache (if high QPS demands sub-ms lookups) -> BFF OAuth/OIDC gateway for multi-API SPAs.
- **Validation checklist**:
  - [ ] Session cookies enforce `__Host-` prefix, `HttpOnly`, `Secure`, `SameSite=Lax/Strict`.
  - [ ] Only hashed session IDs are persisted; session ID rotates on login and privilege elevation.
  - [ ] All OAuth flows use Authorization Code + PKCE (`S256`) and exact `redirect_uri` matching.
  - [ ] Zero Implicit or Password (ROPC) OAuth grants.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://datatracker.ietf.org/doc/html/rfc9700 | IETF OAuth Working Group | RFC 9700 / BCP 240: Best Current Practice for OAuth 2.0 Security (Jan 2025) | 2026-12-21 | Mandatory PKCE (S256), deprecation of Implicit/ROPC grants, exact redirect URI matching, mix-up defense, refresh token rotation |
| https://asvs.owasp.org/ | OWASP Foundation | OWASP ASVS 5.0.0 (May 30, 2025) | 2026-12-21 | Session entropy, fixation rotation, idle/absolute timeouts, and cookie hardening |
| https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html | OWASP Foundation | OWASP Session Management Cheat Sheet (current) | 2026-12-21 | Opaque session IDs, cookie flags, and immediate server-side revocation |
| https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html | OWASP Foundation | OWASP CSRF Prevention Cheat Sheet (current) | 2026-12-21 | Fetch Metadata checks, SameSite cookies, and synchronizer anti-CSRF tokens |
