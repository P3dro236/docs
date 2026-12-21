---
id: knowledge.security.supply-chain
title: "Software Supply Chain Security (SLSA v1.2), SBOM (CycloneDX v1.7), and NIST SSDF"
kind: knowledge
domain: security
status: active
version: 0.1.0
aliases: [supply-chain, slsa, sbom, cyclonedx, spdx, vex, nist-ssdf, provenance, knowledge.security.sbom, knowledge.security.nist-ssdf]
covers: [knowledge.security.supply-chain, knowledge.security.sbom, knowledge.security.nist-ssdf]
tags: [security, supply-chain, sbom, nist-ssdf, sdlc]
depends_on: [core.security-policy, knowledge.security.threat-modeling]
related: [knowledge.security.cis, knowledge.security.containers]
sources: ["https://slsa.dev/blog/2025/11/announce-slsa-v1.2", "https://cyclonedx.org/specification/overview/", "https://csrc.nist.gov/pubs/sp/800/218/final", "https://csrc.nist.gov/pubs/sp/800/218/a/final"]
updated: 2026-12-21
---

# Software Supply Chain Security (SLSA v1.2), SBOM (CycloneDX v1.7), and NIST SSDF

## Problem, Applicability, and Counterexamples

Protects build pipelines, source repositories, third-party dependencies, and release artifacts against typosquatting, hijacked packages, compromised CI runners, and unpatched transitive vulnerabilities.

**When to use**: Every project consuming third-party open-source dependencies, container base images, CI actions, or pre-trained AI models.

**When to avoid / Counterexamples**:
- Do not engineer custom SLSA Build L3 hermetic build farms for small internal prototypes; start with committed lockfiles, SHA-pinned CI actions, dependency minimization, and automated SBOM + CVE triage.

## Mechanism and Worked Example

### Software Supply Chain Integrity and SLSA v1.2
Follow **SLSA Specification v1.2** (released November 24, 2025, adding the **Source Track** alongside the **Build Track**):
- **Source Track hygiene**: Enforce branch protection on `main`/`staging`, signed commits or verified author identity, mandatory independent code review, and tamper-evident Git revision history.
- **Deterministic dependency pinning**: Commit lockfiles (`package-lock.json`, `pnpm-lock.yaml`, `uv.lock`, `Cargo.lock`, `go.sum`) and install strictly in frozen mode (`npm ci`, `uv sync --frozen`, `cargo build --locked`). Disable unnecessary package install scripts (`npm ci --ignore-scripts`) where feasible.
- **Immutable CI actions**: Pin third-party GitHub Actions to full 40-character commit SHAs (`uses: actions/checkout@<40-char-sha> # v4.x`), never mutable tags (`@v4` or `@main`).
- **Signed build provenance**: Build release artifacts on ephemeral hosted CI runners and emit cryptographically signed in-toto provenance attestations (GitHub Artifact Attestations / Sigstore Cosign) binding output digest -> source commit -> builder identity.

### Software Bill of Materials (CycloneDX v1.7 / SPDX) and VEX
Emit machine-readable SBOMs at build time using **CycloneDX v1.7** (ECMA-424, released October 21, 2025, published December 10, 2025—covering software, external services, cryptographic inventories, and ML/AI models) or **SPDX** (ISO/IEC 5962). Pair SBOMs with **VEX (Vulnerability Exploitability eXchange)** annotations so teams document non-reachable transitive CVEs systematically rather than normalizing scanner ignore flags.

### NIST SSDF (SP 800-218 v1.1 & SP 800-218A)
Anchor secure SDLC controls across NIST SP 800-218 v1.1's four practice groups:
- **PO (Prepare the Organization)**: Security requirements, role accountability, hardened toolchains.
- **PS (Protect the Software)**: Source protection, signed artifacts, tamper-evident archives.
- **PW (Produce Well-Secured Software)**: Threat modeling, vetted components, SAST/SCA/DAST automation.
- **RV (Respond to Vulnerabilities)**: Continuous monitoring, root-cause remediation, coordinated disclosure.
For AI-enabled systems, apply **NIST SP 800-218A** (Final, July 26, 2024), extending SSDF to training/evaluation dataset provenance, safe model serialization (SafeTensors vs. arbitrary-code `pickle`), red-teaming, and output risk controls.

**Worked Example (unexecuted CI SBOM generation + fixed-CVE gate):**

```yaml
# Unexecuted GitHub Actions excerpt — least-privilege OIDC + CycloneDX SBOM
permissions:
  contents: read
  id-token: write
  attestations: write
steps:
  - name: Generate CycloneDX SBOM
    run: syft dir:. -o cyclonedx-json=sbom.cdx.json
  - name: Gate on high/critical CVEs with known upstream fixes (does NOT measure reachability; hides unfixed/unknown-state CVEs)
    run: grype sbom:sbom.cdx.json --fail-on high --only-fixed
```

**Triage with incomplete information.** "A fix exists", "our code reaches it", and "an attacker reaches our code" are three different questions. The gate above answers only the first.

| Fix | Reachable | Exposed to untrusted input | Decision |
|---|---|---|---|
| Yes | Yes or **unknown** | Yes | Upgrade now; block the release |
| Yes | Yes or unknown | No | Upgrade in the normal cycle, with a date |
| Yes | No, with evidence | Any | Record VEX `not_affected` with the justification; upgrade when convenient |
| **No** | Yes or unknown | Yes | Do not wait for a fix: disable the feature, filter the input, isolate the process, or replace the component |
| No | No, with evidence | Any | Record it and check again when the advisory changes |

Treat *unknown* as reachable. An exception needs an owner, a compensating control, and an expiry date of at most 30 days for exposed components, and CI should fail when it expires. Example: a critical flaw without a fix in an image parser that receives user uploads never appears with `--only-fixed`. Run a second, non-blocking report without that flag and review it each week. Active exploitation (the CISA KEV catalog) moves any row up.

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for frozen lockfiles, SHA-pinned CI actions, and CycloneDX SBOM + Grype/Trivy checks; Medium–High for org-wide SLSA Build L2/L3 attestation verification policies.
- **Performance & scalability**: SBOM emission and cached CVE matching add ~10–30 seconds to CI pipelines.
- **Testing strategy**: Enforce lockfile sync, action SHA pinning (`zizmor` / `pinact`), and SCA gates in CI; verify artifact attestation signatures on a clean consumer machine during release drills.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Running `npm install` instead of `npm ci` in CI; referencing mutable GitHub Action tags; auto-merging major dependency bumps without test suites; adding 50 transitive packages for a 10-line helper; treating "zero CVEs" as proof of application security.
- **Multi-agent guidance**: Agents must never add unapproved packages or run unpinned remote `curl | sh` installers; every added dependency requires checking license compatibility, maintenance health, and lockfile diff.
- **Compatible approaches**: Pair with [CIS Benchmarks and OWASP MASVS](./cis-and-masvs-baselines.md) and [Container and Network Hardening](./container-and-network-hardening.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Committed lockfiles + minimal dependencies + SHA-pinned CI actions + CycloneDX SBOM + fixed-CVE CI scan.
- **Migration path**: Lockfiles & SCA -> SHA-pinned CI + SBOM -> Sigstore/GitHub artifact attestations (SLSA Build L2 + Source Track) -> VEX triage + NIST SSDF control mapping.
- **Validation checklist**:
  - [ ] Lockfiles are committed and installed strictly in frozen/locked mode in CI.
  - [ ] All third-party CI actions are pinned to 40-char commit SHAs.
  - [ ] Every release emits a CycloneDX v1.7 (or SPDX) SBOM and signed provenance attestation.
  - [ ] High/critical reachable CVEs are patched or documented via VEX.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://slsa.dev/blog/2025/11/announce-slsa-v1.2 | OpenSSF / SLSA Community | SLSA Specification v1.2 (Nov 24, 2025) | 2026-12-21 | Build Track provenance attestations and newly introduced Source Track controls |
| https://cyclonedx.org/specification/overview/ | OWASP Foundation & Ecma International | CycloneDX v1.7 / ECMA-424 (Released Oct 21, 2025; Published Dec 10, 2025) | 2026-12-21 | SBOM, ML-BOM, cryptographic inventory, and VEX vulnerability exchange model |
| https://csrc.nist.gov/pubs/sp/800/218/final | NIST | NIST SP 800-218 v1.1: Secure Software Development Framework (SSDF) | 2026-12-21 | PO/PS/PW/RV secure SDLC practices |
| https://csrc.nist.gov/pubs/sp/800/218/a/final | NIST | NIST SP 800-218A (Final, July 26, 2024) | 2026-12-21 | SSDF Community Profile for Generative AI and Dual-Use Foundation Models |
