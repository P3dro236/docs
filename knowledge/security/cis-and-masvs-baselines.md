---
id: knowledge.security.cis
title: "CIS Hardening Benchmarks and Mobile Security Baselines (OWASP MASVS / MASTG v2)"
kind: knowledge
domain: security
status: active
version: 0.1.0
aliases: [cis, cis-benchmarks, masvs, mastg, mobile-security, hardening-baselines, knowledge.security.masvs]
covers: [knowledge.security.cis, knowledge.security.masvs]
tags: [security, cis, masvs, mobile, hardening]
depends_on: [core.security-policy, knowledge.security.supply-chain]
related: [knowledge.security.containers, knowledge.security.secrets]
sources: ["https://www.cisecurity.org/cis-benchmarks", "https://mas.owasp.org/news/2026/07/04/mastg-v200-release/", "https://developer.android.com/privacy-and-security/security-config"]
updated: 2026-12-21
---

# CIS Hardening Benchmarks and Mobile Security Baselines (OWASP MASVS / MASTG v2)

## Problem, Applicability, and Counterexamples

Replaces ad-hoc server and mobile security checklists with consensus, auditable, versioned baseline standards mapped directly to automated configuration checks and mobile security tests.

**When to use**: Hardening production Linux/Docker/Kubernetes/PostgreSQL/cloud environments (CIS) or shipping Android/iOS mobile applications (OWASP MASVS + MASTG).

**When to avoid / Counterexamples**:
- Never blindly apply CIS Level 2 ("defense-in-depth, high operational impact") toggles to a live host without staging verification—strict kernel/SSH/SELinux controls can lock out operators or break legitimate workloads.
- Do not rely on client-side mobile obfuscation or root/jailbreak detection (MAS-R) as a replacement for server-side authentication and authorization.

## Mechanism and Worked Example

### CIS Benchmarks and Automated Configuration Baselines
**CIS Benchmarks** define consensus configuration hardening baselines across Level 1 (practical, minimal service disruption—default target for production hosts/clusters) and Level 2 (high-security environments accepting operational trade-offs).
- **Codify in IaC**: Encode CIS settings in `knowledge.operations.terraform`, `knowledge.operations.ansible`, and container manifests rather than hand-tuning servers via SSH.
- **Continuous compliance**: Run automated scanners (`kube-bench`, `Checkov`, `Trivy config`, `OpenSCAP`) in CI/CD and maintain an explicit, reviewed exceptions file for any justified deviation.

### Mobile Application Security (OWASP MASVS 2.x & MASTG v2.0.0)
In **OWASP MASVS 2.x** paired with **OWASP MASTG v2.0.0** (released July 4, 2026):
- **Decoupled modular architecture**: MASVS 2.x keeps platform-agnostic security controls (`MASVS-STORAGE`, `MASVS-CRYPTO`, `MASVS-AUTH`, `MASVS-NETWORK`, `MASVS-PLATFORM`, `MASVS-CODE`, `MASVS-RESILIENCE`, and `MASVS-PRIVACY`) stable while **MASTG v2.0.0** organizes weaknesses (`MASWE-****`) and executable platform tests (`MASTG-TEST-****`) mapped into verification profiles (**L1** baseline, **L2** defense-in-depth, **R** resilience, **P** privacy).
- **Mandatory mobile engineering invariants**:
  1. Store sensitive tokens exclusively in hardware-backed Android Keystore / iOS Keychain (never unencrypted `SharedPreferences`, external storage, or plain SQLite—`MASWE-0007`).
  2. Enforce strict TLS certificate validation via platform network security configs (`network_security_config.xml` / ATS); avoid brittle static leaf certificate pinning unless automated backup-pin rotation is engineered.
  3. Validate all custom URL scheme, Universal Link, App Link, IPC/Intent, and WebView inputs (`MASTG-TEST-0370`, `MASTG-TEST-0395`).
  4. Disable sensitive screen snapshots/clipboard leaks and Android cloud backup (`android:allowBackup="false"` or explicit exclusion rules) for high-sensitivity screens.

**Worked Example (unexecuted Android `network_security_config.xml` blocking cleartext traffic):**

```xml
<!-- res/xml/network_security_config.xml (unexecuted example — MASVS-NETWORK baseline) -->
<network-security-config>
  <base-config cleartextTrafficPermitted="false">
    <trust-anchors>
      <certificates src="system" />
    </trust-anchors>
  </base-config>
</network-security-config>
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low–Medium for CIS Level 1 IaC scanners and MASVS L1/P mobile baselines; High for MASVS L2/R (reverse-engineering resilience, dynamic Frida/MASTG instrumentation, and regular mobile pentesting).
- **Maintenance impact**: Re-evaluate CIS rules on major OS/Kubernetes upgrades and re-run MASTG checks whenever adding new deep links, WebViews, or native SDKs.
- **Testing strategy**: Run Checkov/Trivy IaC checks on every infra PR; map mobile QA security regression suites directly to `MASTG-TEST-****` IDs.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Applying CIS scripts manually over SSH (causes immediate configuration drift); hardcoding API keys inside Android APK/iOS IPA resources; pinning a single TLS leaf cert without a rotation strategy (bricks older mobile installs on cert renewal); relying on WebViews for OAuth login instead of Custom Tabs / `ASWebAuthenticationSession`.
- **Multi-agent guidance**: Instruct mobile and infra agents to reference explicit CIS Benchmark version + Level or explicit `MASVS-*` / `MASTG-TEST-*` identifiers in PR acceptance criteria.
- **Compatible approaches**: Pair with [Container and Network Hardening](./container-and-network-hardening.md) and [Sessions and OAuth 2.0](./sessions-and-oauth.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: CIS Level 1 automated CI scan (`Trivy config` / `Checkov`) for infra; OWASP MASVS `L1` + `P` (system TLS, Keychain/Keystore, validated deep links, no cleartext) for all mobile releases.
- **Migration path**: Baseline L1 checks -> documented exceptions file -> automated periodic CIS/MASTG compliance verification -> L2/R controls only for high-value regulated apps.
- **Validation checklist**:
  - [ ] Infrastructure configs pass automated CIS Level 1 scanning with documented exceptions.
  - [ ] Mobile app blocks cleartext traffic and stores all secrets in Keystore/Keychain.
  - [ ] All custom URL schemes, Universal/App Links, and WebViews validate source and inputs.
  - [ ] Zero privileged server decisions rely on client-side mobile tamper checks.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://www.cisecurity.org/cis-benchmarks | Center for Internet Security (CIS) | CIS Benchmarks (current) | 2026-12-21 | Consensus Level 1 and Level 2 configuration hardening baselines |
| https://mas.owasp.org/news/2026/07/04/mastg-v200-release/ | OWASP Mobile Application Security Project | OWASP MASTG v2.0.0 & MASVS 2.x (July 4, 2026) | 2026-12-21 | Modular MASWE weaknesses, MASTG-TEST IDs, MASVS-PRIVACY, and decoupled L1/L2/R/P verification profiles |
| https://developer.android.com/privacy-and-security/security-config | Android Developers (Google) | Network Security Configuration Documentation (current) | 2026-12-21 | Blocking cleartext HTTP traffic and enforcing system certificate trust anchors |
