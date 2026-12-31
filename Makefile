PREFIX ?= /usr/local
BINDIR ?= $(PREFIX)/bin
APPLICATIONS_DIR ?= $(PREFIX)/share/applications
ICON_DIR ?= $(PREFIX)/share/icons/hicolor/scalable/apps
AUTOSTART_DIR ?= $(PREFIX)/share/autostart
DESTDIR ?=

PYTHON ?= python3
ICONS := $(wildcard icons/linuxpods-tray-*.svg)

.PHONY: install install-user uninstall check lint test

## Install system-wide (use sudo, or set DESTDIR for packaging)
install:
	install -Dm755 linuxpods_tray/tray.py $(DESTDIR)$(BINDIR)/linuxpods-tray
	install -Dm644 linuxpods-tray.desktop $(DESTDIR)$(APPLICATIONS_DIR)/linuxpods-tray.desktop
	for icon in $(ICONS); do \
		install -Dm644 $$icon $(DESTDIR)$(ICON_DIR)/$$(basename $$icon); \
	done

## Install for the current user only (no root needed)
install-user:
	install -Dm755 linuxpods_tray/tray.py $(HOME)/.local/bin/linuxpods-tray
	install -Dm644 linuxpods-tray.desktop $(HOME)/.local/share/applications/linuxpods-tray.desktop
	install -Dm644 linuxpods-tray.desktop $(HOME)/.config/autostart/linuxpods-tray.desktop
	for icon in $(ICONS); do \
		install -Dm644 $$icon $(HOME)/.local/share/icons/hicolor/scalable/apps/$$(basename $$icon); \
	done
	@if command -v gtk-update-icon-cache >/dev/null 2>&1 && [ -f $(HOME)/.local/share/icons/hicolor/index.theme ]; then \
		gtk-update-icon-cache -q -t -f $(HOME)/.local/share/icons/hicolor || true; \
	fi

uninstall:
	rm -f $(DESTDIR)$(BINDIR)/linuxpods-tray
	rm -f $(DESTDIR)$(APPLICATIONS_DIR)/linuxpods-tray.desktop
	for icon in $(ICONS); do \
		rm -f $(DESTDIR)$(ICON_DIR)/$$(basename $$icon); \
	done

uninstall-user:
	rm -f $(HOME)/.local/bin/linuxpods-tray
	rm -f $(HOME)/.local/share/applications/linuxpods-tray.desktop
	rm -f $(HOME)/.config/autostart/linuxpods-tray.desktop
	for icon in $(ICONS); do \
		rm -f $(HOME)/.local/share/icons/hicolor/scalable/apps/$$(basename $$icon); \
	done

## Sanity checks: syntax + unit tests
check:
	$(PYTHON) -m py_compile linuxpods_tray/tray.py

test: check
	$(PYTHON) -m unittest discover -s tests -v

lint: check
	@if command -v ruff >/dev/null 2>&1; then ruff check linuxpods_tray/tray.py tests; \
	 elif command -v flake8 >/dev/null 2>&1; then flake8 linuxpods_tray/tray.py tests; \
	 else echo "ruff/flake8 not installed; skipping lint"; fi
