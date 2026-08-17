FONT := termino
FONTS := termino termino-raster termino-tabular termino-mono
PREFIX ?= /usr/local
DATADIR ?= $(PREFIX)/share
FONTDIR ?= $(DATADIR)/figlet
BINDIR ?= $(PREFIX)/bin
MANDIR ?= $(DATADIR)/man
DESTDIR ?=
VERSION ?= $(shell cat VERSION)
SHA256 ?=
REVISION ?=
TAP_FORMULA ?=
RELEASE_TARBALL_URL ?= https://github.com/remino/termino/archive/refs/tags/v$(VERSION).tar.gz
RELEASE_TYPE ?= patch
PUBLISH_GITHUB ?=

.PHONY: build view watch install uninstall formula release

build:
	python3 tools/build_figlet_font.py

view: build
	sh tools/view_font.sh ./$(FONT).flf

watch:
	sh tools/watch_font.sh '$(MAKE) --no-print-directory view' src/glyphs.txt

install: build
	mkdir -p "$(DESTDIR)$(FONTDIR)"
	for font in $(FONTS); do install -m 0644 "$$font.flf" "$(DESTDIR)$(FONTDIR)/$$font.flf"; done
	mkdir -p "$(DESTDIR)$(BINDIR)"
	install -m 0755 bin/termino-clock "$(DESTDIR)$(BINDIR)/termino-clock"
	mkdir -p "$(DESTDIR)$(MANDIR)/man1"
	install -m 0644 man/termino-clock.1 "$(DESTDIR)$(MANDIR)/man1/termino-clock.1"

uninstall:
	for font in $(FONTS); do rm -f "$(DESTDIR)$(FONTDIR)/$$font.flf"; done
	rm -f "$(DESTDIR)$(BINDIR)/termino-clock"
	rm -f "$(DESTDIR)$(MANDIR)/man1/termino-clock.1"

# Run after the GitHub tag exists. Set SHA256 to skip downloading the archive.
formula:
	@python3 -c 'import pystache' >/dev/null 2>&1 || python3 -m pip install -r tools/requirements.txt
	@python3 tools/generate_formula.py homebrew/termino.rb.mustache "$(TAP_FORMULA)" "$(VERSION)" "$(SHA256)" "$(RELEASE_TARBALL_URL)" "$(REVISION)"

release:
	python3 tools/release.py "$(RELEASE_TYPE)" $(if $(PUBLISH_GITHUB),--github) $(if $(TAP_FORMULA),--formula "$(TAP_FORMULA)")
