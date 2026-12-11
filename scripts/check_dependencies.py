#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Enforce a non-increasing third-party dependency baseline (AGENTS.md 11.4).

Counts third-party packages declared in ``pyproject.toml``, ``poetry.lock``
(when present) and every ``requirements/*.txt`` file, and fails if any
count rises above ``dependency-baseline.json`` or if an unrecorded
requirements file appears. When a count drops, asks for ``--update`` so
the baseline ratchets downward.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE_NAME = "dependency-baseline.json"
PINNED_RE = re.compile(r"^([A-Za-z0-9_.-]+)==", re.MULTILINE)


def _runtime_count(pyproject_text: str) -> int:
    data = tomllib.loads(pyproject_text)
    poetry_deps = data.get("tool", {}).get("poetry", {}).get("dependencies")
    if isinstance(poetry_deps, dict):
        return sum(1 for k in poetry_deps if k != "python")
    proj_deps = data.get("project", {}).get("dependencies", [])
    return len(proj_deps)


def measure(root: Path = ROOT) -> dict[str, int]:
    """Count third-party dependencies in manifests and lockfiles."""
    counts: dict[str, int] = {}
    pyproject = root / "pyproject.toml"
    if pyproject.is_file():
        counts["pyproject.toml:runtime"] = _runtime_count(
            pyproject.read_text(encoding="utf-8")
        )
    poetry_lock = root / "poetry.lock"
    if poetry_lock.is_file():
        data = tomllib.loads(poetry_lock.read_text(encoding="utf-8"))
        counts["poetry.lock"] = len(data.get("package", []))
    req_dir = root / "requirements"
    if req_dir.is_dir():
        for req in sorted(req_dir.glob("*.txt")):
            rel = req.relative_to(root).as_posix()
            pkgs = set(PINNED_RE.findall(req.read_text(encoding="utf-8")))
            counts[rel] = len(pkgs)
    return counts


def compare(current: dict[str, int], baseline: dict[str, int]) -> list[str]:
    """Report increases, unrecorded lockfiles, or unratcheted decreases."""
    problems: list[str] = []
    for key, value in sorted(current.items()):
        if key not in baseline:
            problems.append(
                f"{key}: unrecorded dependency set ({value} packages)"
            )
        elif value > baseline[key]:
            problems.append(
                f"{key}: third-party dependency count rose from "
                f"{baseline[key]} to {value}"
            )
        elif value < baseline[key]:
            problems.append(
                f"{key}: count shrank from {baseline[key]} to {value}; "
                "run with --update to ratchet the baseline down"
            )
    for key in sorted(set(baseline) - set(current)):
        problems.append(
            f"{key}: removed; run with --update to shrink the baseline"
        )
    return problems


def _write_baseline(path: Path, current: dict[str, int]) -> int:
    if path.is_file():
        existing = json.loads(path.read_text(encoding="utf-8"))
        increases = [
            f"{k}: {existing[k]} -> {v}"
            for k, v in current.items()
            if k in existing and v > existing[k]
        ]
        if increases:
            for inc in increases:
                print(f"refusing increase: {inc}", file=sys.stderr)
            return 1
    path.write_text(
        json.dumps(current, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(f"dependencies: wrote {path.name}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Check or update ``dependency-baseline.json``."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument(
        "--update",
        action="store_true",
        help="Write dependency-baseline.json (refuses increases unless new).",
    )
    args = parser.parse_args(argv)
    baseline_path = args.root / BASELINE_NAME
    current = measure(args.root)
    if args.update:
        return _write_baseline(baseline_path, current)
    if not baseline_path.is_file():
        print(f"missing {baseline_path.name}", file=sys.stderr)
        return 1
    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
    problems = compare(current, baseline)
    for problem in problems:
        print(f"dependencies: {problem}", file=sys.stderr)
    if problems:
        return 1
    print("dependencies: within baseline")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
