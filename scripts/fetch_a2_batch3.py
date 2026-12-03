#!/usr/bin/env python3
from __future__ import annotations

import html
import json
import re
import urllib.request

IDS = [34782065, 35611276, 25767901, 4874114, 30258477, 24847432, 27157143, 26816453, 5257488, 3040952, 10527092, 27160908, 14267763, 5346688]


def clean(fragment: str) -> str:
    fragment = re.sub(r"<br\s*/?>", "\n", fragment)
    fragment = re.sub(r"<[^>]+>", "", fragment)
    return " ".join(html.unescape(fragment).split())


def main() -> None:
    out = {}
    for sid in IDS:
        url = "https://book.douban.com/subject/" + str(sid) + "/"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as response:
            page = response.read().decode("utf-8", "ignore")
        title = re.search(r"<title>(.*?)</title>", page, re.S)
        info = re.search(r'<div id="info".*?</div>', page, re.S)
        intro = re.search(r'<div class="intro">(.*?)</div>', page, re.S)
        out[str(sid)] = {"title": clean(title.group(1)) if title else "",
                         "info": clean(info.group(0)) if info else "",
                         "intro": clean(intro.group(1))[:700] if intro else ""}
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
