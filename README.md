<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# crypto-service.github.io

Source for <https://crypto-service.co>, the website of
[Crypto Service Suite](https://github.com/sebastienrousseau/crypto-service):
an open-source, self-hosted post-quantum cryptography toolkit published as
18 TypeScript npm packages at one shared version, with six thin language
SDKs (Java, Rust, Go, C++, .NET, Python) for its REST service.

[![CI](https://img.shields.io/github/actions/workflow/status/sebastienrousseau/crypto-service.github.io/ci.yml?branch=main&style=for-the-badge&logo=github&label=CI)](https://github.com/sebastienrousseau/crypto-service.github.io/actions/workflows/ci.yml)
[![License: Apache-2.0 OR MIT](https://img.shields.io/badge/license-Apache--2.0%20OR%20MIT-blue.svg?style=for-the-badge)](LICENSE-APACHE)

## Requirements

- [ssg](https://crates.io/crates/ssg) 0.0.77, pinned in `mise.toml`
  (`mise install`) and in the CI workflows. Without mise:
  `cargo install ssg --locked --version 0.0.77`.
- Python 3 (build and gate scripts use the standard library only).
- `rsync` and GNU Make.

## Build and check

```bash
make build   # ./build.sh: stage content/, run ssg, publish to site/
make audit   # build, then ssg's audit gates
make check   # build, then every CI gate
make serve   # build, then serve site/ on http://127.0.0.1:8099
make theme-sync THEME_DIR=<checkout>/themes/crypto-service  # copy _layouts/ from the theme
make clean   # remove .build/ and site/
```

`site/` is never committed. CI (`.github/workflows/ci.yml`) builds it on
every push and pull request, runs the gates, and serves it from Cloudflare
Workers static assets (`worker/wrangler.jsonc`): `main` deploys
production on crypto-service.co, a pushed `feat/**` branch a workers.dev
preview, and a pull request dry-runs both. Missing paths get the noindex
`404.html` with a 404 status.

## How the build works

`build.sh`:

1. copies `content/` to `.build/content`, adding the suite version from
   `VERSION` to each page's front matter and replacing `{{version}}` in page
   bodies (`scripts/render_version.py`);
2. runs `ssg build -f ssg.toml`, which reads `.build/content` and the
   templates in `_layouts/`, and fingerprints the stylesheets and scripts
   kept there, adding an `integrity` hash to every reference;
3. copies `static/` (fonts, images, `robots.txt`, `security.txt`,
   `llms.txt`) over the output root, and publishes `security.txt` at
   `/.well-known/` as well;
4. replaces `site/` with the result.

## Layout

| Path | Contents |
| :--- | :--- |
| `content/` | One Markdown file per page (bodies are HTML). URLs follow the paths. |
| `_layouts/` | `base`, `header`, `footer`, `page`, `index` and `404` templates, the PRISM stylesheet and scripts, and this site's additions. |
| `static/` | Files copied to the site root as they are. |
| `scripts/` | `render_version.py`, `stamp_release.py`, `check_links.py`, `check_versions.py`. |
| `VERSION` | The suite version every page renders. |
| `ssg.toml` | ssg configuration (below). |

The design is the PRISM theme used by
[pain001.com](https://github.com/sebastienrousseau/pain001.github.io):
`_layouts/styles.css`, `_layouts/main.js` and `_layouts/theme-init.js` are
PRISM's stylesheet and scripts, copied unmodified apart from the font URLs
in `styles.css`, which are relative to the stylesheet so a copy served
under a path (the theme gallery) finds them; `_layouts/crypto-service.css`
and `_layouts/crypto-service.js` hold this site's additions. See
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

`_layouts/` is a copy of `themes/crypto-service` in
[ssg-themes.github.io](https://github.com/sebastienrousseau/ssg-themes.github.io).
Change a layout there first, then run `make theme-sync
THEME_DIR=<checkout>/themes/crypto-service` here and bump `THEME_SHA` in
`.github/workflows/ci.yml` in the same pull request; CI fails when the
two differ.

## Configuration

`ssg.toml`:

```toml
site_name = "crypto-service"
site_title = "Crypto Service Suite: Post-Quantum Cryptography Toolkit"
base_url = "https://crypto-service.co"
language = "en-GB"
content_dir = ".build/content"   # staged by build.sh
template_dir = "_layouts"
output_dir = ".build/public"     # published to site/ by build.sh

[agents]
agents_txt = true
ai_plugin = false

[audit.disabled]
gates = ["markdownlint"]
```

## Versions

Pages never spell out the current suite version: they use `{{version}}`,
rendered from `VERSION`. `scripts/check_versions.py` fails CI if a page,
layout or published text file names another `0.0.x` outside a marked
history section (`<!-- history:start -->` … `<!-- history:end -->`, or a
line containing `onward`, `since`, `first released` or
`<!-- history -->`).

When crypto-service releases, its release workflow can send a
`crypto-service-release` repository dispatch; `regenerate.yml` (also
runnable by hand) stamps the new `VERSION`, scaffolds any missing
`/news/#release-<version>` card from the tagged `CHANGELOG.md` and
`.github/release-highlights.md`, rebuilds, runs the gates and exports a
patch to review and apply on the `feat/v<version>` branch.

## Security

See [SECURITY.md](SECURITY.md). Report vulnerabilities through GitHub
private advisories, never in a public issue.

## License

Copyright © 2022–2026 [Sebastien Rousseau](https://sebastienrousseau.com/).
Dual-licensed under [Apache-2.0](LICENSE-APACHE) or [MIT](LICENSE-MIT).
Fonts are under the SIL Open Font License 1.1
([LICENSES/OFL-1.1.txt](LICENSES/OFL-1.1.txt)).
