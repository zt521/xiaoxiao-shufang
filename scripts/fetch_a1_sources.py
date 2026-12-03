#!/usr/bin/env python3
"""Fetch and extract the A1 single-book bibliographic fields from Douban pages."""
from __future__ import annotations

import html
import json
import re
import urllib.request

URLS = {
    "best-bakery": "https://book.douban.com/subject/36024643/",
    "tuesday": "https://book.douban.com/subject/3554095/",
    "play-together": "https://book.douban.com/subject/30382963/",
    "dog-loves-drawing": "https://book.douban.com/subject/26423675/",
    "who-is-crying": "https://book.douban.com/subject/4823863/",
    "owl-archie": "https://book.douban.com/subject/6847603/",
    "billy-bunny": "https://book.douban.com/subject/6847604/",
}


def text(fragment: str) -> str:
    fragment = re.sub(r"<br\s*/?>", "\n", fragment)
    fragment = re.sub(r"<[^>]+>", "", fragment)
    return "\n".join(line.strip() for line in html.unescape(fragment).splitlines() if line.strip())


def main() -> None:
    result = {}
    for key, url in URLS.items():
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=20) as response:
            page = response.read().decode("utf-8", "ignore")
        title = re.search(r"<title>(.*?)</title>", page, re.S)
        info = re.search(r'<div id="info".*?</div>', page, re.S)
        result[key] = {
            "url": url,
            "http_bytes": len(page),
            "title": html.unescape(title.group(1)).strip() if title else "",
            "info": text(info.group(0)) if info else "",
        }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
