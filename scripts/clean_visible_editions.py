#!/usr/bin/env python3
"""Remove maintenance-only caveats from the visible `edition` field.

The parentheticals ("月份待版权页核对" etc.) are notes for maintainers, but `edition`
is rendered on the detail page. Move the caveat into `notes` and keep the visible
string clean.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TODAY = "2026-12-04"

CHANGES = {
    "goodnight-moon": (
        "2014 简体中文第一版；单册（月份待版权页核对）",
        "2014 简体中文第一版；单册",
        "月份待版权页核对。",
    ),
    "grandfather-has-a-plan": (
        "2008-07 精装简体中文版；信谊世界精选图画书；2013-04印次线索待版权页核对",
        "2008-07 精装简体中文版；信谊世界精选图画书；单册",
        "2013-04 为同 ISBN 印次线索，待版权页核对。",
    ),
    "ants-and-watermelon": (
        "简体中文单册；蒲蒲兰绘本馆；现记录2013印次待核对，月份不定",
        "简体中文单册；蒲蒲兰绘本馆",
        "2013 为现记录印次线索，月份不定，待核对。",
    ),
    "swimmy": (
        "2010 简体中文精装单册；同ISBN馆藏有2019重印（首印月份待核对）",
        "2010 简体中文精装单册",
        "同 ISBN 馆藏有 2019 重印；首印月份待核对。",
    ),
}


def main() -> None:
    path = ROOT / "data" / "books.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    by_id = {book["id"]: book for book in data["books"]}
    for book_id, (old_edition, new_edition, note) in CHANGES.items():
        book = by_id[book_id]
        assert book["edition"] == old_edition, f"{book_id}: edition mismatch: {book['edition']}"
        book["edition"] = new_edition
        if note not in book["notes"]:
            book["notes"] = (book["notes"].rstrip() + " " + note).strip()
    data["updated_at"] = TODAY
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("cleaned", len(CHANGES), "edition strings")


if __name__ == "__main__":
    main()
