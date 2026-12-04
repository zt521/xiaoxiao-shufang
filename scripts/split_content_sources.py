#!/usr/bin/env python3
"""Move platform read-aloud / encyclopedia links out of source_urls into content_sources.

`source_urls` means "bibliographic evidence for this edition". A Douyin read-aloud or a
Baike entry is content evidence, not a bibliographic source, and the detail page labels
source_urls as 书目来源. This script splits the two without touching either claim.

Idempotent: a second run finds nothing to move.
"""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "data" / "review"
TODAY = "2026-12-04"
PLATFORM_HOSTS = ("douyin.com", "xiaohongshu.com", "bilibili.com", "baike.baidu.com")
TARGETS = (
    "a3-farm-sounds",
    "a3-i-like-myself",
    "a3-i-am-a-cat",
    "a3-my-lucky-day",
    "a3-where-is-my-tooth",
)


def is_platform(url: str) -> bool:
    host = urlsplit(url).netloc.lower()
    return any(host == item or host.endswith("." + item) for item in PLATFORM_HOSTS)


def main() -> None:
    path = ROOT / "data" / "books.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    by_id = {book["id"]: book for book in data["books"]}
    moved_total = 0
    log = []

    for book_id in TARGETS:
        book = by_id[book_id]
        moved = [url for url in book["source_urls"] if is_platform(url)]
        if not moved:
            continue
        book["source_urls"] = [url for url in book["source_urls"] if not is_platform(url)]
        existing = book.get("content_sources", [])
        merged = existing + [url for url in moved if url not in existing]
        book["content_sources"] = merged
        assert book["source_urls"], f"{book_id}: no bibliographic source left"
        moved_total += len(moved)
        log.append({
            "id": book_id,
            "title": book["title"],
            "moved_to_content_sources": moved,
            "bibliographic_sources": book["source_urls"],
        })

    if not moved_total:
        print("nothing to move")
        return

    data["updated_at"] = TODAY
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    payload = {
        "date": TODAY,
        "rule": "source_urls=书目证据；content_sources=情节/内容参考（抖音、小红书、B站、百科）",
        "records_changed": len(log),
        "urls_moved": moved_total,
        "records": log,
    }
    (R / "content_sources_split.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"records": len(log), "moved": moved_total}, ensure_ascii=False))


if __name__ == "__main__":
    main()
