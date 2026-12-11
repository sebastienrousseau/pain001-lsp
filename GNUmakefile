# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Unix install contract for pain001-lsp (GNU make reads GNUmakefile first).
#
#   make DESTDIR=/tmp/stage install
#   make PREFIX=$HOME/.local install
#   make DESTDIR=/tmp/stage uninstall

GNUMAKEFILE_LOADED := 1
include Makefile

PREFIX    ?= /usr/local
BINDIR    ?= $(PREFIX)/bin
MANDIR    ?= $(PREFIX)/share/man/man1
BASHCOMP  ?= $(PREFIX)/share/bash-completion/completions
ZSHCOMP   ?= $(PREFIX)/share/zsh/site-functions
FISHCOMP  ?= $(PREFIX)/share/fish/vendor_completions.d
LICDIR    ?= $(PREFIX)/share/licenses/pain001-lsp
INSTALL   ?= install

.PHONY: all install uninstall

all: man completions ## Generate manpage and shell completions

install: all ## Stage pain001-lsp launcher, manpage, completions and licences under DESTDIR/PREFIX
	$(INSTALL) -d $(DESTDIR)$(BINDIR) $(DESTDIR)$(MANDIR) \
		$(DESTDIR)$(BASHCOMP) $(DESTDIR)$(ZSHCOMP) \
		$(DESTDIR)$(FISHCOMP) $(DESTDIR)$(LICDIR)
	printf '%s\n' '#!/usr/bin/env python3' \
		'from pain001_lsp.server import main' \
		'raise SystemExit(main())' > $(BUILD)/pain001-lsp
	$(INSTALL) -m 755 $(BUILD)/pain001-lsp $(DESTDIR)$(BINDIR)/pain001-lsp
	$(INSTALL) -m 644 $(BUILD)/man/pain001-lsp.1 $(DESTDIR)$(MANDIR)/pain001-lsp.1
	$(INSTALL) -m 644 $(BUILD)/completions/pain001-lsp.bash $(DESTDIR)$(BASHCOMP)/pain001-lsp
	$(INSTALL) -m 644 $(BUILD)/completions/pain001-lsp.zsh $(DESTDIR)$(ZSHCOMP)/_pain001-lsp
	$(INSTALL) -m 644 $(BUILD)/completions/pain001-lsp.fish $(DESTDIR)$(FISHCOMP)/pain001-lsp.fish
	$(INSTALL) -m 644 LICENSE LICENSE-APACHE LICENSE-MIT $(DESTDIR)$(LICDIR)/

uninstall: ## Remove files staged by install under DESTDIR/PREFIX
	rm -f $(DESTDIR)$(BINDIR)/pain001-lsp \
		$(DESTDIR)$(MANDIR)/pain001-lsp.1 \
		$(DESTDIR)$(BASHCOMP)/pain001-lsp \
		$(DESTDIR)$(ZSHCOMP)/_pain001-lsp \
		$(DESTDIR)$(FISHCOMP)/pain001-lsp.fish \
		$(DESTDIR)$(LICDIR)/LICENSE \
		$(DESTDIR)$(LICDIR)/LICENSE-APACHE \
		$(DESTDIR)$(LICDIR)/LICENSE-MIT
