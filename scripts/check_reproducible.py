#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Verify wheel and sdist build reproducibility under SOURCE_DATE_EPOCH.

Builds distributions twice into separate clean temporary directories with
fixed ``SOURCE_DATE_EPOCH`` and ``PYTHONHASHSEED=0`` and requires
identical filenames and SHA-256 digests across both builds.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _epoch(root: Path) -> str:
    env_epoch = os.environ.get("SOURCE_DATE_EPOCH")
    if env_epoch:
        return env_epoch
    git = shutil.which("git") or "git"
    res = subprocess.run(  # nosec B603 - fixed git argv
        [git, "-C", str(root), "log", "-1", "--format=%ct"],
        capture_output=True,
        text=True,
        check=False,
    )
    stamp = res.stdout.strip()
    return stamp if res.returncode == 0 and stamp.isdigit() else "1700000000"


def _build_cmd(root: Path, out_dir: Path) -> list[str]:
    if importlib.util.find_spec("build") is not None:
        return [
            sys.executable,
            "-m",
            "build",
            "--no-isolation",
            "--outdir",
            str(out_dir),
            str(root),
        ]
    poetry = shutil.which("poetry")
    if poetry is not None:
        return [poetry, "-C", str(root), "build", "-o", str(out_dir)]
    raise RuntimeError("neither python -m build nor poetry is installed")


def _digests(directory: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for path in sorted(directory.iterdir()):
        if path.is_file():
            result[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def build_once(root: Path, out_dir: Path, epoch: str) -> dict[str, str]:
    """Build wheel and sdist into ``out_dir`` and return SHA-256 digests."""
    env = {
        **os.environ,
        "SOURCE_DATE_EPOCH": epoch,
        "PYTHONHASHSEED": "0",
        "POETRY_CONFIG_DIR": os.environ.get(
            "POETRY_CONFIG_DIR", "/tmp/pypoetry-config"  # nosec B108
        ),
        "POETRY_CACHE_DIR": os.environ.get(
            "POETRY_CACHE_DIR", "/tmp/pypoetry-cache"  # nosec B108
        ),
    }
    cmd = _build_cmd(root, out_dir)
    res = subprocess.run(  # nosec B603 - fixed build argv
        cmd,
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(f"build failed:\n{res.stdout}\n{res.stderr}")
    digests = _digests(out_dir)
    if not digests:
        raise RuntimeError(f"no artifacts produced in {out_dir}")
    return digests


def check_reproducible(root: Path = ROOT) -> tuple[dict[str, str], list[str]]:
    """Build twice in temporary directories and compare SHA-256 digests."""
    epoch = _epoch(root)
    with tempfile.TemporaryDirectory() as tmp:
        dir_a = Path(tmp) / "a"
        dir_b = Path(tmp) / "b"
        dir_a.mkdir()
        dir_b.mkdir()
        first = build_once(root, dir_a, epoch)
        second = build_once(root, dir_b, epoch)
    errors: list[str] = []
    if set(first) != set(second):
        errors.append(
            f"artifact set differed: {sorted(first)} vs {sorted(second)}"
        )
    for name, digest_a in sorted(first.items()):
        digest_b = second.get(name)
        if digest_b is not None and digest_a != digest_b:
            errors.append(f"{name}: {digest_a} != {digest_b}")
    return first, errors


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for ``make reproducible``."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    try:
        digests, errors = check_reproducible(args.root)
    except RuntimeError as exc:
        print(f"reproducible: {exc}", file=sys.stderr)
        return 1
    for err in errors:
        print(f"reproducible mismatch: {err}", file=sys.stderr)
    if errors:
        return 1
    for name, digest in sorted(digests.items()):
        print(f"{digest}  {name}")
    print("reproducible: both builds are byte-identical")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
