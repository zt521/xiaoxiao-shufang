#!/usr/bin/env python3
"""Complete the 小布 record with FL's author/illustrator/publisher data."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TODAY = "2026-12-04"


def main() -> None:
    path = ROOT / "data" / "books.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    book = next(item for item in data["books"] if item["id"] == "baby-touch-peekaboo")
    book.update({
        "author": "尼娜·兰登",
        "illustrator": "尼娜·兰登",
        "translator": "张芳",
        "publisher": "中信出版社",
        "published_year": 2022,
        "edition": "2022-03 简体中文；洞洞游戏书；单册",
        "notes": "来源：站长亲自查找（2026-12-04）。尼娜·兰登著绘，张芳译，中信出版社 2022-03，ISBN 9787534463839；题名按站长更正为《猜猜我是谁洞洞游戏书》。年龄为项目编辑区间。",
    })
    data["updated_at"] = TODAY
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("updated", book["title"], book["author"], book["illustrator"], book["edition"])


if __name__ == "__main__":
    main()
