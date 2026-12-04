#!/usr/bin/env python3
"""Apply FL's answers for closing-checklist items 1, 4, 5 and 6.

Source provenance is recorded as "站长亲自查找" per FL; no further web searching.

Item 1: 拍拍小兔 gets the Golden Books 2001 English edition; 青蛙和蟾蜍 becomes the
        4-volume set record; 小熊宝宝 is rejected (neither series contains 藏猫猫);
        小布 stays pending because its ISBN belongs to another book.
Item 4: binding restored to 精装 for 太阳公公 and 地球之外.
Item 5: farm original title, I Am a Cat date/pages; the rest stay blank.
Item 6: the two partial content records are marked final.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "data" / "review"
TODAY = "2026-12-04"
LOG = R / "fl_decisions_2026-12-04.json"


def main() -> None:
    path = ROOT / "data" / "books.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    by_id = {book["id"]: book for book in data["books"]}
    log = []

    def record(book_id: str, fields: dict) -> None:
        book = by_id[book_id]
        before = {key: book.get(key) for key in fields}
        for key, value in fields.items():
            book[key] = value
        log.append({"id": book_id, "title": book["title"], "before": before,
                    "after": {key: book.get(key) for key in fields}})

    # --- item 1 -------------------------------------------------------------
    record("pat-the-bunny", {
        "publisher": "Golden Books",
        "isbn": "9780307120007",
        "published_year": 2001,
        "edition": "2001 英文原版纸板书；Golden Books；单册",
        "review_status": "approved",
        "source_urls": ["https://www.amazon.com/Pat-Bunny-Touch-Feel-Book/dp/0307120007"],
        "notes": "来源：站长亲自查找（2026-12-04）。Golden Books 2001 英文原版，ISBN 9780307120007，原作名 Pat the Bunny；中文简体单册未取得，本条按英文原版收录，书名沿用项目中文题名。年龄为项目编辑区间。",
    })

    record("frog-and-toad", {
        "title": "青蛙和蟾蜍（全四册）",
        "original_title": "Frog and Toad",
        "author": "艾诺·洛贝尔",
        "illustrator": "艾诺·洛贝尔",
        "translator": "潘人木、党英台",
        "publisher": "明天出版社",
        "published_year": 2009,
        "isbn": "9787533260897",
        "edition": "2009 平装；信谊图画书；全四册",
        "volumes": ["好朋友", "好伙伴", "快乐时光", "快乐年年"],
        "review_status": "approved",
        "source_urls": [
            "https://www.sanmin.com.tw/product/index/001013130",
            "https://www.books.com.tw/products/CN10764053",
        ],
        "summary": "青蛙和蟾蜍是性格互补的一对朋友：一个谨慎，一个热情。四册共二十个短篇，讲他们一起找纽扣、游泳、等信、过冬，也讲彼此怎么照顾对方的小情绪。",
        "notes": "来源：站长亲自查找；四册目录见项目 1.txt（存档 data/review/frog-toad-and-bear-series.txt）。明天出版社 2009 平装全四册，ISBN 9787533260897，作者艾诺·洛贝尔，译者潘人木、党英台。三民同 ISBN 页记 2011-06 为后续印次，不改 2009；套装 ISBN 不下放给单册。年龄为项目编辑区间。",
    })

    record("where-is-baby-bear", {
        "review_status": "rejected",
        "notes": "来源：站长亲自查找（2026-12-04）。小熊宝宝绘本两辑目录均无《藏猫猫》——第1辑15册（佐佐木洋子，连环画出版社 2007-5，9787505608252）与第2辑10册（新星出版社 2023-3，9787513351607）逐册题名都不含此册。题名无法对应任何一册，不并入套装，不猜 ISBN。",
    })

    # 小布：站长给的 ISBN 经检索属于另一本书，先不录入，保持 pending。
    record("baby-touch-peekaboo", {
        "notes": "来源：站长亲自查找（2026-12-04）。站长提供 ISBN 9787521734218、中信出版社、2022、张芳译，但该 ISBN 检索指向《发条外婆》（杨明悦，中信出版集团，2026-6，40 页精装），与本条不符；暂不录入该号，保持 pending 待确认。",
    })

    # --- item 4 -------------------------------------------------------------
    record("a2-6785991", {"edition": "2012-01 精装；爱心树童书；单册"})
    record("a2-36242680", {"edition": "2023-02 精装；科学思维养成绘本（全2册）；单册"})

    # --- item 5 -------------------------------------------------------------
    record("a3-farm-sounds", {
        "original_title": "Usborne Sound Books Farm Sounds",
        "unresolved_fields": ["独立绘者", "实物安全说明"],
        "notes": by_id["a3-farm-sounds"]["notes"] + " 2026-12-04 定版：原文题名 Usborne Sound Books Farm Sounds；独立绘者与实物安全说明仍留空。",
    })
    record("a3-i-am-a-cat", {
        "edition": "2021-06 简体中文；精装单册；40页；三民书目标一版，非版权页核实；印次未核",
        "unresolved_fields": ["印次"],
        "notes": by_id["a3-i-am-a-cat"]["notes"] + " 2026-12-04 定版：出版时间 2021-06，页数 40；印次仍留空。2026-12-04 内容按现状定稿，不再补证。",
    })

    # --- item 6 -------------------------------------------------------------
    record("a3-i-like-myself", {
        "notes": by_id["a3-i-like-myself"]["notes"] + " 2026-12-04 内容按现状定稿，不再补证。",
    })

    data["updated_at"] = TODAY
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    statuses = {}
    for book in data["books"]:
        statuses[book["review_status"]] = statuses.get(book["review_status"], 0) + 1
    existing = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else {"date": TODAY, "items": [], "records": []}
    existing["items"] = sorted(set(existing.get("items", []) + [1, 4, 5, 6]))
    existing["records"] = existing.get("records", []) + log
    existing["library_statuses"] = statuses
    LOG.write_text(json.dumps(existing, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"changed": [entry["id"] for entry in log], "statuses": statuses}, ensure_ascii=False))


if __name__ == "__main__":
    main()
