#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Generate the manpage and shell completions from ``build_parser()``.

Derives ``pain001-lsp.1`` (roff) and bash, zsh and fish completion files
directly from :func:`pain001_lsp._cli.build_parser`, keeping the CLI
parser as the single source of truth.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pain001_lsp import __version__  # noqa: E402
from pain001_lsp._cli import build_parser  # noqa: E402


def _options(parser: argparse.ArgumentParser) -> list[tuple[list[str], str]]:
    """Extract ``(flags, help_text)`` pairs from ``parser``."""
    items: list[tuple[list[str], str]] = []
    for action in parser._actions:
        if action.option_strings:
            help_text = (action.help or "").replace("%(prog)s", parser.prog)
            items.append((list(action.option_strings), help_text))
    return items


def render_manpage(parser: argparse.ArgumentParser, version: str) -> str:
    """Render a section-1 roff manpage for ``parser``."""
    prog = parser.prog
    upper = prog.upper()
    desc = parser.description or ""
    lines = [
        f'.TH "{upper}" "1" "2026" "{prog} {version}" "User Commands"',
        ".SH NAME",
        f"{prog} \\- Language Server Protocol server for pain001 files",
        ".SH SYNOPSIS",
        f".B {prog}",
        "[\\fIOPTIONS\\fR]",
        ".SH DESCRIPTION",
        desc,
        ".SH OPTIONS",
    ]
    for flags, help_text in _options(parser):
        joined = ", ".join(f"\\fB{f}\\fR" for f in flags)
        lines.extend([".TP", joined, help_text])
    lines.extend(
        [
            ".SH AUTHOR",
            "Sebastien Rousseau <https://sebastienrousseau.com/>.",
            ".SH SEE ALSO",
            "https://github.com/sebastienrousseau/pain001-lsp",
        ]
    )
    return "\n".join(lines) + "\n"


def render_bash(parser: argparse.ArgumentParser) -> str:
    """Render bash completion script for ``parser``."""
    prog = parser.prog
    fn = "_" + prog.replace("-", "_")
    flags = " ".join(f for pair, _ in _options(parser) for f in pair)
    return (
        f"# bash completion for {prog}\n"
        f"{fn}() {{\n"
        '    local cur="${COMP_WORDS[COMP_CWORD]}"\n'
        f'    COMPREPLY=( $(compgen -W "{flags}" -- "$cur") )\n'
        "}\n"
        f"complete -F {fn} {prog}\n"
    )


def render_zsh(parser: argparse.ArgumentParser) -> str:
    """Render zsh completion script for ``parser``."""
    prog = parser.prog
    specs: list[str] = []
    for flags, help_text in _options(parser):
        escaped = help_text.replace("'", "'\\''").replace("[", "\\[")
        escaped = escaped.replace("]", "\\]")
        for flag in flags:
            specs.append(f"  '{flag}[{escaped}]'")
    joined = " \\\n".join(specs)
    return f"#compdef {prog}\n_arguments \\\n{joined}\n"


def render_fish(parser: argparse.ArgumentParser) -> str:
    """Render fish completion script for ``parser``."""
    prog = parser.prog
    lines = [f"# fish completion for {prog}"]
    for flags, help_text in _options(parser):
        parts = [f"complete -c {prog}"]
        for flag in flags:
            if flag.startswith("--"):
                parts.append(f"-l {flag[2:]}")
            elif flag.startswith("-") and len(flag) == 2:
                parts.append(f"-s {flag[1:]}")
        escaped = help_text.replace("'", "\\'")
        parts.append(f"-d '{escaped}'")
        lines.append(" ".join(parts))
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    """Write the manpage, shell completions, or both under ``--out-dir``."""
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--kind",
        choices=("all", "man", "completions"),
        default="all",
        help="Which artifacts to generate.",
    )
    cli.add_argument(
        "--out-dir",
        type=Path,
        default=ROOT / "build",
        help="Output build directory.",
    )
    args = cli.parse_args(argv)
    target = build_parser()
    prog = target.prog
    if args.kind in ("all", "man"):
        man_dir = args.out_dir / "man"
        man_dir.mkdir(parents=True, exist_ok=True)
        (man_dir / f"{prog}.1").write_text(
            render_manpage(target, __version__), encoding="utf-8"
        )
    if args.kind in ("all", "completions"):
        comp_dir = args.out_dir / "completions"
        comp_dir.mkdir(parents=True, exist_ok=True)
        (comp_dir / f"{prog}.bash").write_text(
            render_bash(target), encoding="utf-8"
        )
        (comp_dir / f"{prog}.zsh").write_text(
            render_zsh(target), encoding="utf-8"
        )
        (comp_dir / f"{prog}.fish").write_text(
            render_fish(target), encoding="utf-8"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
