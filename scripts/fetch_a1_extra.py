#!/usr/bin/env python3
"""Extract fields for four additional A1 single-title candidates."""
from __future__ import annotations

import html
import json
import re
import urllib.request

URLS = {
    "sky-house": "https://book.douban.com/subject/30286495/",
    "folded-ear-rabbit": "https://book.douban.com/subject/26872465/",
    "mouse-cookie": "https://book.douban.com/subject/1444555/",
    "bear-good-idea": "https://book.douban.com/subject/26363807/",
}


def clean(fragment: str) -> str:
    fragment = re.sub(r"<br\s*/?>", "\n", fragment)
    fragment = re.sub(r"<[^>]+>", "", fragment)
    return "\n".join(line.strip() for line in html.unescape(fragment).splitlines() if line.strip())


def main() -> None:
    out = {}
    for key, url in URLS.items():
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as response:
            page = response.read().decode("utf-8", "ignore")
        title = re.search(r"<title>(.*?)</title>", page, re.S)
        info = re.search(r'<div id="info".*?</div>', page, re.S)
        out[key] = {"url": url, "title": html.unescape(title.group(1)).strip() if title else "",
                    "info": clean(info.group(0)) if info else ""}
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
