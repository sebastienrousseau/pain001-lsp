# Copyright (C) 2023-2026 Sebastien Rousseau.
# SPDX-License-Identifier: Apache-2.0 OR MIT

"""Command-line argument parser for ``pain001-lsp``.

With no options, ``pain001-lsp`` speaks Language Server Protocol over
standard input and output. ``--help`` and ``--version`` exit immediately
without starting the stdio loop, and ``build_parser`` serves as the
single source of truth for build-time manpage and shell-completion
generation.
"""

from __future__ import annotations

import argparse

from pain001_lsp import __version__


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser for ``pain001-lsp``."""
    parser = argparse.ArgumentParser(
        prog="pain001-lsp",
        description=(
            "Language Server Protocol (LSP) server over stdio for "
            "ISO 20022 pain.001 payment-data files."
        ),
    )
    parser.add_argument(
        "-V",
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
        help="Show the pain001-lsp version and exit.",
    )
    return parser
