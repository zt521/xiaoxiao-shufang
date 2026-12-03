#!/usr/bin/env python3
"""Append three additional A1 singles confirmed after the first A1 pass."""
from __future__ import annotations

import json
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "data" / "books.json"
TODAY = "2026-12-04"


def make(book_id, title, original, author, translator, age_min, age_max, isbn,
         publisher, year, edition, source, categories, tags, minutes, summary,
         why_read, reading_tip, notes):
    return {
        "id": book_id, "title": title, "original_title": original,
        "author": author, "illustrator": author, "translator": translator,
        "age_min": age_min, "age_max": age_max, "categories": categories, "tags": tags,
        "summary": summary, "why_read": why_read, "reading_tip": reading_tip,
        "minutes": minutes, "difficulty": "共读", "cover_url": "", "isbn": isbn,
        "publisher": publisher, "published_year": year, "source_type": "a1_review",
        "source_urls": [source], "review_status": "approved", "featured": False,
        "added_at": TODAY, "edition": edition, "notes": notes,
    }


BOOKS = [
    make("sky-house", "天空100层的房子", "", "岩井俊雄", "肖潇", 4, 5, "9787530496374",
         "北京科学技术出版社", 2018, "2018-07 精装；100层的房子系列第4册；单册",
         "https://book.douban.com/subject/30286495/", ["想象", "探索"],
         ["100层", "细节", "纵向阅读"], 12,
         "一个小女孩跟着纸飞机飞进天空，从一层走到一百层，遇见住在新奇房间里的角色。每一层都有可数的窗户、家具和线索，画面把纵向空间变成一场探索。",
         "孩子可以顺着楼层数数，也可以只挑一扇窗观察。故事给了反复翻找的理由，适合把阅读变成找细节和猜下一步的游戏。",
         "先让孩子选一层停下来，描述那一层住着谁；第二遍从下往上数十层，再找出重复出现的物件。",
         "A1 单册；豆瓣直接书目。同系列其他册不并入本条；年龄为项目编辑判断。"),
    make("folded-ear-rabbit", "折耳兔奇奇", "", "G·V·西纳顿", "杨玲玲、彭懿", 2, 3, "9787224116564",
         "陕西人民出版社", 2016, "2016-04 平装；暖绘本·奇奇好棒；单册",
         "https://book.douban.com/subject/26872465/", ["自我", "成长"],
         ["耳朵", "同伴", "接纳"], 6,
         "奇奇有一只折下来的耳朵，他想尽办法让耳朵立起来，却总不成功。伙伴们的反应让他慢慢发现，自己原本的样子也值得被喜欢。",
         "它没有把不同当成需要修好的缺点，而是让孩子看见接纳自己的过程。情节简单，适合在孩子开始在意同伴眼光时一起读。",
         "读到奇奇尝试各种办法时，问孩子“如果是你，会怎么帮它”；读完一起摸摸自己的耳朵，说说每个人不一样的地方。",
         "A1 单册；豆瓣直接书目。年龄为项目编辑判断。"),
    make("bear-good-idea", "小熊总有好办法", "The Little Bear Book", "安东尼·布朗", "阿甲", 2, 3, "9787550247970",
         "北京联合出版公司", 2015, "2015-05 精装；单册",
         "https://book.douban.com/subject/26363807/", ["想象", "解决问题"],
         ["小熊", "画笔", "冒险"], 6,
         "小熊带着一支铅笔走进森林，遇到挡路的动物就画出一条路、一个出口或一个新朋友。画面把“想办法”变成孩子看得见的线条。",
         "它让孩子看到遇到困难不必马上求助，也可以先观察、再尝试。重复的节奏适合低龄孩子预测和接话。",
         "每遇到一个难题先停住，让孩子说说可以画什么；读完后给孩子一张纸，让他画一条能带小熊回家的路。",
         "A1 单册；豆瓣直接书目。年龄为项目编辑判断。"),
]


def main() -> None:
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    existing ={ item["id"] for item in data["books"]}
    for item in BOOKS:
        if item["id"] in existing:
            raise SystemExit(f"Duplicate book id:{ item['id']}")
        data["books"].append(item)
    data["updated_at"] = TODAY
    SOURCE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK: appended{ len(BOOKS)} extra A1 books; total{ len(data['books'])}")


if __name__ == "__main__":
    main()
