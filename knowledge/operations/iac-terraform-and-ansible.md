---
id: knowledge.operations.terraform
title: "Reproducible Infrastructure as Code: Terraform (1.17) / OpenTofu (1.13) and Ansible (core 2.22)"
kind: knowledge
domain: operations
status: active
version: 0.1.0
aliases: [iac, terraform, opentofu, hcl, ansible, configuration-management, reproducible-infra, knowledge.operations.ansible]
covers: [knowledge.operations.terraform, knowledge.operations.ansible]
tags: [operations, terraform, opentofu, ansible, iac, reproducible-infra]
depends_on: [core.approvals, core.security-policy, knowledge.security.secrets]
related: [knowledge.operations.cloud, knowledge.operations.linux]
sources: ["https://opentofu.org/docs/language/state/encryption/", "https://developer.hashicorp.com/terraform/language", "https://docs.ansible.com/projects/ansible/latest/reference_appendices/release_and_maintenance.html"]
updated: 2026-12-21
---

# Reproducible Infrastructure as Code: Terraform (1.17) / OpenTofu (1.13) and Ansible (core 2.22)

## Problem, Applicability, and Counterexamples

Eliminates fragile hand-clicked "snowflake servers" and cloud-console drift by declaring networks, DNS, databases, IAM policies, and Linux host configuration in version-controlled, reviewable, reproducible code.

**When to use**: Provisioning cloud infrastructure (`Terraform`/`OpenTofu`) and hardening/configuring Linux VMs, VPS nodes, or home servers (`Ansible`) whenever an environment must be audited, replicated (staging == production), or rebuilt cleanly after failure.

**When to avoid / Counterexamples**:
- Do not use Terraform to manage application container deployments inside Kubernetes or rapidly changing app configs—use GitOps/Compose/CI for app rollouts and reserve Terraform/OpenTofu for slower-changing infrastructure primitives.
- Do not use Ansible to imperatively patch application binaries inside running Docker containers—rebuild immutable container images instead!

## Mechanism and Worked Example

### Declarative Provisioning with Terraform (1.17) and OpenTofu (1.13)
**Verified ecosystem state (Dec 2026)**:
- **Terraform 1.17.x** (`1.17.0` Oct 21, 2026 / `1.17.2` Nov 2026; owned by IBM under **BSL 1.1** source-available license; note **CDK for Terraform / CDKTF was deprecated and archived on Dec 10, 2025**—migrate any CDKTF projects to HCL via `cdktf synth --hcl` or Pulumi/native SDKs!).
- **OpenTofu 1.13.x** (`1.13.9` Nov 2026; **CNCF sandbox project** under OSI-approved **MPL 2.0**): drop-in HCL-compatible open-source fork adding **native client-side state & plan encryption**, OCI registry sourcing for modules/providers, `provider for_each`, and resource `enabled` arguments.
- **Decision rule**: Choose **OpenTofu** when OSI open-source licensing, vendor neutrality, or native client-side state encryption matter; stay on **Terraform** when already standardized on HCP Terraform / Terraform Enterprise or Terraform Policy GA (1.17).
- **Mandatory IaC invariants**:
  1. **Remote, encrypted, locked state**: Never store `terraform.tfstate` locally or commit it to Git (state files contain sensitive attributes in plaintext unless client-encrypted in OpenTofu!). Use remote encrypted object storage with state locking (S3 native lockfile / GCS / Azure Blob) and **separate state files per environment** (`staging/` vs. `production/`—never rely on workspaces alone for prod blast-radius isolation!).
  2. **Plan-before-apply & drift detection**: Run `tofu/terraform plan -out=tfplan` on PRs, review exact `destroy`/`replace` actions carefully (especially on databases and VPCs—protect stateful resources with `lifecycle { prevent_destroy = true }`), and apply only after explicit approval (`core/approvals.md`).
  3. **Pin provider & module versions** strictly and commit `.terraform.lock.hcl`.

### Idempotent Host Configuration with Ansible (`ansible-core` 2.22)
**Verified baseline (Dec 2026)**: **Ansible Community Package 15.x** / **`ansible-core 2.22`** (GA Nov 2, 2026; EOL May 2028; Python 3.13–3.15 control node; **SSH pipelining enabled by default** for faster execution).
- **Role in modern stacks**: Pair **OpenTofu/Terraform** (provisions the VM, DNS, firewall, object bucket) with **Ansible** (configures Linux OS hardening: SSH key-only + disable root password login, UFW/nftables, unattended security upgrades, Docker Engine, `sysctl`, WireGuard, backup timers) via agentless SSH.
- **Idempotency invariant**: Every playbook must converge to `changed=0` on a second run. Prefer declarative native modules (`ansible.builtin.apt`, `template`, `systemd_service`, `ufw`, `copy`) over raw `shell`/`command` tasks (if unavoidable, guard with `creates:`/`changed_when:`). Encrypt secrets via **Ansible Vault** or fetch dynamically from a secrets manager; never commit plaintext passwords in `group_vars/`.

**Worked Example (unexecuted OpenTofu client-side state encryption + Ansible hardened SSH task):**

```hcl
# backend.tf (unexecuted example — OpenTofu encrypted remote state + lifecycle guard)
terraform {
  required_version = ">= 1.13.0"
  encryption {
    key_provider "pbkdf2" "state_key" { passphrase = var.state_passphrase }
    method "aes_gcm" "gcm" { keys = key_provider.pbkdf2.state_key }
    state {
      method   = method.aes_gcm.gcm
      enforced = true
    }
  }
  backend "s3" {
    bucket       = "org-iac-state-prod"
    key          = "prod/core.tfstate"
    region       = "us-east-1"
    encrypt      = true
    use_lockfile = true
  }
}
```

```yaml
# roles/hardening/tasks/ssh.yml — idempotent SSH hardening
# sshd keeps the FIRST value it reads and includes files in lexical order. A "99-" file loses to
# 50-cloud-init.conf, which often sets "PasswordAuthentication yes". Confirm key login in a second session first.
- name: Enforce SSH key-only authentication and disable root password login
  ansible.builtin.copy:
    dest: /etc/ssh/sshd_config.d/00-hardening.conf
    mode: "0600"
    content: |
      PermitRootLogin no
      PasswordAuthentication no
      KbdInteractiveAuthentication no
    validate: "/usr/sbin/sshd -t -f %s"
  notify: Reload sshd

- name: Read the effective SSH configuration
  ansible.builtin.command: /usr/sbin/sshd -T
  register: sshd_effective
  changed_when: false

- name: Fail if another file overrides the hardening
  ansible.builtin.assert:
    that:
      - "'passwordauthentication no' in sshd_effective.stdout_lines"
      - "'permitrootlogin no' in sshd_effective.stdout_lines"
```

**After a partial apply.** An `apply` is not a transaction. Resources created before the failure exist and are in the state; a resource whose creation failed midway is marked tainted; the rest were never started. In a test with OpenTofu 1.11 and three dependent resources where the second failed, the state held the first and a tainted second, and the next plan proposed one replacement and one creation, without touching the first.

1. Stop other runs. Do not delete the lock unless you have confirmed that its owner is dead.
2. Copy the state (`tofu state pull > before.tfstate`; it contains secrets). If the run ended with `errored.tfstate`, the remote state is stale: recover that file first with `tofu state push`.
3. Run `tofu plan -refresh-only` to see what differs from reality, and look in the provider console for objects missing from the state. An object created just before a crash may need `import`.
4. Fix the cause and run a normal `plan`. **Read every replacement.** Tainted means "destroy and create": for a database that is in fact healthy, use `untaint`.
5. Apply the reviewed plan file.

Do not repair the difference by hand in the console, which adds drift. Ansible is different: it keeps no state, so after a failure fix the cause and run the playbook again. That is safe only if its tasks are idempotent.

## Implementation Cost and Maintenance

- **Setup & maintenance**: Medium upfront authoring (1–2 days for a clean base module/playbook); pays back immediately the first time you rebuild a VPS/region or spin up an exact `staging` mirror in 5 minutes instead of 2 days of console clicking.
- **Performance & scalability**: Split giant monolithic Terraform states into layered states (`01-network`, `02-data`, `03-compute`) so plans finish in seconds and limit blast radius.
- **Testing strategy**: Run `tofu validate`, `tflint`, `trivy config` / `checkov` in CI for IaC; run `ansible-lint`, `--check --diff` dry runs, and **Molecule** (ephemeral Docker/VM convergence + idempotency second-run test) for Ansible roles.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Committing `terraform.tfstate` or `*.tfvars` secrets to Git; mixing `staging` and `production` in one state file; approving `terraform apply -auto-approve` in CI without human inspection of destructive `replace` plans; adopting archived CDKTF (`Dec 2025 EOL`); writing non-idempotent Ansible `shell:` scripts that break on re-run or lock you out of SSH (always use `validate: "/usr/sbin/sshd -t -f %s"`!).
- **Multi-agent guidance**: Agents may author HCL/Ansible and run read-only `validate`/`plan`/`--check`, but MUST obtain explicit user approval (`core/approvals.md`) before executing `apply`, modifying live cloud resources, or committing new paid infrastructure.
- **Compatible approaches**: Pair with [Linux, VPS, and Home Server](./linux-vps-and-home-server.md) and [Cloud Strategy and Cost Optimization](./cloud-and-cost-optimization.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Cloud-init YAML + one small idempotent Ansible playbook for single-VPS / home-server hardening; OpenTofu with remote encrypted state for cloud resources.
- **Migration path**: Manual cloud-init -> idempotent Ansible roles + OpenTofu core state -> layered per-environment states + automated drift detection + CI policy checks.
- **Validation checklist**:
  - [ ] Remote state is encrypted, locked, versioned, and isolated per environment (`staging` != `production`).
  - [ ] Stateful DBs/buckets carry `prevent_destroy = true`; plans are inspected before apply.
  - [ ] Ansible playbooks pass `ansible-lint`, `--check --diff`, and achieve `changed=0` on repeated runs.
  - [ ] Zero CDKTF dependencies (deprecated Dec 2025) and zero plaintext secrets in Git.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://opentofu.org/docs/language/state/encryption/ | OpenTofu / CNCF | OpenTofu Documentation (v1.13.x, Nov 2026) | 2026-12-21 | MPL-2.0 CNCF IaC engine, client-side state/plan encryption, and HCL compatibility |
| https://developer.hashicorp.com/terraform/language | HashiCorp / IBM | Terraform Documentation (v1.17.x, Oct–Nov 2026; CDKTF archived Dec 2025) | 2026-12-21 | Declarative HCL provisioning, BSL 1.1 license, remote state locking, and lifecycle rules |
| https://docs.ansible.com/projects/ansible/latest/reference_appendices/release_and_maintenance.html | Ansible Community / Red Hat | Ansible Community 15.x & ansible-core 2.22 Release Matrix (Nov 2026) | 2026-12-21 | Current ansible-core 2.22 lifecycle, default pipelining, and Python 3.13-3.15 support |
