# SPDX-License-Identifier: Apache-2.0 OR MIT
.PHONY: all build audit check serve theme-sync clean help

all: build

help:
	@echo "Available Makefile targets:"
	@echo "  make build   - Build the site into site/ (./build.sh)"
	@echo "  make audit   - Build, then run the ssg audit gates"
	@echo "  make check   - Build, then run every CI gate"
	@echo "  make serve   - Build, then serve site/ on http://127.0.0.1:8099"
	@echo "  make theme-sync THEME_DIR=<ssg-themes>/themes/crypto-service - copy _layouts/ from the theme"
	@echo "  make clean   - Remove build output"

build:
	./build.sh

audit: build
	ssg audit -f ssg.toml -o site --severity warn

check: build
	ssg audit -f ssg.toml -o site --severity warn --fail-on warn
	python3 scripts/check_links.py site
	python3 scripts/check_versions.py site
	python3 scripts/check-seo.py site https://crypto-service.co

serve: build
	cd site && python3 -m http.server 8099 --bind 127.0.0.1

# The layouts come from themes/crypto-service in ssg-themes.github.io.
# Copy them over _layouts/ and show what changed; CI runs the same
# target against the commit pinned in ci.yml.
theme-sync:
	@test -d "$(THEME_DIR)/_layouts" || { echo "theme not found at $(THEME_DIR) (set THEME_DIR)"; exit 1; }
	rm -rf _layouts
	cp -R "$(THEME_DIR)/_layouts" _layouts
	@git --no-pager diff --stat -- _layouts

clean:
	rm -rf .build site public
