#!/usr/bin/env python3
"""Build a GitHub Pages tree that forwards HTML to aibuilderslab.kr/kirachan.

Non-HTML files are copied unchanged, including assets/*.png, CSS, and ZIP downloads.
Each HTML file becomes a short page with a canonical link, a meta refresh, and
location.replace. The browser path is preserved: /kira-chan/... becomes /kirachan/...

This does not edit the viewer on main. Publish the output as the gh-pages branch,
then point GitHub Pages at that branch only after https://aibuilderslab.kr/kirachan/
serves the real editions. GitHub Pages has no server-side 301.
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from html import escape
from pathlib import Path

NEW_ORIGIN = "https://aibuilderslab.kr"
NEW_PREFIX = "/kirachan"
SKIP_DIRS = {".git", ".github"}
SKIP_FILES = {"enable-pages-redirect"}
# Kept in one place so the page and the path test cannot drift apart.
LOCATION_REPLACE = (
    '"https://aibuilderslab.kr"'
    '+location.pathname.replace(/^\\/kira-chan(?=\\/|$)/,"/kirachan")'
    '+location.search+location.hash'
)


def canonical_url(rel: Path) -> str:
    if rel.name == "index.html":
        parent = "" if rel.parent == Path(".") else rel.parent.as_posix()
        path = f"{NEW_PREFIX}/" if not parent else f"{NEW_PREFIX}/{parent}/"
    else:
        path = f"{NEW_PREFIX}/{rel.as_posix()}"
    return NEW_ORIGIN + path


def redirect_page(canonical: str) -> str:
    href = escape(canonical, quote=True)
    return (
        "<!doctype html>\n"
        '<html lang="ko">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
        "<title>키라쨩 카드뉴스가 옮겨졌어요</title>\n"
        f'<link rel="canonical" href="{href}">\n'
        f'<meta http-equiv="refresh" content="0;url={href}">\n'
        f"<script>location.replace({LOCATION_REPLACE})</script>\n"
        '<meta name="robots" content="noindex">\n'
        "</head>\n"
        "<body>\n"
        f'<p><a href="{href}">키라쨩 카드뉴스 새 주소로 이동</a></p>\n'
        "</body>\n"
        "</html>\n"
    )


def build(src: Path, dest: Path) -> int:
    if dest.exists():
        raise SystemExit(f"destination already exists: {dest}")
    pages = 0
    for dirpath, dirnames, filenames in os.walk(src):
        dirnames[:] = sorted(name for name in dirnames if name not in SKIP_DIRS)
        current = Path(dirpath)
        for name in filenames:
            if name in SKIP_FILES:
                continue
            source = current / name
            if source.is_symlink():
                continue
            rel = source.relative_to(src)
            target = dest / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            if source.suffix.lower() in {".html", ".htm"}:
                target.write_text(redirect_page(canonical_url(rel)), encoding="utf-8")
                pages += 1
            else:
                shutil.copy2(source, target)
    marker = dest / ".nojekyll"
    if not marker.exists():
        marker.write_text("", encoding="utf-8")
    return pages


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--src", type=Path, required=True)
    parser.add_argument("--dest", type=Path, required=True)
    args = parser.parse_args(argv)
    count = build(args.src.resolve(), args.dest.resolve())
    print(f"wrote {count} redirect pages to {args.dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
