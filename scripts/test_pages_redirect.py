#!/usr/bin/env python3
"""Checks for the GitHub Pages redirect builder. Uses the standard library only."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

import build_pages_redirect as redirect


class RedirectTreeTest(unittest.TestCase):
    def test_html_redirects_and_png_stays(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "src"
            dest = root / "dest"
            (src / "2026-09-25" / "economy").mkdir(parents=True)
            (src / "assets" / "2026-09-25").mkdir(parents=True)
            (src / "index.html").write_text("<html>real home</html>", encoding="utf-8")
            (src / "2026-09-25" / "index.html").write_text("<html>real ai</html>", encoding="utf-8")
            (src / "2026-09-25" / "economy" / "index.html").write_text("<html>real economy</html>", encoding="utf-8")
            (src / "reader.css").write_text("body{height:100dvh}", encoding="utf-8")
            png = "assets/2026-09-25/카드.png".encode()
            (src / "assets" / "2026-09-25" / "카드.png").write_bytes(png)
            (src / ".nojekyll").write_text("\n", encoding="utf-8")
            (src / "enable-pages-redirect").write_text("\n", encoding="utf-8")

            count = redirect.build(src, dest)
            self.assertEqual(count, 3)
            home = (dest / "index.html").read_text(encoding="utf-8")
            ai = (dest / "2026-09-25" / "index.html").read_text(encoding="utf-8")
            economy = (dest / "2026-09-25" / "economy" / "index.html").read_text(encoding="utf-8")
            self.assertIn('<link rel="canonical" href="https://aibuilderslab.kr/kirachan/">', home)
            self.assertIn('<meta http-equiv="refresh" content="0;url=https://aibuilderslab.kr/kirachan/">', home)
            self.assertIn("location.replace(", home)
            self.assertNotIn("real home", home)
            self.assertIn("https://aibuilderslab.kr/kirachan/2026-09-25/", ai)
            self.assertIn("https://aibuilderslab.kr/kirachan/2026-09-25/economy/", economy)
            self.assertEqual((dest / "assets" / "2026-09-25" / "카드.png").read_bytes(), png)
            self.assertEqual((dest / "reader.css").read_text(encoding="utf-8"), "body{height:100dvh}")
            self.assertFalse((dest / "enable-pages-redirect").exists())
            self.assertTrue((dest / ".nojekyll").exists())

    def test_location_replace_preserves_paths(self) -> None:
        expression = redirect.LOCATION_REPLACE
        script = f"""
        const map = (pathname, search='', hash='') => {{
          const location = {{pathname, search, hash}};
          return {expression};
        }};
        const cases = [
          ['/kira-chan', '', '', 'https://aibuilderslab.kr/kirachan'],
          ['/kira-chan/', '', '#cards', 'https://aibuilderslab.kr/kirachan/#cards'],
          ['/kira-chan/2026-09-25/', '?x=1', '', 'https://aibuilderslab.kr/kirachan/2026-09-25/?x=1'],
          ['/kira-chan/2026-09-25/economy/', '', '', 'https://aibuilderslab.kr/kirachan/2026-09-25/economy/'],
          ['/kira-chan/2026-09-25/index.html', '', '', 'https://aibuilderslab.kr/kirachan/2026-09-25/index.html'],
          ['/kira-chan/assets/2026-09-25/card.png', '', '', 'https://aibuilderslab.kr/kirachan/assets/2026-09-25/card.png'],
          ['/not-kira-chan/', '', '', 'https://aibuilderslab.kr/not-kira-chan/'],
        ];
        for (const [pathname, search, hash, expected] of cases) {{
          const actual = map(pathname, search, hash);
          if (actual !== expected) {{
            console.error(pathname, actual, expected);
            process.exit(1);
          }}
        }}
        """
        subprocess.run(["node", "-e", script], check=True)


if __name__ == "__main__":
    unittest.main()
