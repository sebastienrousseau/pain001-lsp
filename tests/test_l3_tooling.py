# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Tests for CLI options, Unix staging and L3 stdlib verification scripts."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

import pain001_lsp.server as lsp_server
from pain001_lsp import __version__
from pain001_lsp._cli import build_parser

ROOT = Path(__file__).resolve().parents[1]


def _load_script(name: str) -> ModuleType:
    path = ROOT / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def test_cli_version_exits_without_starting_server(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """``--version`` prints the version and exits 0 before ``start_io``."""
    called = False

    def fake_start_io() -> None:
        nonlocal called
        called = True

    monkeypatch.setattr(lsp_server.server, "start_io", fake_start_io)
    with pytest.raises(SystemExit) as exc:
        lsp_server.main(["--version"])
    assert exc.value.code == 0
    assert not called
    assert __version__ in capsys.readouterr().out


def test_gen_cli_docs_writes_manpage_and_completions(tmp_path: Path) -> None:
    """Manpage and bash/zsh/fish completions derive from ``build_parser``."""
    gen = _load_script("gen_cli_docs")
    parser = build_parser()
    assert ".TH" in gen.render_manpage(parser, __version__)
    assert "complete -F" in gen.render_bash(parser)
    assert "#compdef pain001-lsp" in gen.render_zsh(parser)
    assert "complete -c pain001-lsp" in gen.render_fish(parser)
    assert gen.main(["--kind", "all", "--out-dir", str(tmp_path)]) == 0
    assert (tmp_path / "man" / "pain001-lsp.1").is_file()
    for ext in ("bash", "zsh", "fish"):
        assert (tmp_path / "completions" / f"pain001-lsp.{ext}").is_file()


def test_gnumakefile_staged_install_and_uninstall(tmp_path: Path) -> None:
    """``make DESTDIR=... install`` stages the Unix tree and uninstalls it."""
    stage = tmp_path / "stage"
    res = subprocess.run(  # nosec B603 B607 - fixed make argv
        [
            "make",
            f"DESTDIR={stage}",
            f"PYTHON={sys.executable}",
            f"BUILD={tmp_path / 'build'}",
            "install",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, res.stderr
    base = stage / "usr" / "local"
    assert (base / "bin" / "pain001-lsp").is_file()
    assert (base / "share" / "man" / "man1" / "pain001-lsp.1").is_file()
    assert (
        base / "share" / "bash-completion" / "completions" / "pain001-lsp"
    ).is_file()
    assert (
        base / "share" / "zsh" / "site-functions" / "_pain001-lsp"
    ).is_file()
    assert (
        base / "share" / "fish" / "vendor_completions.d" / "pain001-lsp.fish"
    ).is_file()

    unres = subprocess.run(  # nosec B603 B607 - fixed make argv
        ["make", f"DESTDIR={stage}", "uninstall"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert unres.returncode == 0, unres.stderr
    assert not (base / "bin" / "pain001-lsp").exists()


def test_check_api_detects_breakages_and_passes_on_repo() -> None:
    """AST public-API checker catches removed symbols and signature regressions."""
    api = _load_script("check_api")
    old = api.extract_api(
        "def run(a: int, b: int = 1, *, flag: bool = False) -> int:\n"
        "    return a\n"
    )
    new_removed = api.extract_api("X = 1\n")
    assert "run: public symbol removed" in api.compare_apis(old, new_removed)

    new_stricter = api.extract_api(
        "def run(a: int, b: int, *, req: str) -> int:\n    return a\n"
    )
    problems = api.compare_apis(old, new_stricter)
    assert any("required positional args rose" in p for p in problems)
    assert any("added required kw-only args" in p for p in problems)
    assert any("removed keyword parameters" in p for p in problems)

    assert api.main(["--root", str(ROOT)]) == 0


def test_check_dependencies_enforces_ratchet(tmp_path: Path) -> None:
    """Dependency baseline passes on committed tree and rejects increases."""
    deps = _load_script("check_dependencies")
    assert deps.main(["--root", str(ROOT)]) == 0

    (tmp_path / "pyproject.toml").write_text(
        '[project]\ndependencies = ["a>=1", "b>=1"]\n', encoding="utf-8"
    )
    (tmp_path / "dependency-baseline.json").write_text(
        json.dumps({"pyproject.toml:runtime": 1}) + "\n", encoding="utf-8"
    )
    assert deps.main(["--root", str(tmp_path)]) == 1


def test_check_links_passes_on_repo_and_catches_bad_links(
    tmp_path: Path,
) -> None:
    """Link checker passes on repository Markdown and flags broken targets."""
    links = _load_script("check_links")
    assert links.main(["--root", str(ROOT)]) == 0

    (tmp_path / "README.md").write_text(
        '<img src="https://raw.githubusercontent.com/x/y/main/a.gif" />\n'
        "[bad](missing.md)\n",
        encoding="utf-8",
    )
    errs = links.check_markdown(tmp_path, "owner/repo")
    assert len(errs) == 2
