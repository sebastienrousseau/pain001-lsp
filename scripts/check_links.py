#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""In-house stdlib link, anchor, image-CDN and author-link checker.

Validates every Markdown file's relative links, intra-document and
cross-document heading anchors, repository ``blob/main`` / ``tree/main``
URLs, the README cloudcdn.pro image invariant (AGENTS.md 7.1.1), and
(when built HTML exists) the mandatory author link on every page
(AGENTS.md 7.1.2).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
REPO_SLUG = "sebastienrousseau/pain001-lsp"
AUTHOR_SNIPPET = (
    '© 2026 <a href="https://sebastienrousseau.com/" '
    'rel="author">Sebastien Rousseau</a>'
)
SKIP_DIRS = {
    ".git",
    ".venv",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "node_modules",
    "_build",
    "build",
    "dist",
    "mutants",
    "htmlcov",
}
SKIP_REL = {"docs/readme-template.md", ".github/pull_request_template.md"}
FENCE_RE = re.compile(r"^(```|~~~).*?^\1", re.MULTILINE | re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
MD_LINK_RE = re.compile(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
REF_LINK_RE = re.compile(r"^\[[^\]]+\]:\s+(\S+)", re.MULTILINE)
HTML_ATTR_RE = re.compile(r'(?:src|href)="([^"]+)"')
HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*$", re.MULTILINE)
SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")


def slugify(heading: str) -> str:
    """Compute GitHub's anchor slug for a Markdown heading."""
    cleaned = re.sub(r"[`*_]|<[^>]+>", "", heading).strip().lower()
    cleaned = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cleaned)
    return re.sub(r"[^\w\- ]", "", cleaned).replace(" ", "-")


def headings_in(path: Path) -> set[str]:
    """Return every heading slug defined in ``path``."""
    prose = FENCE_RE.sub("", path.read_text(encoding="utf-8"))
    return {slugify(h) for h in HEADING_RE.findall(prose)}


def _strip_code(text: str) -> str:
    return INLINE_CODE_RE.sub("", FENCE_RE.sub("", text))


def _markdown_files(root: Path) -> list[Path]:
    found: list[Path] = []
    for path in sorted(root.rglob("*.md")):
        rel = path.relative_to(root)
        if SKIP_DIRS.intersection(rel.parts):
            continue
        if rel.as_posix() in SKIP_REL:
            continue
        found.append(path)
    return found


def _targets(text: str) -> list[str]:
    prose = _strip_code(text)
    return (
        MD_LINK_RE.findall(prose)
        + REF_LINK_RE.findall(prose)
        + HTML_ATTR_RE.findall(prose)
    )


def _check_repo_url(
    root: Path, repo_slug: str, rel: str, target: str
) -> str | None:
    prefix = f"https://github.com/{repo_slug}/"
    if not target.startswith(prefix):
        return None
    rest = target.removeprefix(prefix)
    match = re.match(r"^(?:blob|tree)/main/([^#?\s]+)", rest)
    if match and not (root / match.group(1)).exists():
        return f"{rel}: broken repo main URL {target}"
    return None


def _check_local_target(path: Path, rel: str, target: str) -> str | None:
    file_part, _, anchor = target.partition("#")
    target_path = path if not file_part else (path.parent / file_part)
    if not target_path.exists():
        return f"{rel}: broken link {target}"
    if anchor and target_path.is_file() and target_path.suffix == ".md":
        if anchor not in headings_in(target_path):
            return f"{rel}: broken anchor {target}"
    return None


def _readme_image_errors(readme: Path) -> list[str]:
    if not readme.is_file():
        return []
    text = readme.read_text(encoding="utf-8")
    imgs = re.findall(r'<img\s+[^>]*src="([^"]+)"', text)
    return [
        f"README.md: raw GitHub image prohibited: {src}"
        for src in imgs
        if urlparse(src).hostname == "raw.githubusercontent.com"
    ]


def _target_error(
    root: Path, repo_slug: str, path: Path, rel: str, target: str
) -> str | None:
    if SCHEME_RE.match(target):
        return _check_repo_url(root, repo_slug, rel, target)
    return _check_local_target(path, rel, target)


def check_markdown(root: Path = ROOT, repo_slug: str = REPO_SLUG) -> list[str]:
    """Validate Markdown links, anchors and README image sources."""
    errors = _readme_image_errors(root / "README.md")
    for path in _markdown_files(root):
        rel = path.relative_to(root).as_posix()
        for target in _targets(path.read_text(encoding="utf-8")):
            err = _target_error(root, repo_slug, path, rel, target)
            if err:
                errors.append(err)
    return errors


def check_html_author(html_dir: Path) -> list[str]:
    """Verify every built HTML page carries the AGENTS.md 7.1.2 author link."""
    pages = sorted(html_dir.rglob("*.html"))
    if not pages:
        return [f"{html_dir}: no HTML pages found"]
    skip_names = {"genindex.html", "search.html", "py-modindex.html"}
    missing: list[str] = []
    for page in pages:
        text = page.read_text(encoding="utf-8", errors="replace")
        if page.name in skip_names and "<html" not in text.lower():
            continue
        if AUTHOR_SNIPPET not in text:
            missing.append(
                f"{page.relative_to(html_dir)}: missing author link"
            )
    return missing


def main(argv: list[str] | None = None) -> int:
    """Run Markdown link checks and optional built-HTML author checks."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--repo-slug", default=REPO_SLUG)
    parser.add_argument(
        "--html",
        type=Path,
        default=None,
        help="Built HTML directory to verify for author links.",
    )
    args = parser.parse_args(argv)
    errors = check_markdown(args.root, args.repo_slug)
    html_dir = args.html or (args.root / "docs" / "_build" / "html")
    if args.html is not None or html_dir.is_dir():
        errors.extend(check_html_author(html_dir))
    for error in errors:
        print(f"linkcheck: {error}", file=sys.stderr)
    if errors:
        return 1
    print("linkcheck: all links, anchors and image URLs valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
