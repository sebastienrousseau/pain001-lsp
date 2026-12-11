<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Packaging notes for distribution maintainers

This page is for people packaging `pain001-lsp` for a Linux or BSD
distribution, an internal artifact mirror, or a container base. End users
install from PyPI or GHCR; see the README.

## Licence grant

Dual-licensed `Apache-2.0 OR MIT` at your option. Distributions carry PEP 639
`License-Expression: Apache-2.0 OR MIT` metadata and include `LICENSE`,
`LICENSE-APACHE` and `LICENSE-MIT`. Every tracked source and Markdown file
carries an SPDX licence identifier.

## Minimum toolchain policy

Python 3.11 or newer; full policy in [`POLICIES.md`](POLICIES.md). The package
is pure Python with no compiled extensions. Standalone static (`musl`) binaries
are not applicable because the entry point runs on CPython; for a self-contained
deployment artifact, use the digest-pinned multi-arch container image on GHCR.

## Dependency pin model

- `pyproject.toml` declares ranges (`pain001 >= 0.0.96, < 1`,
  `pygls >= 2.1, < 4`, `jsonschema >= 4.17, < 5`); `poetry.lock` pins the
  locked test environment verified in CI.
- `requirements/*.txt` are hash-pinned (`pip install --require-hashes`) for
  CI jobs, the container image, ClusterFuzzLite and release SBOM environments.
- `dependency-baseline.json` and `scripts/check_dependencies.py` hold the
  third-party package count so dependencies do not grow silently.

## Building from source and staged installation

```bash
git clone https://github.com/sebastienrousseau/pain001-lsp
cd pain001-lsp
git checkout v<version>         # signed tag; verify against KEYS.asc
python3 -m build --no-isolation # produces dist/*.whl and dist/*.tar.gz
```

Reproducibility is verified in CI via `make reproducible`
(`scripts/check_reproducible.py`), which builds wheel and sdist twice under
`SOURCE_DATE_EPOCH` and `PYTHONHASHSEED=0` and compares SHA-256 digests.

For FHS staging of the launcher, generated manpage (`pain001-lsp.1`) and shell
completions (bash, zsh, fish), `GNUmakefile` honours `PREFIX` (default
`/usr/local`) and `DESTDIR`:

```bash
make DESTDIR=/tmp/stage PREFIX=/usr install
```

## Offline test execution

From a git checkout with the hash-pinned test dependencies pre-installed:

```bash
pytest tests/ --no-cov -q
```

All unit, stdio end-to-end and fuzz-corpus replay tests run offline against
local synthetic payment records.

## Signature and provenance verification

Release tags are SSH-signed with the key in
[`KEYS.asc`](https://github.com/sebastienrousseau/pain001-lsp/blob/main/KEYS.asc).
Every GitHub release attaches keyless Sigstore signatures (`.sig` / `.pem`),
SLSA Build Level 3 provenance attestations, and SPDX and CycloneDX SBOMs.
Verification commands live in
[`pkg/VERIFY.md`](https://github.com/sebastienrousseau/pain001-lsp/blob/main/pkg/VERIFY.md).

## Distribution status and Repology

`pain001-lsp` is published to PyPI, GHCR (`ghcr.io/sebastienrousseau/pain001-lsp`),
and as a `.vsix` VS Code extension asset on GitHub Releases. Native deb, rpm,
Homebrew, AUR and Nix packages are not yet maintained upstream, so Repology
does not yet list distro repositories for `pain001-lsp`. Distro maintainers who
package `pain001-lsp` are invited to open an issue so the package can be linked.
