# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT

.PHONY: help dev test lint format type-check security complexity versions \
	dependencies api man completions reproducible clean examples \
	doc-coverage spelling docs linkcheck demo mutate check

# Mutation score floor for the language-server handlers: 87.9% (775 of
# 882) on 2026-09-18, up from 76.5% before the diagnostic-shape tests. The
# floor sits under it so one flaky mutant cannot block a release. Raise it
# when the score rises; never lower it to make a red run green.
MUTATION_FLOOR ?= 85

PYTHON ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
POETRY ?= poetry
RUN ?= $(if $(wildcard .venv/bin/python),.venv/bin/,$(POETRY) run )
VHS ?= vhs
BUILD ?= build
# Every directory of Python the linters and formatter cover, here and in CI.
PY_PATHS = pain001_lsp/ tests/ benches/ scripts/ fuzz/ examples/

help: ## Show this help message
	@grep -hE '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort -u | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

ifndef GNUMAKEFILE_LOADED
install: ## Install production dependencies
	$(POETRY) install --only main
endif

dev: ## Install all dependencies (including dev)
	$(POETRY) install

test: ## Run tests with the 100% line+branch coverage gate
	$(RUN)pytest tests/ \
		--cov=pain001_lsp --cov-branch \
		--cov-report=term-missing --cov-fail-under=100 -v

lint: ## Run linters (ruff + black check)
	$(RUN)ruff check $(PY_PATHS)
	$(RUN)black --check $(PY_PATHS)

format: ## Auto-format code (ruff fix + black)
	$(RUN)ruff check --fix $(PY_PATHS)
	$(RUN)black $(PY_PATHS)

type-check: ## Run mypy type checking
	$(RUN)mypy pain001_lsp/ scripts/check_api.py scripts/check_complexity.py \
		scripts/check_dependencies.py scripts/check_links.py \
		scripts/check_reproducible.py scripts/gen_cli_docs.py \
		scripts/verify_versions.py

security: ## Run security scan (bandit)
	$(RUN)bandit -r pain001_lsp/ -ll

complexity: ## Check per-function complexity against complexity-baseline.json
	$(PYTHON) scripts/check_complexity.py

versions: ## Every version source and the pain001 floor agree
	$(PYTHON) scripts/verify_versions.py

dependencies: ## Enforce non-increasing third-party dependency baseline
	$(PYTHON) scripts/check_dependencies.py

api: ## Check public Python API against the newest release tag
	$(PYTHON) scripts/check_api.py

man: ## Generate build/man/pain001-lsp.1 from the CLI argparse definition
	$(PYTHON) scripts/gen_cli_docs.py --kind man --out-dir $(BUILD)

completions: ## Generate bash, zsh and fish shell completions
	$(PYTHON) scripts/gen_cli_docs.py --kind completions --out-dir $(BUILD)

reproducible: ## Build wheel and sdist twice under SOURCE_DATE_EPOCH and compare SHA-256
	$(PYTHON) scripts/check_reproducible.py

clean: ## Remove build artifacts and caches
	rm -rf build/ dist/ *.egg-info .eggs/
	rm -rf .pytest_cache/ .mypy_cache/ .ruff_cache/ htmlcov/
	rm -rf coverage.xml .coverage
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name '*.pyc' -delete 2>/dev/null || true

examples: ## Verify example scripts run
	$(PYTHON) examples/01_lsp_helpers.py
	$(PYTHON) examples/02_quick_fix.py
	$(PYTHON) examples/03_configure_message_type.py
	$(PYTHON) examples/04_corpus_commands.py
	$(PYTHON) examples/05_faces_commands.py

doc-coverage: ## Enforce the 100% docstring coverage gate
	$(RUN)interrogate -c pyproject.toml -v pain001_lsp

spelling: ## Spell-check the tree (codespell, config in pyproject.toml)
	$(RUN)codespell

docs: ## Build the manual, warnings as errors (needs requirements/docs.txt)
	$(PYTHON) -m sphinx -W --keep-going -b html docs docs/_build/html

linkcheck: ## Check every link, anchor, CDN image URL and built HTML author link
	$(PYTHON) scripts/check_links.py

demo: ## Render .github/demo.gif from .github/demo.tape with VHS
	$(RUN)$(VHS) .github/demo.tape

mutate: ## Mutation testing over the handlers (mutmut 3, config in pyproject)
	rm -rf mutants
	$(RUN)mutmut run
	$(RUN)mutmut export-cicd-stats
	$(PYTHON) scripts/mutation_gate.py --floor $(MUTATION_FLOOR)

check: lint type-check security complexity versions dependencies api linkcheck test doc-coverage examples spelling ## Run all gates
