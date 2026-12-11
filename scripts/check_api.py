#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Stdlib AST public-API breakage checker (griffe-equivalent).

Compares every public module's classes, functions and call signatures in
the working tree against the newest ``v*`` git tag, using only Python's
standard-library ``ast`` module so no third-party dependency is added.
"""

from __future__ import annotations

import argparse
import ast
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "pain001_lsp"


@dataclass(frozen=True)
class Signature:
    """Normalized call signature of a public function or method."""

    min_pos: int
    max_pos: int | None
    req_kw: frozenset[str]
    all_kw: frozenset[str]
    has_varkw: bool


def _git(root: Path, *args: str) -> str:
    git = shutil.which("git") or "git"
    res = subprocess.run(  # nosec B603 - fixed git argv
        [git, "-C", str(root), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    return res.stdout if res.returncode == 0 else ""


def baseline_tag(root: Path, package: str = PACKAGE) -> str | None:
    """Return the newest ``v*`` tag containing ``package``, or ``None``."""
    tags = _git(root, "tag", "--list", "v*", "--sort=-v:refname").split()
    for tag in tags:
        if _git(root, "ls-tree", "--name-only", tag, package).strip():
            return tag
    return None


def _trim_self(names: list[str], is_method: bool) -> list[str]:
    if is_method and names and names[0] in {"self", "cls"}:
        return names[1:]
    return names


def _sig_from_args(args: ast.arguments, is_method: bool = False) -> Signature:
    pos_names = _trim_self(
        [a.arg for a in args.posonlyargs] + [a.arg for a in args.args],
        is_method,
    )
    total_pos = len(pos_names)
    kw_names = _trim_self([a.arg for a in args.args], is_method) + [
        a.arg for a in args.kwonlyargs
    ]
    pairs = zip(args.kwonlyargs, args.kw_defaults, strict=True)
    req_kw = frozenset(a.arg for a, d in pairs if d is None)
    return Signature(
        min_pos=total_pos - len(args.defaults),
        max_pos=None if args.vararg is not None else total_pos,
        req_kw=req_kw,
        all_kw=frozenset(kw_names),
        has_varkw=args.kwarg is not None,
    )


def _assigned_names(node: ast.stmt) -> list[str]:
    if isinstance(node, ast.Assign):
        return [t.id for t in node.targets if isinstance(t, ast.Name)]
    if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
        return [node.target.id]
    return []


def _record_node(node: ast.stmt, symbols: dict[str, Signature | str]) -> None:
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        if not node.name.startswith("_"):
            symbols[node.name] = _sig_from_args(node.args)
        return
    if isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
        symbols[node.name] = "class"
        _extract_class_members(node, symbols)
        return
    for name in _assigned_names(node):
        if not name.startswith("_"):
            symbols[name] = "attr"


def extract_api(source: str) -> dict[str, Signature | str]:
    """Extract public top-level symbols and class methods from ``source``."""
    symbols: dict[str, Signature | str] = {}
    for node in ast.parse(source).body:
        _record_node(node, symbols)
    return symbols


def _extract_class_members(
    cls: ast.ClassDef, symbols: dict[str, Signature | str]
) -> None:
    for item in cls.body:
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if item.name == "__init__" or not item.name.startswith("_"):
                symbols[f"{cls.name}.{item.name}"] = _sig_from_args(
                    item.args, is_method=True
                )


def compare_signatures(name: str, old: Signature, new: Signature) -> list[str]:
    """Return breaking changes between ``old`` and ``new`` signatures."""
    issues: list[str] = []
    if new.min_pos > old.min_pos:
        issues.append(
            f"{name}: required positional args rose "
            f"({old.min_pos} -> {new.min_pos})"
        )
    if new.max_pos is not None and (
        old.max_pos is None or new.max_pos < old.max_pos
    ):
        issues.append(
            f"{name}: accepted positional args shrank "
            f"({old.max_pos} -> {new.max_pos})"
        )
    added_req_kw = sorted(new.req_kw - old.req_kw)
    if added_req_kw:
        issues.append(f"{name}: added required kw-only args {added_req_kw}")
    if not new.has_varkw:
        removed_kw = sorted(old.all_kw - new.all_kw)
        if removed_kw:
            issues.append(f"{name}: removed keyword parameters {removed_kw}")
    return issues


def compare_apis(
    old_api: dict[str, Signature | str], new_api: dict[str, Signature | str]
) -> list[str]:
    """Compare two extracted module APIs and report breaking changes."""
    issues: list[str] = []
    for name, old_item in sorted(old_api.items()):
        if name not in new_api:
            issues.append(f"{name}: public symbol removed")
            continue
        new_item = new_api[name]
        if isinstance(old_item, Signature) and isinstance(new_item, Signature):
            issues.extend(compare_signatures(name, old_item, new_item))
        elif type(old_item) is not type(new_item):
            issues.append(f"{name}: symbol kind changed")
    return issues


def _public_modules(files: list[str], package: str) -> list[str]:
    out: list[str] = []
    for rel in sorted(files):
        path = Path(rel)
        if path.parts[0] != package or path.suffix != ".py":
            continue
        parts = path.parts[1:]
        if all(p == "__init__.py" or not p.startswith("_") for p in parts):
            out.append(rel)
    return out


def check_repo(
    root: Path = ROOT, package: str = PACKAGE
) -> tuple[str, list[str]]:
    """Compare ``package`` under ``root`` against its newest ``v*`` tag."""
    tag = baseline_tag(root, package)
    if tag is None:
        return ("none", [])
    old_files = _git(
        root, "ls-tree", "-r", "--name-only", tag, package
    ).split()
    issues: list[str] = []
    for rel in _public_modules(old_files, package):
        current = root / rel
        if not current.is_file():
            issues.append(f"{rel}: public module removed since {tag}")
            continue
        old_src = _git(root, "show", f"{tag}:{rel}")
        new_src = current.read_text(encoding="utf-8")
        for problem in compare_apis(
            extract_api(old_src), extract_api(new_src)
        ):
            issues.append(f"{rel}::{problem}")
    return (tag, issues)


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for ``make api``."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--package", default=PACKAGE)
    args = parser.parse_args(argv)
    tag, issues = check_repo(args.root, args.package)
    if tag == "none":
        print("api: no baseline release tag found; nothing to compare")
        return 0
    for issue in issues:
        print(f"api breakage: {issue}", file=sys.stderr)
    if issues:
        return 1
    print(f"api: no breaking change since {tag}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
