# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Tests for scripts/publish_404.py. Run: python3 -m unittest discover -s scripts"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import publish_404 as p

HOME = "https://crypto-service.co/"
GONE = "https://crypto-service.co/404/"
PAGE = '<head><meta name="robots" content="max-snippet:-1"></head><body>x</body>'


def site(files: dict[str, str]) -> Path:
    root = Path(tempfile.mkdtemp())
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8")
    return root


class PublishNotFound(unittest.TestCase):
    def test_publishes_noindex_404_html(self) -> None:
        root = site({"404/index.html": PAGE})
        p.publish_not_found(root)
        self.assertEqual(
            (root / "404.html").read_text(),
            '<head><meta name="robots" content="noindex, follow"></head><body>x</body>',
        )
        self.assertFalse((root / "404").exists())

    def test_fails_without_the_page(self) -> None:
        with self.assertRaises(SystemExit):
            p.publish_not_found(site({}))

    def test_fails_unless_one_robots_meta(self) -> None:
        with self.assertRaises(SystemExit):
            p.publish_not_found(site({"404/index.html": "<head></head>"}))
        with self.assertRaises(SystemExit):
            p.publish_not_found(site({"404/index.html": PAGE + PAGE}))


class PruneFeeds(unittest.TestCase):
    def test_drops_the_404_page_everywhere(self) -> None:
        root = site(
            {
                "rss.xml": f"<rss><item><link>{GONE}</link></item><item><link>{HOME}</link></item></rss>",
                "atom.xml": f'<feed><entry><link href="{GONE}"/></entry><entry><link href="{HOME}"/></entry></feed>',
                "news-sitemap.xml": f"<urlset><url><loc>{GONE}</loc></url><url><loc>{HOME}</loc></url></urlset>",
                "feed.json": json.dumps(
                    {"items": [{"url": GONE}, {"url": HOME}, {"id": "x"}]}
                ),
            }
        )
        p.prune_feeds(root)
        self.assertEqual(
            (root / "rss.xml").read_text(),
            f"<rss><item><link>{HOME}</link></item></rss>",
        )
        self.assertEqual(
            (root / "atom.xml").read_text(),
            f'<feed><entry><link href="{HOME}"/></entry></feed>',
        )
        self.assertEqual(
            (root / "news-sitemap.xml").read_text(),
            f"<urlset><url><loc>{HOME}</loc></url></urlset>",
        )
        self.assertEqual(
            json.loads((root / "feed.json").read_text())["items"],
            [{"url": HOME}, {"id": "x"}],
        )

    def test_leaves_a_site_without_feeds_alone(self) -> None:
        p.prune_feeds(site({}))

    def test_is_not_found(self) -> None:
        self.assertTrue(p.is_not_found("https://crypto-service.co/404"))
        self.assertFalse(p.is_not_found("https://crypto-service.co/x404/"))


if __name__ == "__main__":
    unittest.main()
