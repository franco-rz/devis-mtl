"""The static product website must only reference real files that will be published."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"

_LOCAL_REF = re.compile(r'(?:src|href|poster)="(?!https?:|#|mailto:)([^"]+)"')


class TestSiteAssets(unittest.TestCase):
    def test_every_local_reference_resolves_to_a_file(self) -> None:
        html = (SITE / "index.html").read_text(encoding="utf-8")
        refs = sorted(set(_LOCAL_REF.findall(html)))
        self.assertTrue(refs)
        for ref in refs:
            with self.subTest(ref=ref):
                path = (SITE / ref).resolve()
                self.assertTrue(path.is_file(), f"{ref} is missing or a dangling symlink")
                self.assertTrue(path.is_relative_to(ROOT), f"{ref} points outside the repository")

    def test_no_dangling_or_escaping_symlinks(self) -> None:
        for path in SITE.rglob("*"):
            if path.is_symlink():
                with self.subTest(path=path.relative_to(ROOT).as_posix()):
                    target = path.resolve()
                    self.assertTrue(target.is_file())
                    self.assertTrue(target.is_relative_to(ROOT))

    def test_no_unused_assets_are_published(self) -> None:
        html = (SITE / "index.html").read_text(encoding="utf-8")
        for path in (SITE / "assets").iterdir():
            with self.subTest(asset=path.name):
                self.assertIn(f"assets/{path.name}", html)

    def test_no_inline_scripts_or_handlers_so_the_csp_holds(self) -> None:
        html = (SITE / "index.html").read_text(encoding="utf-8")
        self.assertIn("script-src 'self'", html)
        self.assertNotRegex(html, r"<script(?![^>]*\bsrc=)[^>]*>")
        self.assertNotRegex(html, r"\son[a-z]+=")
        self.assertNotIn("style=", html)


if __name__ == "__main__":
    unittest.main()
