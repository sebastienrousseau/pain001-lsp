<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# pkg/

Distribution channels for `pain001-lsp`. This directory documents what ships
today and how downstream packagers stage and verify releases.

| Format | Status | Where |
| :--- | :--- | :--- |
| PyPI wheel and sdist | Shipped on every tag via OIDC trusted publishing with SLSA provenance and SBOMs | `.github/workflows/release.yml` |
| Container image (GHCR, linux/amd64 + arm64) | Shipped on every tag and on `main` | `.github/workflows/docker.yml`, `Dockerfile` |
| VS Code extension (`.vsix`) | Attached to every GitHub release | `.github/workflows/vscode-extension.yml` |
| Unix staged tree (`bin`, `man1`, bash/zsh/fish completions) | Generated at build time via `make DESTDIR=... install` | `GNUmakefile`, `scripts/gen_cli_docs.py` |
| deb, rpm, Homebrew, AUR, Nix | Not maintained upstream; Repology tracks zero distros today | [`docs/packaging.md`](../docs/packaging.md) |
| Standalone static (`musl`) binaries | Not applicable: pure-Python CPython entry point | [`docs/packaging.md`](../docs/packaging.md) |

- [`VERIFY.md`](VERIFY.md): verify signed tags, wheels, SLSA provenance,
  Sigstore bundles and SBOMs.
- [`docs/packaging.md`](../docs/packaging.md): maintainer notes (licence grant,
  toolchain floor, pin model, reproducible builds, offline tests).
