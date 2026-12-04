#!/usr/bin/env python3
"""Apply FL's decisions for closing-checklist items 2, 3 and 7.

Item 2 (publisher conflict): keep 人民文学出版社 / 天天出版社.
Item 3 (折耳兔奇奇): author G·V·西纳顿, no translator, year 2019.
Item 7 (empty translator): leave empty, do not invent one.

Writes data/books.json plus a change log; no other field is touched.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "data" / "review"
TODAY = "2026-12-04"


def main() -> None:
    path = ROOT / "data" / "books.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    by_id = {book["id"]: book for book in data["books"]}
    log = []

    rabbit = by_id["folded-ear-rabbit"]
    assert rabbit["author"] == "G·V·西纳顿"
    before = {key: rabbit.get(key) for key in ("translator", "published_year", "edition", "notes")}
    rabbit["translator"] = ""
    rabbit["published_year"] = 2019
    rabbit["edition"] = "2019 平装；暖绘本·奇奇好棒；单册"
    rabbit["notes"] = (
        "三民与苏宁同 ISBN 页确认题名、陕西人民出版社、平装与 ISBN，均未列作者/译者/出版日。"
        "2026-12-04 定版：作者 G·V·西纳顿；译者不设（项目决定，不虚构个人译者）；出版年按 2019。"
        "年龄为项目编辑判断。"
    )
    log.append(
        {
            "id": "folded-ear-rabbit",
            "title": rabbit["title"],
            "before": before,
            "after": {key: rabbit.get(key) for key in before},
        }
    )

    for book_id in ("a2-36242679", "a2-36242680"):
        book = by_id[book_id]
        old = book["notes"]
        assert "按待核保留" in old
        book["notes"] = old.replace(
            "其出版社字段记「外国文学出版社」，与现记录「人民文学出版社 / 天天出版社」不一致，未读版权页不擅改，按待核保留。",
            "2026-12-04 定版：出版社采用「人民文学出版社 / 天天出版社」；三民同 ISBN 页记「外国文学出版社」，属同集团副牌差异，不再作为待核项。",
        ).replace(
            "出版社与现记录不一致，按待核保留不擅改。",
            "2026-12-04 定版：出版社采用「人民文学出版社 / 天天出版社」；三民记「外国文学出版社」，属同集团副牌差异，不再作为待核项。",
        )
        assert book["notes"] != old, f"{book_id}: notes replacement missed"
        log.append({"id": book_id, "title": book["title"], "before": {"notes": old}, "after": {"notes": book["notes"]}})

    data["updated_at"] = TODAY
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (R / "fl_decisions_2026-12-04.json").write_text(
        json.dumps({"date": TODAY, "items": [2, 3, 7], "records": log}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"changed": [entry["id"] for entry in log]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
