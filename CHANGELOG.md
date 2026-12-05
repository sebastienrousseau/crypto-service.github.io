<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Changelog

All notable changes to the crypto-service.co website are recorded here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
The site's version follows the Crypto Service Suite release it describes
(`VERSION`); releases before 0.0.42 are described on the
[releases page](https://github.com/sebastienrousseau/crypto-service.github.io/releases)
and the site's [news page](https://crypto-service.co/news/).

## [0.0.42] - Unreleased

### Added

- `scripts/check-seo.py` runs in `make check` and CI and fails on the URL
  defects Ahrefs Site Audit reports: internal links to `index.html` or
  `.html`, sitemap entries that are not a page's canonical URL, hreflang
  and `og:url` values that differ from the canonical, and published URLs
  on a development host.
- `make theme-sync`, and a "Layouts match the theme" CI job that fails
  when `_layouts/` differs from `themes/crypto-service` in
  ssg-themes.github.io at the pinned commit.

### Changed

- PRISM's stylesheet and scripts and this site's additions moved from
  `static/` to `_layouts/`, where ssg fingerprints them and adds an
  `integrity` hash to every reference. The `@font-face` URLs in the PRISM
  stylesheet are relative to it, so a copy of the site served under a
  path finds its fonts.
- Dependencies: cargo-binstall 1.28.0 and the CodeQL actions 4.39.5
  (Dependabot #9, merged in #10).
- The colour-mode control is the theme gallery's: a 44px round button
  showing a system, sun or moon glyph, in the same colours on every
  site built from it.

### Fixed

- Social previews: `og:image` and `twitter:image` showed the Voxt home
  page, an image left over from the PRISM re-platform. They now show
  this site.
- Headings: the abstract and contents boxes of the white papers and
  research page, and the solution cards, were h3 directly under the
  page's h1 (WCAG 1.3.1). They are h2, with the same type as before.
- Tables scroll inside their wrapper on the home page too; at 320px the
  algorithm table widened the page to 410px (WCAG 1.4.10).
- Links that stand alone rather than in a sentence (table row
  headers, breadcrumbs, card and news titles, pills, the proof strip,
  one-link list items) have a 44px target (WCAG 2.5.5); they were 16
  to 38px tall.
- CI: the sign-off check no longer pipes into `grep -q` under
  `pipefail` (shellcheck SC2337), and the `regenerate.yml` version check
  matches the whole input, so a two-line dispatch value can no longer
  pass and reach `$GITHUB_OUTPUT` (#10).

[0.0.42]: https://github.com/sebastienrousseau/crypto-service.github.io/compare/v0.0.41...feat/v0.0.42
