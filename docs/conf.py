# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Sphinx configuration for pain001-lsp documentation."""

from __future__ import annotations

import importlib.metadata

project = "pain001-lsp"
author = "Sebastien Rousseau"
copyright = "2023-2026, Sebastien Rousseau"

try:
    release = importlib.metadata.version("pain001-lsp")
except importlib.metadata.PackageNotFoundError:
    release = "0.0.0+dev"
version = ".".join(release.split(".")[:2])

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "sphinx.ext.intersphinx",
    "sphinx_autodoc_typehints",
    "sphinx_copybutton",
    "myst_parser",
]

# MyST options: enable Markdown directives without breaking standard
# CommonMark renders.
myst_enable_extensions = ["colon_fence", "deflist", "linkify"]
# Anchors for "##" and "###" headings, so the README's contents links
# (#install, #features, ...) resolve in the manual as they do on GitHub.
myst_heading_anchors = 3

# Allow myst_parser to ingest the top-level README.md.
source_suffix = {".rst": "restructuredtext", ".md": "markdown"}

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

# Furo theme: lightweight, modern, mobile-friendly.
html_theme = "furo"
html_title = f"pain001-lsp {release}"
# The footer's copyright line, with the author link, comes from
# _templates/page.html; Furo's own line would repeat it unlinked.
html_show_copyright = False
html_context = {"author_year": "2026"}

# Cross-link to pain001's docs and the Python stdlib.
intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "pain001": ("https://docs.pain001.com/", None),
}

# Autodoc defaults.
autodoc_default_options = {
    "members": True,
    "undoc-members": False,
    "show-inheritance": True,
}
autodoc_typehints = "description"
napoleon_google_docstring = True
napoleon_numpy_docstring = False

# Link check (`make linkcheck`, docs-check.yml): retry a slow host
# before calling a link broken, so one network blip does not fail CI.
linkcheck_retries = 3
linkcheck_timeout = 30
# This repository's own files on main are checked offline instead, by
# tests/test_readme.py: a file added on a branch is not on main until the
# branch merges, and GitHub rate-limits the many blob URLs.
linkcheck_ignore = [
    r"https://github\.com/sebastienrousseau/pain001-lsp/(blob|tree)/main/",
    r"https://github\.com/sebastienrousseau/pain001/blob/main/docs/IMPLEMENTATION-PLAN\.md",
    r"https://cloudcdn\.pro/.*",
]
