#!/usr/bin/env python3
"""Collect publicly accessible search-page metadata into a human review queue.

This script never logs in, solves challenges, executes JavaScript, or bypasses access
controls. If a source blocks automated access, use --offline-dir with pages exported
manually from a normal browser session, then review the generated queue.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
import urllib.robotparser
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, urljoin, urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
PLATFORMS = {
    "douyin": {
        "name": "抖音",
        "search": "https://www.douyin.com/search/{keyword}?type=general",
        "host_keywords": ("douyin.com", "iesdouyin.com"),
    },
    "xiaohongshu": {
        "name": "小红书",
        "search": "https://www.xiaohongshu.com/search_result?keyword={keyword}",
        "host_keywords": ("xiaohongshu.com", "xhslink.com"),
    },
    "tieba": {
        "name": "贴吧",
        "search": "https://tieba.baidu.com/f/search/res?ie=utf-8&qw={keyword}",
        "host_keywords": ("tieba.baidu.com",),
    },
}


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links: list[tuple[str, str]] = []
        self.text: list[str] = []
        self._href: str | None = None
        self._anchor: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if tag in ("script", "style"):
            self._skip += 1
        if tag == "a" and values.get("href"):
            self._href = values["href"]
            self._anchor = []

    def handle_endtag(self, tag: str) -> None:
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
        if tag == "a" and self._href:
            title = re.sub(r"\s+", " ", "".join(self._anchor)).strip()
            if title:
                self.links.append((self._href, title))
            self._href = None
            self._anchor = []

    def handle_data(self, data: str) -> None:
        if self._skip:
            return
        cleaned = re.sub(r"\s+", " ", data).strip()
        if cleaned:
            self.text.append(cleaned)
        if self._href:
            self._anchor.append(data)


def load_queries(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    queries = data.get("queries")
    if not isinstance(queries, list) or not queries:
        raise ValueError("queries must be a non-empty list")
    normalized = []
    for item in queries:
        if item.get("platform") not in PLATFORMS:
            raise ValueError(f"unsupported platform: {item.get('platform')}")
        if not str(item.get("keyword", "")).strip():
            raise ValueError("each query needs a keyword")
        normalized.append(item)
    return normalized


def allowed(url: str, user_agent: str) -> tuple[bool, str]:
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    try:
        request = Request(robots_url, headers={"User-Agent": user_agent})
        with urlopen(request, timeout=10) as response:
            rules = response.read().decode("utf-8", errors="replace")
        parser = urllib.robotparser.RobotFileParser()
        parser.parse(rules.splitlines())
        return parser.can_fetch(user_agent, url), rules
    except Exception as exc:
        return False, f"robots.txt unavailable: {exc}"


def fetch(url: str, user_agent: str) -> tuple[str, str]:
    request = Request(url, headers={"User-Agent": user_agent, "Accept-Language": "zh-CN,zh;q=0.9"})
    with urlopen(request, timeout=20) as response:
        final_url = response.geturl()
        charset = response.headers.get_content_charset() or "utf-8"
        body = response.read(2_000_000).decode(charset, errors="replace")
    return final_url, body


def extract(url: str, html: str, platform: str, keyword: str) -> list[dict]:
    parser = PageParser()
    parser.feed(html)
    host_keywords = PLATFORMS[platform]["host_keywords"]
    candidates: list[dict] = []
    seen: set[str] = set()
    for href, title in parser.links:
        absolute = urljoin(url, href)
        host = urlparse(absolute).hostname or ""
        if not any(keyword in host for keyword in host_keywords):
            continue
        if not title or len(title) < 4 or title in seen:
            continue
        seen.add(title)
        candidates.append({
            "platform": platform,
            "keyword": keyword,
            "title": title[:300],
            "url": absolute,
            "captured_at": datetime.now(timezone.utc).isoformat(),
            "source_type": "public_search_page",
            "review_status": "needs_review",
            "notes": "Only title/link were extracted. A human must verify book identity, age fit, rights and the full context.",
        })
    return candidates


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--input", type=Path, default=ROOT / "data" / "queries.json")
    cli.add_argument("--output", type=Path, default=ROOT / "data" / "inbox.jsonl")
    cli.add_argument("--raw-dir", type=Path, default=ROOT / "data" / "raw")
    cli.add_argument("--offline-dir", type=Path, help="Directory of manually saved .html files named PLATFORM__KEYWORD.html")
    cli.add_argument("--delay", type=float, default=3.0)
    cli.add_argument("--user-agent", default="LittleShelfResearch/1.0 (+public metadata collector)")
    args = cli.parse_args()

    queries = load_queries(args.input)
    args.raw_dir.mkdir(parents=True, exist_ok=True)
    run_rows: list[dict] = []
    for query in queries:
        platform, keyword = query["platform"], str(query["keyword"]).strip()
        search_url = PLATFORMS[platform]["search"].format(keyword=quote(keyword))
        if args.offline_dir:
            safe_keyword = re.sub(r"[^\w\u4e00-\u9fff-]+", "_", keyword)
            page_path = args.offline_dir / f"{platform}__{safe_keyword}.html"
            if not page_path.exists():
                print(f"SKIP {platform}/{keyword}: missing {page_path.name}")
                continue
            html = page_path.read_text(encoding="utf-8-sig", errors="replace")
            source_url = search_url
        else:
            can_fetch, detail = allowed(search_url, args.user_agent)
            if not can_fetch:
                print(f"SKIP {platform}/{keyword}: {detail}")
                run_rows.append({"platform": platform, "keyword": keyword, "status": "skipped", "reason": detail})
                continue
            try:
                source_url, html = fetch(search_url, args.user_agent)
            except Exception as exc:
                print(f"FAIL {platform}/{keyword}: {exc}")
                run_rows.append({"platform": platform, "keyword": keyword, "status": "failed", "reason": str(exc)})
                time.sleep(args.delay)
                continue
            digest = hashlib.sha256(html.encode("utf-8")).hexdigest()[:12]
            raw_path = args.raw_dir / f"{platform}__{digest}.html"
            raw_path.write_text(html, encoding="utf-8")
        rows = extract(source_url, html, platform, keyword)
        write_jsonl(args.output, rows)
        run_rows.append({"platform": platform, "keyword": keyword, "status": "ok", "candidates": len(rows)})
        print(f"OK {platform}/{keyword}: {len(rows)} candidate links")
        time.sleep(args.delay)

    report_path = args.raw_dir / f"run-{datetime.now().strftime('%Y%m%d-%H%M%S')}.json"
    report_path.write_text(json.dumps(run_rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Review queue: {args.output}")
    print(f"Run report: {report_path}")


if __name__ == "__main__":
    main()
