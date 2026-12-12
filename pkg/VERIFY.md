<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Verifying a pain001-lsp release

Every release is built in GitHub Actions from an SSH-signed tag and ships with
cryptographic material proving its origin and integrity.

## 1. Verify the signed git tag

```bash
git clone https://github.com/sebastienrousseau/pain001-lsp
cd pain001-lsp
git config gpg.ssh.allowedSignersFile KEYS.asc
git verify-tag v0.0.98
```

## 2. Verify wheel and sdist SLSA provenance

```bash
pip download pain001-lsp==0.0.98 --no-deps -d dist/
shasum -a 256 dist/*
gh attestation verify dist/pain001_lsp-0.0.98-py3-none-any.whl \
  --repo sebastienrousseau/pain001-lsp
```

## 3. Verify keyless Sigstore signatures

Download the `.sig` and `.pem` files from the GitHub release page alongside the
wheel or sdist:

```bash
cosign verify-blob \
  --signature pain001_lsp-0.0.98-py3-none-any.whl.sig \
  --certificate pain001_lsp-0.0.98-py3-none-any.whl.pem \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com \
  --certificate-identity-regexp "https://github.com/sebastienrousseau/pain001-lsp/.github/workflows/release.yml@refs/tags/v.*" \
  dist/pain001_lsp-0.0.98-py3-none-any.whl
```

## 4. Inspect CycloneDX and SPDX SBOMs

Each GitHub release attaches `pain001-lsp-v<version>.cdx.json` (CycloneDX) and
`pain001-lsp-v<version>.spdx.json` (SPDX), generated from a clean virtual
environment containing only the hash-pinned runtime set and the built wheel.
