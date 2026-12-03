#!/usr/bin/env python3
"""Turn MediaCrawler JSONL exports into a de-duplicated human review queue.

The parser never publishes content. It extracts book-title mentions, aggregates
parent-reading signals, and marks every candidate as needs_review.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
TITLE_PATTERNS = [
    re.compile(r"《([^》]{1,40})》"),
]
AGE_PATTERNS = [
    re.compile(r"(\d{1,2})\s*(?:-|–|—|~|～|到|至)\s*(\d{1,2})\s*岁"),
    re.compile(r"(\d{1,2})\s*岁(?:\d{1,2}\s*个月)?以内"),
    re.compile(r"(\d{1,2})\s*岁(?:以上|以后|之后)"),
]
STOP_TITLES = {"绘本", "绘本故事", "儿童绘本", "幼儿绘本", "电子版", "完整版", "故事", "书单", "丁丁历险记", "三国演义", "上下五千年", "圣斗士星矢", "西游记", "红岩", "灌篮高手", "蓝精灵"}
SIGNAL_RULES = {
    "reread": re.compile(r"反复|翻烂|复读|百读不厌|再看一次|每天都要看|爱不释手|会背"),
    "child_feedback": re.compile(r"孩子|娃|宝宝|小朋友|宝贝"),
    "positive": re.compile(r"喜欢|爱看|有趣|好看|推荐|治愈|温暖|幽默|精彩"),
    "negative": re.compile(r"不喜欢|不推荐|别买|踩雷|无聊|看不懂|接受不了|太幼稚"),
    "age_question": re.compile(r"适合.*岁|多大|几岁|年龄段|看不懂|幼稚"),
    "reading_difficulty": re.compile(r"少字|怎么讲|不会讲|看不懂|撕坏|撕掉"),
    "marketing": re.compile(r"闭眼入|必买|必读|疯抢|秒杀|价格|优惠|下单|购买|店铺|链接"),
    "original_or_ai": re.compile(r"原创|AI绘本|自制绘本|授权|搬运|侵权"),
}


def normalize_title(title: str) -> str:
    title = re.sub(r"[\s《》「」【】，,。.!！?？、：:|｜\-—~～]", "", title)
    title = re.sub(r"(?:绘本|全集|套装|全册|系列)$", "", title)
    return title.strip("：:|｜，。！？、,.!?")


def extract_titles(text: str) -> list[str]:
    found: list[str] = []
    for pattern in TITLE_PATTERNS:
        for match in pattern.finditer(text):
            title = normalize_title(match.group(1))
            if 2 <= len(title) <= 30 and title not in STOP_TITLES:
                found.append(title)
    return list(dict.fromkeys(found))


def extract_ages(text: str) -> list[str]:
    ages: set[str] = set()
    for pattern in AGE_PATTERNS:
        for match in pattern.finditer(text):
            start = int(match.group(1))
            end = int(match.group(2)) if match.lastindex and match.lastindex >= 2 else start
            if 0 <= start <= end <= 8:
                ages.add(f"{start}-{end}")
    return sorted(ages)


def snippet(text: str, title: str, limit: int = 150) -> str:
    compact = re.sub(r"\s+", " ", text).strip()
    index = compact.find(title)
    if index < 0:
        return compact[:limit]
    start = max(0, index - 35)
    end = min(len(compact), index + len(title) + 90)
    return compact[start:end]


def is_relevant_tieba(row: dict) -> bool:
    text = f"{row.get('title', '')}\n{row.get('desc', '')}\n{row.get('tieba_name', '')}"
    if re.search(r"绘画|画师|插画课|报课|吧刊|迈克尔|杰克逊|漫剧|真人剧|密卷|试卷|考试|五年级|四年级|三年级|网盘|云盘|电子版.{0,8}下载|PDF|加盟|招商|动画资源|免费分享", text, re.I):
        return False
    return bool(re.search(r"绘本|童书|幼儿|宝宝|孩子|亲子|阅读|故事|适读|书单", text))


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--input", type=Path, default=ROOT / "data" / "raw" / "mediacrawler")
    cli.add_argument("--output", type=Path, default=ROOT / "data" / "review" / "mediacrawler_candidates.json")
    cli.add_argument("--report", type=Path, default=ROOT / "data" / "review" / "mediacrawler_report.md")
    args = cli.parse_args()

    content_files = sorted(args.input.rglob("search_contents_*.jsonl"))
    comment_files = sorted(args.input.rglob("search_comments_*.jsonl"))
    raw_contents = []
    for path in content_files:
        platform = "dy" if "douyin" in str(path).lower() else "bili" if "bili" in str(path).lower() else "tieba" if "tieba" in str(path).lower() else "xhs" if "xhs" in str(path).lower() else "unknown"
        for row in load_jsonl(path):
            row["_platform"] = platform
            raw_contents.append(row)
    raw_comments = []
    for path in comment_files:
        platform = "dy" if "douyin" in str(path).lower() else "bili" if "bili" in str(path).lower() else "tieba" if "tieba" in str(path).lower() else "xhs" if "xhs" in str(path).lower() else "unknown"
        for row in load_jsonl(path):
            row["_platform"] = platform
            raw_comments.append(row)
    contents = [row for row in raw_contents if row.get("_platform") != "tieba" or is_relevant_tieba(row)]
    relevant_tieba_ids = {str(row.get("note_id") or "") for row in contents if row.get("_platform") == "tieba"}
    comments = [row for row in raw_comments if row.get("_platform") != "tieba" or str(row.get("note_id") or "") in relevant_tieba_ids]
    if not raw_contents:
        raise SystemExit(f"No MediaCrawler content JSONL found under {args.input}")

    existing = json.loads((ROOT / "data" / "books.json").read_text(encoding="utf-8"))["books"]
    existing_by_title = {normalize_title(book["title"]): book["id"] for book in existing}

    candidates: dict[str, dict] = defaultdict(lambda: {
        "mention_count": 0,
        "note_count": 0,
        "comment_count": 0,
        "platforms": set(),
        "source_urls": set(),
        "source_note_ids": set(),
        "age_hints": set(),
        "signals": set(),
        "samples": [],
        "keywords": set(),
    })

    for row in contents:
        text = f"{row.get('title', '')}\n{row.get('desc', '')}"
        platform = row.get("_platform", "unknown")
        keyword = row.get("source_keyword", "")
        for title in extract_titles(text):
            item = candidates[title]
            item["mention_count"] += 1
            item["note_count"] += 1
            item["platforms"].add(platform)
            item["source_note_ids"].add(str(row.get("note_id") or row.get("aweme_id") or row.get("video_id") or ""))
            source_url = row.get("note_url") or row.get("aweme_url") or row.get("video_url")
            if source_url:
                item["source_urls"].add(source_url.split("?", 1)[0])
            item["age_hints"].update(extract_ages(text))
            item["keywords"].add(keyword)
            for signal, pattern in SIGNAL_RULES.items():
                if pattern.search(text):
                    item["signals"].add(signal)
            if len(item["samples"]) < 3:
                item["samples"].append(snippet(text, title))

    for row in comments:
        text = row.get("content", "")
        for title in extract_titles(text):
            item = candidates[title]
            item["mention_count"] += 1
            item["comment_count"] += 1
            item["platforms"].add(row.get("_platform", "unknown"))
            item["age_hints"].update(extract_ages(text))
            for signal, pattern in SIGNAL_RULES.items():
                if pattern.search(text):
                    item["signals"].add(signal)
            if len(item["samples"]) < 3:
                item["samples"].append(snippet(text, title))

    output_rows = []
    for title, item in sorted(candidates.items(), key=lambda pair: (-pair[1]["note_count"], -pair[1]["mention_count"], pair[0])):
        if item["note_count"] == 0 and item["comment_count"] < 2:
            continue
        normalized = normalize_title(title)
        output_rows.append({
            "candidate_id": "mc-" + re.sub(r"[^a-zA-Z0-9\u4e00-\u9fff]+", "-", normalized).strip("-")[:80],
            "title": title,
            "existing_book_id": existing_by_title.get(normalized),
            "mention_count": item["mention_count"],
            "note_count": item["note_count"],
            "comment_count": item["comment_count"],
            "platforms": sorted(item["platforms"]),
            "source_keywords": sorted(item["keywords"]),
            "age_hints": sorted(item["age_hints"]),
            "signals": sorted(item["signals"]),
            "source_note_ids": sorted(item["source_note_ids"]),
            "source_urls": sorted(item["source_urls"]),
            "sample_context": item["samples"],
            "source_type": "mediacrawler_public_search",
            "captured_at": datetime.now(timezone.utc).isoformat(),
            "review_status": "needs_review",
            "review_note": "Candidate only. Verify title, author, edition, age fit and rights before adding to books.json.",
        })

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({"schema_version": 1, "raw_content_records": len(raw_contents), "raw_comment_records": len(raw_comments), "content_records": len(contents), "comment_records": len(comments), "candidates": output_rows}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    matched = sum(bool(row["existing_book_id"]) for row in output_rows)
    content_platforms = defaultdict(int)
    comment_platforms = defaultdict(int)
    for row in contents:
        content_platforms[row.get("_platform", "unknown")] += 1
    for row in comments:
        comment_platforms[row.get("_platform", "unknown")] += 1
    lines = [
        "# MediaCrawler 采集整理报告",
        "",
        f"- 原始正文：{len(raw_contents)}；过滤后正文：{len(contents)}（{'、'.join(f'{key}: {value}' for key, value in sorted(content_platforms.items()))}）",
        f"- 原始评论：{len(raw_comments)}；过滤后评论：{len(comments)}（{'、'.join(f'{key}: {value}' for key, value in sorted(comment_platforms.items()))}）",
        f"- 候选书名：{len(output_rows)}",
        f"- 已匹配现有书库：{matched}",
        f"- 待人工审核：{len(output_rows)}",
        "",
        "## 候选书目",
        "",
        "| 书名 | 正文提及 | 评论提及 | 平台 | 年龄线索 | 信号 | 现有书库 |",
        "|---|---:|---:|---|---|---|---|",
    ]
    for row in output_rows:
        lines.append(f"| {row['title']} | {row['note_count']} | {row['comment_count']} | {', '.join(row['platforms'])} | {', '.join(row['age_hints']) or '待核对'} | {', '.join(row['signals']) or '无'} | {row['existing_book_id'] or '新候选'} |")
    lines.extend([
        "",
        "## 处理规则",
        "",
        "1. 候选不等于推荐，不自动写入公开书库。",
        "2. 营销、原创/AI、负评和年龄疑问信号需要优先人工复核。",
        "3. 评论只用于发现真实阅读问题，不整段搬运。",
        "4. 入库前核对作者、译本、ISBN、出版社与适读年龄。",
    ])
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"OK: {len(contents)} contents, {len(comments)} comments, {len(output_rows)} candidates")
    print(args.output)
    print(args.report)


if __name__ == "__main__":
    main()
