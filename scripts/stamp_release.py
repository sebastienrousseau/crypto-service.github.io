#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Stamp VERSION and scaffold a missing /news/#release-<version> entry.

Layouts link every page footer and the home page's release card to
``/news/#release-{{version}}``. Stamping VERSION alone therefore fails
``scripts/check_links.py`` whenever ``content/news.md`` does not yet
carry ``id="release-<version>"``. When that anchor is absent, this
script reads the tagged release date from ``CHANGELOG.md`` and the
summary bullets from ``.github/release-highlights.md`` in a checkout of
``crypto-service`` and inserts the release card into ``content/news.md``.

Usage: python3 scripts/stamp_release.py <version> [crypto-service-dir]
"""

from __future__ import annotations

import datetime as dt
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION_RE = re.compile(r"^0\.0\.\d{1,3}$")
COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
BULLET_RE = re.compile(r"^[*-]\s+(?:\*\*(.+?)\*\*:\s*)?(.+)$")
HISTORY_START = "<!-- history:start -->\n"
MONTHS = (
    "JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE",
    "JULY", "AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER",
)


def card_date(iso_date: str) -> str:
    parsed = dt.date.fromisoformat(iso_date)
    return f"{parsed.day} {MONTHS[parsed.month - 1]} {parsed.year}"


def changelog_date(source: Path, version: str) -> str:
    text = (source / "CHANGELOG.md").read_text(encoding="utf-8")
    pattern = rf"^## \[{re.escape(version)}\] - (\d{{4}}-\d{{2}}-\d{{2}})\s*$"
    match = re.search(pattern, text, re.MULTILINE)
    if not match:
        raise SystemExit(f"CHANGELOG.md has no dated heading for {version}")
    return match.group(1)


def inline_html(text: str) -> str:
    cleaned = text.replace("\u2014", ", ").replace("**", "")
    parts = cleaned.split("`")
    rendered = [
        f"<code>{html.escape(part)}</code>" if index % 2 else html.escape(part)
        for index, part in enumerate(parts)
    ]
    return "".join(rendered)


def highlights_summary(source: Path) -> tuple[str, str]:
    raw = (source / ".github" / "release-highlights.md").read_text(encoding="utf-8")
    stripped = COMMENT_RE.sub("", raw)
    headlines: list[str] = []
    sentences: list[str] = []
    for line in stripped.splitlines():
        match = BULLET_RE.match(line.strip())
        if not match:
            continue
        lead, body = match.group(1), match.group(2).strip()
        if lead:
            headlines.append(lead.replace("`", "").strip())
            clause = f"{lead}: {body}"
        else:
            clause = body
        sentences.append(clause if clause.endswith(".") else f"{clause}.")
    if not sentences:
        raise SystemExit("release-highlights.md contains no bullet items")
    heading = headlines[0].lower() if headlines else "release summary"
    return html.escape(heading), inline_html(" ".join(sentences))


def insert_release_card(news_text: str, version: str, iso_date: str, heading: str, body: str) -> str:
    if HISTORY_START not in news_text:
        raise SystemExit("content/news.md is missing <!-- history:start -->")
    card = (
        f'<article class="news-article-card" id="release-{version}">\n'
        f'<span class="article-category font-mono">RELEASE {version} · {card_date(iso_date)}</span>\n'
        f"<h3>{version}: {heading}</h3>\n"
        f"<p>{body}</p>\n"
        "</article>\n\n"
    )
    updated = re.sub(r'^date: "[^"]+"$', f'date: "{iso_date}"', news_text, count=1, flags=re.MULTILINE)
    return updated.replace(HISTORY_START, HISTORY_START + card, 1)


def main(argv: list[str]) -> int:
    if len(argv) not in (2, 3) or not VERSION_RE.match(argv[1]):
        print(__doc__, file=sys.stderr)
        return 2
    version = argv[1]
    (ROOT / "VERSION").write_text(f"{version}\n", encoding="utf-8")
    news_path = ROOT / "content" / "news.md"
    news_text = news_path.read_text(encoding="utf-8")
    if f'id="release-{version}"' in news_text:
        print(f"stamp_release: VERSION={version} (news entry already present)")
        return 0
    if len(argv) < 3:
        raise SystemExit(f"content/news.md lacks #release-{version}; pass crypto-service checkout path")
    source = Path(argv[2])
    iso_date = changelog_date(source, version)
    heading, body = highlights_summary(source)
    news_path.write_text(insert_release_card(news_text, version, iso_date, heading, body), encoding="utf-8")
    print(f"stamp_release: VERSION={version} and #release-{version} scaffolded ({iso_date})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
