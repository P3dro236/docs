<!-- Additive fragment for GAP-017 (A147: knowledge/operations/git-workflow-and-worktrees.md) -->
<!-- Target heading: ### Practical Implementation (Unexecuted Worktree Lifecycle) -->

#### Signed-Commit Verification Workflow (SSH vs. GPG) and Signature Validity vs. Signer Trust

- **Realistic constraint**: A team enforcing SLSA Source Track hygiene on protected `staging` and `main` branches wants every commit and release tag cryptographically verified both locally and in CI, without forcing every contributor to maintain a complex PGP Web-of-Trust keyring.
- **Two viable choices (starting with the simplest adequate option)**:
  1. **Git SSH commit signing (`gpg.format = ssh`) with a versioned, protected `allowed_signers` file (simplest adequate option)**: Reuses standard `ed25519` SSH keys (or hardware-backed `sk-ssh-ed25519@openssh.com` FIDO2 keys), avoids GnuPG daemon/keyserver friction, and lets CI verify commits natively via `git -c gpg.ssh.allowedSignersFile=... verify-commit` (Git 2.34+; documented in `git-config(1)` and `gitformat-signature(5)`).
  2. **OpenPGP / GPG signing (`gpg.format = openpgp`) with curated CI keyring or X.509/Sigstore `gitsign`**: Required when enterprise policy mandates PGP subkey revocation chains, existing smartcard PGP hardware keys, or keyless OIDC transparency-log signing.
- **Failure that changes the answer**:
  - **Conflating signature validity with signer trust**: A commit signed by a syntactically valid key that is *not* listed in `gpg.ssh.allowedSignersFile` (or an untrusted GPG key) has a mathematically valid signature over the commit bytes, yet **zero verified trust** (`git log --format="%G?"` returns `U` instead of `G`, and `git verify-commit` exits non-zero because trust is undefined per `git-config(1)`).
  - **Self-approval bypass in CI**: Reading `allowed_signers` from the untrusted pull request's head commit allows an attacker to append their own public key in the same PR and pass verification. CI must always load `allowed_signers` from the protected base ref (`origin/main` or `origin/staging`) or a protected CI secret/artifact.
  - **Forgotten key rotation / expiry**: Revoking a leaked key without adding a `valid-before` timestamp in `allowed_signers` retroactively breaks verification of historical commits signed before compromise.
- **Cost of changing course**:
  - Switching a team from unsigned commits to SSH signing takes minutes per developer (`git config`) plus one protected `allowed_signers` file and CI job. Migrating from GPG to SSH keeps historical GPG-signed commits verifiable if the old public keyring remains archived for historical audits, while new commits sign with SSH.

#### Reproducible SSH/GPG Configuration, `allowed_signers`, and CI Verification

The following unexecuted shell commands configure Git SSH commit/tag signing, define a scoped `allowed_signers` file (`namespaces="git"`), and verify signatures locally with `git log --show-signature`.

```bash
# Developer local setup (SSH signing with Ed25519 key)
git config --global gpg.format ssh
git config --global user.signingkey ~/.ssh/id_ed25519_signing.pub
git config --global commit.gpgsign true
git config --global tag.gpgsign true
git config --global gpg.ssh.allowedSignersFile ~/.config/git/allowed_signers

# Example allowed_signers entry (principal, explicit git namespace, optional validity window, key)
# alice@example.com namespaces="git" valid-after="20260101" ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAI...

# Inspect signature status and trust codes on recent commits
git log --show-signature -n 5
git log --format="%H %G? %GS %GK" origin/staging..HEAD
```

The following unexecuted GitHub Actions CI step verifies every commit in a pull request against the **protected base branch's** `.github/allowed_signers` file (never the PR head's copy) and rejects any commit whose `%G?` trust status is not `G` (good, valid, trusted signature).

```yaml
- name: Verify commit signatures against protected base allowed_signers
  run: |
    set -euo pipefail
    git show "origin/${GITHUB_BASE_REF}:.github/allowed_signers" > /tmp/trusted_signers
    for sha in $(git rev-list "origin/${GITHUB_BASE_REF}..HEAD"); do
      status=$(git -c gpg.ssh.allowedSignersFile=/tmp/trusted_signers log -1 --format="%G?" "$sha")
      if [ "$status" != "G" ]; then
        echo "Commit $sha failed trusted signature verification (status=$status)" >&2
        git -c gpg.ssh.allowedSignersFile=/tmp/trusted_signers log -1 --show-signature "$sha" >&2
        exit 1
      fi
    done
```

- **Observable acceptance test (isolated verification fixture)**: In a disposable temporary Git repository, generate two synthetic ephemeral `ed25519` keys (`trusted_key` and `untrusted_key`), register only `trusted_key` in a fixture `allowed_signers` file, and create three commits: (1) unsigned (`%G? == N`), (2) signed with `untrusted_key` (cryptographically valid signature, untrusted signer: `%G? != G`, `git verify-commit` exits non-zero), and (3) signed with `trusted_key` (`%G? == G`, `git verify-commit` exits `0`). Confirm the CI verification loop rejects commits (1) and (2) and accepts only commit (3).
