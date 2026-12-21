---
id: knowledge.security.authentication
title: "Authentication, Password Storage, MFA, and Digital Identity"
kind: knowledge
domain: security
status: active
version: 0.1.0
aliases: [auth, authn, passwords, argon2id, mfa, passkeys, webauthn, identity, knowledge.security.password-storage, knowledge.security.mfa, knowledge.security.identity]
covers: [knowledge.security.authentication, knowledge.security.password-storage, knowledge.security.mfa, knowledge.security.identity]
tags: [security, authentication, password-storage, mfa, identity]
depends_on: [core.security-policy, knowledge.security.owasp-top-10]
related: [knowledge.security.sessions, knowledge.security.authorization, knowledge.security.secrets]
sources: ["https://csrc.nist.gov/pubs/sp/800/63/b/4/final", "https://asvs.owasp.org/", "https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html", "https://www.w3.org/TR/webauthn-2/"]
updated: 2026-12-21
---

# Authentication, Password Storage, MFA, and Digital Identity

## Problem, Applicability, and Counterexamples

Proves *who* a caller is across web, mobile, and API trust boundaries without exposing stored credentials, enabling credential-stuffing takeover, or corrupting subject identity across providers.

**When to use**: Any system storing user accounts, accepting federated login, or issuing authenticated sessions/tokens.

**When to avoid / Counterexamples**:
- Static public documentation or marketing sites require zero authentication machinery.
- Single-user local CLI/desktop tools should rely on OS account permissions and OS keychains rather than a local password table.
- Small teams lacking security specialization should integrate vetted libraries or standards-compliant Identity Providers (IdPs) instead of building custom authentication cryptography.

**Prerequisites**: TLS 1.3 transport ([Secrets, Keys, and TLS](./secrets-keys-and-tls.md)), login/OTP rate limiting (`knowledge.backend.rate-limits`), and threat-modeled account-recovery flows ([Threat Modeling and Secure Design](./threat-modeling-and-secure-design.md)).

## Mechanism and Worked Example

### Authentication Architecture and NIST SP 800-63B-4
Follow **NIST SP 800-63B-4** (Final, July 31, 2025) and **OWASP ASVS 5.0.0** (May 30, 2025):
- **Password length & hygiene**: Require minimum 8 characters when paired with MFA (minimum 15 characters **mandatory** for single-factor password-only authentication under NIST SP 800-63B-4), accept passphrases up to at least 64 characters and all printable Unicode (normalize consistently with NFKC/NFC), drop arbitrary complexity rules and periodic forced rotation, and reject passwords matching breached-credential lists.
- **Anti-enumeration**: Return uniform generic errors and consistent response timing across login, registration, and password-reset endpoints so attackers cannot harvest valid accounts.

### Password Storage and Memory-Hard Hashing
Hash every password with a memory-hard KDF plus a unique cryptographically random per-user salt (>= 128 bits):
1. **Default — Argon2id**: OWASP baseline `>= 19 MiB` memory, `2` iterations, `1` parallelism (or `46 MiB / 1` / `12 MiB / 3`); benchmark to keep server verification within ~150–400 ms and bound concurrent verifications via a semaphore to block memory-exhaustion DoS.
2. **Fallbacks only if Argon2id is unavailable**: `scrypt` (`N>=2^17, r=8, p=1`) or `bcrypt` (`cost >= 10`, beware silent 72-byte truncation—enforce explicit length or pre-hash cleanly). Never use raw SHA-256/SHA-512, MD5, or reversible encryption for passwords.
- **Transparent rehashing**: Persist standard PHC strings (`$argon2id$v=19$m=19456,t=2,p=1$...`) and transparently rehash on successful login whenever KDF cost parameters increase.

### Multi-Factor Authentication (MFA) and Passkeys
Prioritize phishing-resistant **FIDO2 / WebAuthn passkeys** (device-bound or synced platform authenticators—formally integrated as normative text in NIST SP 800-63B-4) as the primary MFA/passwordless tier, followed by TOTP authenticator apps (RFC 6238). Treat SMS/email OTPs as lower-assurance fallback factors vulnerable to SIM swap and real-time AiTM phishing. Issue single-use hashed recovery codes at enrollment and send out-of-band alerts on MFA disablement.

### Digital Identity and Account Linking Invariants
Separate immutable internal subject identifiers (`user_id` UUID) from mutable attributes (`email`, `username`, `phone`). For federated logins (OIDC/SAML), key external identity links strictly on `(issuer, sub)`—never auto-link an external IdP login to an existing local account using an unverified `email` claim (prevents pre-hijacking takeover).

### Objective Decision Criteria & Recommended File Structure
| Scenario | Recommended Choice | Rationale |
|---|---|---|
| Single-app B2C/B2B SaaS, cost-sensitive | Local Argon2id + WebAuthn/TOTP + opaque sessions | Zero per-MAU vendor lock-in; full control of UX and recovery |
| Enterprise SSO (SAML/OIDC) + SCIM required early | Managed IdP or self-hosted Keycloak/Ory/Zitadel | Avoids maintaining brittle SAML XML parsers and tenant federation |

```text
src/modules/auth/
  password-hasher.ts      # Argon2id PHC wrapper + needsRehash upgrade
  webauthn-service.ts     # Single-use challenge lifecycle + credential store
  identity-linking.ts     # (issuer, sub) mapping + verified-email guard
  auth-service.ts         # Login, lockout/rate-limit hooks, security audit log
```

**Worked Example (unexecuted Argon2id hashing + automatic upgrade in TypeScript):**

```typescript
// Unexecuted example — Argon2id PHC hashing with transparent rehash on login
import argon2 from "argon2";

const ARGON2_OPTS: argon2.Options = {
  type: argon2.argon2id,
  memoryCost: 19456, // 19 MiB OWASP minimum baseline
  timeCost: 2,
  parallelism: 1,
};

export async function hashPassword(plain: string): Promise<string> {
  return argon2.hash(plain.normalize("NFKC"), ARGON2_OPTS);
}

export async function verifyAndMaybeRehash(
  storedHash: string,
  plain: string,
): Promise<{ ok: boolean; upgradedHash?: string }> {
  const normalized = plain.normalize("NFKC");
  if (!(await argon2.verify(storedHash, normalized))) return { ok: false };
  if (argon2.needsRehash(storedHash, ARGON2_OPTS)) {
    return { ok: true, upgradedHash: await argon2.hash(normalized, ARGON2_OPTS) };
  }
  return { ok: true };
}
```

**Which rule applies, by section of NIST SP 800-63B-4:**

| Situation | Requirement | Section |
|---|---|---|
| Password is the only factor | At least 15 characters | 3.1.1.2 |
| Password is one of two factors | At least 8 characters | 3.1.1.2 |
| Any login that claims AAL2 | Offer at least one phishing-resistant option | 2.2.2 |
| Code or link sent by email | SHALL NOT be used for out-of-band authentication | 3.1.3.1 |
| Lost authenticator | Follow the account recovery procedures; an emailed code there is recovery, not a second factor | 4.2 |

Consequence: "password plus emailed code" is single-factor login, so the 15-character rule applies. If the same mailbox also resets the password, whoever controls the mailbox controls the account. Recovery must therefore be as strong as login: require a saved recovery code or a second registered authenticator for accounts with MFA, notify every registered address, and delay sensitive changes after a recovery. The last sentence is this library's recommendation; read section 4.2 for the exact normative conditions.

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low–Medium using audited Argon2id + WebAuthn libraries (`@simplewebauthn/server`, `go-webauthn`, `py_webauthn`); High if implementing custom SAML/OIDC IdP servers.
- **Performance & scalability**: Memory-hard KDFs consume 19–64 MiB RAM per concurrent login; isolate verification behind a bounded worker pool / concurrency semaphore so credential-stuffing traffic cannot OOM the API process.
- **Testing strategy**: Automated tests for NFKC Unicode normalization, uniform error/timing on invalid accounts, automatic rehash upgrades, single-use WebAuthn challenge replay rejection, and blocked unverified-email account linking.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Forgetting to revoke all active sessions on password reset; permitting unlimited TOTP/OTP guesses without per-account backoff; storing TOTP shared secrets in plaintext instead of envelope-encrypted columns; trusting `email_verified: false` from OAuth providers; silently truncating passwords at 72 bytes with `bcrypt`.
- **Multi-agent guidance**: Treat `src/modules/auth/` as high-blast-radius code—require independent `role.security-auditor` sign-off on every diff touching hashing, MFA, or recovery.
- **Compatible approaches**: Pair with [Sessions and OAuth 2.0](./sessions-and-oauth.md), [Authorization and Access Control](./authorization-and-access-control.md), and [Secrets, Keys, and TLS](./secrets-keys-and-tls.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Argon2id password + breached-password screening + WebAuthn/TOTP MFA + database-backed opaque sessions.
- **Migration path**: Local Argon2id + opaque sessions -> add WebAuthn passkeys & TOTP -> add OIDC federation keyed on `(issuer, sub)` -> adopt enterprise SAML/SCIM IdP when customer contracts require it.
- **Validation checklist**:
  - [ ] Passwords hashed with Argon2id (or approved KDF fallback) and >= 128-bit unique salts.
  - [ ] Password policy aligns with NIST SP 800-63B-4 (min 8 w/ MFA or 15 single-factor, >= 64 max, breached-list check, no forced rotation).
  - [ ] Federated accounts keyed by `(issuer, sub)` with verified-email linking guard.
  - [ ] Login, OTP, and recovery endpoints enforce rate limits and anti-enumeration.

> **Verification note (Stage 3C — NIST SP 800-63B-4):** Under NIST SP 800-63B-4, single-factor (password-only) authentication **SHALL** require at least **15 characters** (shorter >= 8 char passwords are permitted only when paired with MFA). Email links/codes are **not** NIST-compliant out-of-band (OOB) authenticators; distinguish account recovery flows from authenticator verification.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://csrc.nist.gov/pubs/sp/800/63/b/4/final | NIST | NIST SP 800-63B-4 (Final, July 31, 2025) | 2026-12-21 | Password length/composition rules, breached-credential checks, and synced passkey/MFA assurance levels |
| https://asvs.owasp.org/ | OWASP Foundation | OWASP ASVS 5.0.0 (May 30, 2025) | 2026-12-21 | Authentication, credential storage, and MFA verification requirements |
| https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html | OWASP Foundation | OWASP Password Storage Cheat Sheet (current) | 2026-12-21 | Argon2id minimum memory/iteration parameters and KDF fallback order |
| https://www.w3.org/TR/webauthn-2/ | W3C | Web Authentication (WebAuthn) Level 2 Recommendation | 2026-12-21 | Phishing-resistant public-key passkey registration and assertion protocol |
