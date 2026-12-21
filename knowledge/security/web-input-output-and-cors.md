---
id: knowledge.security.cors
title: "CORS, Input Validation, Output Encoding, CSP, and Secure File Uploads"
kind: knowledge
domain: security
status: active
version: 0.1.0
aliases: [cors, xss, sqli, ssrf, csp, input-validation, output-encoding, file-uploads, knowledge.security.input, knowledge.security.output, knowledge.security.uploads]
covers: [knowledge.security.cors, knowledge.security.input, knowledge.security.output, knowledge.security.uploads]
tags: [security, cors, input, output, uploads, web-security]
depends_on: [core.security-policy, knowledge.security.owasp-top-10]
related: [knowledge.security.sessions, knowledge.security.authorization]
sources: ["https://fetch.spec.whatwg.org/#http-cors-protocol", "https://www.w3.org/TR/CSP3/", "https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html", "https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html"]
updated: 2026-12-21
---

# CORS, Input Validation, Output Encoding, CSP, and Secure File Uploads

## Problem, Applicability, and Counterexamples

Blocks cross-origin credentialed data exfiltration, SQL/command/SSRF injection, Cross-Site Scripting (XSS), and malicious file-upload execution across web and API boundaries.

**When to use**: Every HTTP API, browser frontend, reverse proxy, or service accepting untrusted text, URLs, JSON payloads, or binary file uploads.

**When to avoid / Counterexamples**:
- Never treat CORS as server-side authentication or authorization—`curl` and attackers bypass browser CORS enforcement effortlessly.
- Never rely on regex denylists (`s/<script>//gi`) to neutralize XSS or SQLi; structural parameterization and context-aware encoding/sanitization are mandatory.

## Mechanism and Worked Example

### Cross-Origin Resource Sharing (CORS)
Maintain an explicit exact-match allowlist of trusted origins (`https://app.example.com`). Never dynamically reflect arbitrary `Origin` headers with `Access-Control-Allow-Credentials: true`, never trust `Origin: null`, and always emit `Vary: Origin` whenever responses vary by origin. Same-origin reverse-proxy routing eliminates CORS complexity completely.

### Input Validation and Injection Prevention
Validate types, lengths, UTF-8 encoding, and allowed schemas at the HTTP boundary (`knowledge.backend.validation`) before executing business logic:
- **SQL injection**: Parameterized queries / prepared statements exclusively; map dynamic `ORDER BY` or filter identifiers via a strict static allowlist.
- **OS command injection**: Avoid shell spawning; invoke executables directly with argument arrays (`execFile`, `subprocess.run(..., shell=False)`).
- **SSRF (`API7:2023`)**: When fetching user-supplied URLs (webhooks, previews, imports), allow only `https:`/`http:`, resolve DNS once (prevents DNS rebinding), block private/loopback/link-local/metadata ranges (`127.0.0.0/8`, `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `169.254.169.254`, `::1`, `fc00::/7`), re-validate or disable redirects, and route outbound fetches through an isolated egress proxy.

### Context-Aware Output Encoding and Content-Security-Policy
Encode untrusted data for the exact rendering sink (HTML text, HTML attribute, JS string, CSS value, URL—allowlist `https:`/`http:`/`mailto:` and reject `javascript:`/`data:`). Rely on framework auto-escaping and ban raw HTML sinks (`dangerouslySetInnerHTML`, `v-html`) unless sanitized via an audited DOM sanitizer (DOMPurify). Deploy strict nonce/hash **CSP Level 3** (`script-src 'nonce-<random>' 'strict-dynamic'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'`) plus `X-Content-Type-Options: nosniff`.

### Secure File Upload Pipeline
1. Enforce strict byte-size limits at both reverse proxy and application layers.
2. Verify format via magic bytes / real parser decoding—never trust extension or client `Content-Type`.
3. Store under a server-generated UUID key outside the web root (object storage); never concatenate user filenames into filesystem paths (path traversal defense).
4. Re-encode raster images (strips polyglots and sensitive EXIF GPS metadata) inside memory-bounded workers (blocks pixel-flood bombs); reject or isolate active content (SVG with `<script>`, HTML, executables).
5. Serve user downloads from a separate sandbox domain (e.g., `usercontent.example-cdn.net`) with `Content-Disposition: attachment` and `X-Content-Type-Options: nosniff`.

**Worked Example (unexecuted exact-match CORS allowlist in TypeScript):**

```typescript
// Unexecuted example — strict origin allowlist (never prefix-match!)
const TRUSTED_ORIGINS = new Set(["https://app.example.com"]);

export function buildCorsHeaders(origin: string | null): Record<string, string> {
  if (!origin || !TRUSTED_ORIGINS.has(origin)) return { Vary: "Origin" };
  return {
    "Access-Control-Allow-Origin": origin,
    "Access-Control-Allow-Credentials": "true",
    "Access-Control-Allow-Methods": "GET, POST, PUT, PATCH, DELETE",
    "Access-Control-Allow-Headers": "Content-Type, Authorization, X-CSRF-Token",
    Vary: "Origin",
  };
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for exact CORS, parameterized SQL, and schema validation; Medium for strict nonce-based CSP and isolated object-storage upload pipelines.
- **Performance impact**: Validation and magic-byte sniffing add < 1 ms; move image transcoding and antivirus scanning to async background queues (`knowledge.backend.queues`).
- **Testing strategy**: Automated negative tests for spoofed prefix origins (`https://app.example.com.evil.test`), SQLi/XSS strings, `javascript:` URLs, path-traversal filenames (`../../etc/passwd`), and SSRF targeting `169.254.169.254`.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Using `origin.startsWith(...)` or unanchored regex in CORS; serving user-uploaded SVGs inline on the primary origin (instant stored XSS); checking SSRF URL strings without validating the resolved IP after redirects; relying solely on frontend form validation.
- **Multi-agent guidance**: Flag any diff adding `dangerouslySetInnerHTML`, `innerHTML`, `eval`, template-interpolated SQL, `shell: true`, or `Access-Control-Allow-Origin: *` for mandatory security-auditor review.
- **Compatible approaches**: Pair with [Sessions and OAuth 2.0](./sessions-and-oauth.md) and `knowledge.backend.rest`.

## Simpler Alternatives and Migration Path

- **Minimal default**: Same-origin deployment + framework auto-escaping + parameterized queries + presigned direct-to-object-storage uploads with size/type constraints + `Content-Security-Policy-Report-Only` graduated to enforced CSP.
- **Migration path**: Parameterized queries + strict schemas -> `Report-Only` CSP -> enforced nonce CSP + isolated upload CDN origin + SSRF egress proxy.
- **Validation checklist**:
  - [ ] Exact CORS allowlist + `Vary: Origin` (zero wildcard or reflection with credentials).
  - [ ] Zero string-concatenated SQL/shell commands; SSRF blocks private and metadata IP ranges.
  - [ ] CSP Level 3 active without `unsafe-inline` scripts; `X-Content-Type-Options: nosniff` set.
  - [ ] Uploads checked by magic bytes, keyed by UUID, and served from an isolated domain or as attachments.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://fetch.spec.whatwg.org/#http-cors-protocol | WHATWG | Fetch Living Standard — CORS Protocol | 2026-12-21 | Normative browser CORS preflight, origin matching, and credentials rules |
| https://www.w3.org/TR/CSP3/ | W3C | Content Security Policy Level 3 (Working Draft) | 2026-12-21 | Nonce/hash script restrictions, strict-dynamic, and frame-ancestors |
| https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html | OWASP Foundation | OWASP File Upload Cheat Sheet (current) | 2026-12-21 | Magic-byte validation, UUID keys, re-encoding, and sandboxed serving |
| https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html | OWASP Foundation | OWASP SSRF Prevention Cheat Sheet (current) | 2026-12-21 | Scheme allowlists, resolved-IP filtering, and redirect defenses |
