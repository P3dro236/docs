---
id: knowledge.security.secrets
title: "Secrets Management, Cryptographic Keys, TLS 1.3, and Secure Storage"
kind: knowledge
domain: security
status: active
version: 0.1.0
aliases: [secrets, kms, keys, envelope-encryption, tls, https, hsts, secure-storage, knowledge.security.keys, knowledge.security.tls, knowledge.security.storage]
covers: [knowledge.security.secrets, knowledge.security.keys, knowledge.security.tls, knowledge.security.storage]
tags: [security, secrets, keys, tls, storage, cryptography]
depends_on: [core.security-policy]
related: [knowledge.security.authentication, knowledge.security.backups]
sources: ["https://datatracker.ietf.org/doc/html/rfc8446", "https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html", "https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html", "https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final"]
updated: 2026-12-21
---

# Secrets Management, Cryptographic Keys, TLS 1.3, and Secure Storage

## Problem, Applicability, and Counterexamples

Prevents credential leaks across Git, containers, and logs, eliminates network eavesdropping/tampering, and protects sensitive stored data on both servers and client devices.

**When to use**: Every production backend, CI/CD workflow, container build, database storing sensitive attributes, and desktop/mobile client persisting credentials.

**When to avoid / Counterexamples**:
- Public identifiers (public keys, public OAuth PKCE client IDs, public CDN origins) are not secrets—treat them as public and enforce security server-side.
- Never invent custom encryption schemes or unauthenticated modes (AES-ECB, unauthenticated AES-CBC); use audited AEAD primitives (`AES-256-GCM`, `ChaCha20-Poly1305`).

## Mechanism and Worked Example

### Secrets Management and CI Hygiene
- Zero secrets in Git history, Dockerfile `ENV`/`ARG` layers, frontend bundles, URL query parameters, or application logs.
- Inject runtime secrets from a secrets manager (AWS/GCP/Azure Secrets Manager, Vault, Doppler, or SOPS+age for compact repos) via ephemeral files or managed runtime env injection.
- Replace long-lived static CI deploy keys with short-lived **OIDC workload identities**. Enforce secret scanning (`gitleaks`, `trufflehog`) in pre-commit hooks and CI.

### Cryptographic Key Lifecycle and Envelope Encryption
Per **NIST SP 800-57 Part 1 Rev. 5**:
- **Key separation**: Use distinct cryptographic keys for encryption, HMAC authentication, and JWT signing.
- **Envelope encryption**: Protect a **Key Encryption Key (KEK)** inside KMS/HSM; generate a fresh random **Data Encryption Key (DEK)** per tenant or record, encrypt data with AEAD + unique CSPRNG nonce (`12 bytes` for AES-GCM—never reuse `(key, nonce)`!) + Associated Authenticated Data (AAD binding ciphertext to `table:row_id:tenant_id`), wrap the DEK with the KEK, and store `{ key_version, wrapped_dek, iv, ciphertext, tag }`.
- **Zero-downtime rotation**: Tagging `key_version` allows decrypting historical records while encrypting all new writes with the active version.

### Transport Layer Security (TLS 1.3 and HSTS)
Enforce **TLS 1.3 (RFC 8446)** (allow TLS 1.2 strong AEAD suites only if legacy clients require compatibility; disable SSLv3, TLS 1.0, TLS 1.1). Automate certificate renewal via ACME (`knowledge.operations.caddy`, Let's Encrypt, cert-manager). Serve `Strict-Transport-Security` in steps: start with `max-age=300`, raise it to `31536000` once HTTPS works, and add `includeSubDomains` only after listing **every** subdomain, including internal hosts, legacy apps, and names run by vendors. A browser that has seen it refuses plain HTTP and offers no certificate-error bypass on all of them until `max-age` expires, and a server rollback does not undo that; the only remote fix is to serve `max-age=0` over valid HTTPS. `preload` is slower still to reverse, so treat it as a separate decision. Never disable TLS certificate verification (`NODE_TLS_REJECT_UNAUTHORIZED=0`, `verify=False`) in production clients.

### Data-at-Rest and Client Vault Storage
Combine volume/DB encryption at rest with application-layer AEAD for high-value columns (OAuth refresh tokens, TOTP seeds, API keys, regulated identifiers). On mobile/desktop devices, store secrets exclusively in hardware-backed OS vaults (iOS/macOS Keychain, Android Keystore, Windows DPAPI/Credential Manager, Linux Secret Service)—never plaintext JSON, `SharedPreferences`, or `localStorage`.

**Worked Example (unexecuted versioned AES-256-GCM field encryption with AAD in TypeScript):**

```typescript
// Unexecuted example — AES-256-GCM with fresh 96-bit nonce and AAD row-binding
import crypto from "node:crypto";

export interface EncryptedField {
  keyVersion: string;
  ivB64: string;
  tagB64: string;
  ctB64: string;
}

export function encryptField(plaintext: string, key: Buffer, keyVersion: string, aad: string): EncryptedField {
  const iv = crypto.randomBytes(12); // Fresh 96-bit nonce per encryption
  const cipher = crypto.createCipheriv("aes-256-gcm", key, iv);
  cipher.setAAD(Buffer.from(aad, "utf8")); // Blocks cross-row ciphertext swapping
  const ct = Buffer.concat([cipher.update(plaintext, "utf8"), cipher.final()]);
  return {
    keyVersion,
    ivB64: iv.toString("base64"),
    tagB64: cipher.getAuthTag().toString("base64"),
    ctB64: ct.toString("base64"),
  };
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for ACME TLS 1.3 + `gitleaks` + managed secrets; Medium for KMS envelope encryption and automated periodic rotation jobs.
- **Performance & scalability**: Hardware AES-NI encrypts gigabytes/sec; cache unwrapped DEKs briefly in memory with bounded TTL so per-row reads never hit KMS rate limits.
- **Testing strategy**: Unit tests verifying AAD tamper/swap rejection, nonce uniqueness across encryptions, and multi-version decryption across key rotations.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Reusing an AES-GCM nonce with the same key (catastrophically destroys confidentiality and authenticity); assuming Git history rewrite revokes a leaked credential (always revoke and rotate immediately); encrypting columns without AAD binding; baking `.env` files into container images.
- **Multi-agent guidance**: Never paste real `.env` files, private keys, or active tokens into agent prompts, fixtures, or commits; ship `.env.example` with placeholders only.
- **Compatible approaches**: Pair with [Backups, Disaster Recovery, and Incident Response](./backups-dr-and-incident-response.md) and [Privacy Engineering, GDPR, and LGPD](./privacy-lgpd-and-gdpr.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Managed platform secrets + automated ACME TLS 1.3 + `gitleaks` CI gate + provider disk encryption + AES-256-GCM for stored tokens/TOTP seeds.
- **Migration path**: Managed env secrets -> OIDC CI deploys -> versioned application AEAD with KMS wrapping -> automated rotation drills.
- **Validation checklist**:
  - [ ] Automated secret scanning runs in CI; zero credentials in repo or image layers.
  - [ ] TLS 1.3 enforced with automated ACME renewal and strict client cert validation.
  - [ ] HSTS `includeSubDomains` was enabled only after an inventory showed that every subdomain serves valid HTTPS.
  - [ ] Sensitive columns use audited AEAD with fresh nonces, AAD binding, and `key_version`.
  - [ ] Client apps store secrets exclusively in OS Keychain/Keystore/DPAPI.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://datatracker.ietf.org/doc/html/rfc8446 | IETF TLS Working Group | RFC 8446: Transport Layer Security (TLS) Protocol Version 1.3 | 2026-12-21 | TLS 1.3 handshake, forward secrecy, and AEAD-only cipher requirements |
| https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html | OWASP Foundation | OWASP Secrets Management Cheat Sheet (current) | 2026-12-21 | Secret lifecycle, CI scanning, rotation, and workload identity guidance |
| https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html | OWASP Foundation | OWASP Cryptographic Storage Cheat Sheet (current) | 2026-12-21 | AEAD primitives, nonce uniqueness, and envelope encryption |
| https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final | NIST | NIST SP 800-57 Part 1 Rev. 5: Recommendation for Key Management | 2026-12-21 | Cryptographic key separation, lifecycle, and rotation controls |
