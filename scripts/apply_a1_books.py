#!/usr/bin/env python3
"""Append the seven A1 single-title books that have a uniquely verified edition."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "books.json"
TODAY = "2026-12-04"


def book(book_id, title, original_title, author, illustrator, translator, age_min, age_max,
         categories, tags, minutes, difficulty, isbn, publisher, year, edition, sources,
         summary, why_read, reading_tip, notes):
    return {
        "id": book_id, "title": title, "original_title": original_title,
        "author": author, "illustrator": illustrator, "translator": translator,
        "age_min": age_min, "age_max": age_max, "categories": categories, "tags": tags,
        "summary": summary, "why_read": why_read, "reading_tip": reading_tip,
        "minutes": minutes, "difficulty": difficulty, "cover_url": "",
        "isbn": isbn, "publisher": publisher, "published_year": year,
        "source_type": "a1_review", "source_urls": sources,
        "review_status": "approved", "featured": False, "added_at": TODAY,
        "edition": edition, "notes": notes,
    }


NEW_BOOKS = [
    book("best-bakery", "最好的面包店", "Welcome to the Best Bakery", "张越", "张越", "", 3, 4,
         ["情感", "生活"], ["面包", "善意", "原创绘本"], 8, "共读", "9787559663238",
         "北京联合出版公司", 2022, "2022-08 精装；浪花朵朵原创绘本系列；单册",
         ["https://book.douban.com/subject/36024643/", "https://openlibrary.org/isbn/9787559663238.json"],
         "小兔子误打误撞走进狼先生的面包店，从害怕到留下来学做面包。香气、炉火和日常劳动，让两个本应戒备的角色慢慢靠近。",
         "故事把善意放进具体动作里：揉面、等待、分享。孩子能看到害怕如何被熟悉感替代，也能理解认真做事本身的价值。",
         "读到狼先生出现时停一下，让孩子猜小兔子会怎么做；读完一起闻一闻家里的面包或饭菜，说说是谁做的。",
         "A1 单册；豆瓣字段与 Open Library 同 ISBN 记录互证。年龄为项目编辑判断，非出版社官方年龄。"),
    book("tuesday", "疯狂星期二", "Tuesday", "大卫·威斯纳", "大卫·威斯纳", "", 4, 5,
         ["想象", "冒险"], ["无字书", "奇幻", "凯迪克"], 10, "共读", "9787543471412",
         "河北教育出版社", 2009, "2009-02 精装；启发精选美国凯迪克大奖绘本；单册",
         ["https://book.douban.com/subject/3554095/", "https://openlibrary.org/isbn/9787543471412.json"],
         "星期二晚上，一群青蛙坐着荷叶飞过小镇。画面从池塘、街道到屋顶不断切换，没有文字，时间和视角却推动着整场奇异旅行。",
         "无字书把叙述权交给孩子。孩子需要观察光线、方向和角色表情来组织故事，适合反复读、每次讲出不同版本。",
         "第一遍只翻页不讲解，让孩子指出发生了什么；第二遍选一只青蛙，跟着它从池塘飞到天亮。",
         "候选原题“疯狂的星期二”按正式书名更正为“疯狂星期二”。年龄为项目编辑判断。"),
    book("play-together", "一起玩", "Play", "杰兹·阿波罗", "杰兹·阿波罗", "信谊编辑部", 1, 2,
         ["亲情", "互动"], ["低幼", "重复", "亲子"], 4, "陪读", "9787533288525",
         "明天出版社", 2018, "2018-02 精装；信谊宝宝起步走；单册",
         ["https://book.douban.com/subject/30382963/"],
         "小猩猩想和妈妈一起玩，一次次把玩具递过去，妈妈却总在忙。简单的重复句和清楚的动作，把想被陪伴的心情推到最后一页。",
         "它替还说不清情绪的孩子说出了“看看我”。画面聚焦在一个动作上，家长容易接住孩子的指认和模仿。",
         "读到小猩猩递玩具时，把书递给孩子再拿回来；读完后选一个玩具，轮流说“一起玩”。",
         "A1 单册；豆瓣直接书目。OL 该 ISBN 未命中，不否定豆瓣版次记录。年龄为编辑判断。"),
    book("dog-loves-drawing", "爱画画的小狗", "Dog Loves Drawing", "路易斯·叶茨", "路易斯·叶茨", "杨玲玲、彭懿", 3, 4,
         ["想象", "创造"], ["画画", "冒险", "书中书"], 8, "共读", "9787552620603",
         "宁波出版社", 2015, "2015-05 精装；单册",
         ["https://book.douban.com/subject/26423675/"],
         "小狗收到一本空白画册，画出的线条变成门、船和怪物，最后把它带进一场画中冒险。画面把“画什么就出现什么”变成可见的路径。",
         "它让孩子看到绘画不只是结果，也是进入故事的方法。线条和色块清楚，适合边读边找、边读边画。",
         "读完先不评价画得像不像，让孩子画一扇门，再问门后有什么；把他说出的东西添到画上。",
         "A1 单册；豆瓣直接书目。年龄为项目编辑判断。"),
    book("who-is-crying", "谁哭了？", "", "阿万纪美子", "上野纪子", "", 0, 1,
         ["情绪", "生活"], ["低幼", "重复", "纸板书"], 3, "陪读", "9787505611016",
         "连环画出版社", 2010, "2010-03 平装；聪明的小宝系列绘本；单册",
         ["https://book.douban.com/subject/4823863/"],
         "小宝听见哭声，一路寻找是谁在哭。每一页给出一个简单线索，最后回到熟悉的人和自己。文字短，画面把情绪和动作说清楚。",
         "低幼孩子先认识声音，再认识情绪。重复的寻找结构让孩子能预测下一页，也给家长一个自然谈论哭和安慰的入口。",
         "读到哭声时先停住，让孩子指一指声音从哪里来；找到后轻轻拍拍书里的角色，再抱抱孩子。",
         "A1 单册；正式书名带问号；豆瓣译者栏“蒲蒲兰”为品牌，不冒充个人译者。年龄为编辑判断。"),
    book("owl-archie", "小猫头鹰奥奇", "Ozzy Owl", "莫里斯·普莱格尔", "莫里斯·普莱格尔", "荣信文化", 0, 1,
         ["感官", "认知"], ["触摸书", "动物", "纸板书"], 4, "陪读", "9787541743122",
         "未来出版社", 2011, "2011-09 精装；亮丽精美触摸书系列；单册",
         ["https://book.douban.com/subject/6847603/"],
         "小猫头鹰奥奇在夜里认识森林朋友，每一页都有不同材质的触摸点。短句配合动物特征，让孩子用眼睛和手指一起读。",
         "触摸书把抽象形容词变成可摸到的差别：粗、软、滑。孩子不需要坐很久，也能在翻页和触摸中获得回应。",
         "先让孩子自由摸一遍，不急着读；第二遍读到动物时，把他的手放到对应材质上，说出一个形容词。",
         "A1 单册；豆瓣与 Open Library 同 ISBN 记录互证。年龄为编辑判断。"),
    book("billy-bunny", "小兔比利", "Billy Bunny", "莫里斯·普莱格尔", "莫里斯·普莱格尔", "荣信文化", 0, 1,
         ["感官", "认知"], ["触摸书", "中英双语", "纸板书"], 4, "陪读", "9787541743115",
         "未来出版社", 2011, "2011-09 精装；亮丽精美触摸书系列；单册",
         ["https://book.douban.com/subject/6847604/", "https://openlibrary.org/isbn/9787541743115.json"],
         "小兔比利在草地上遇见不同动物，每页有可触摸的毛发、羽毛或花纹。中英双语短句并排，画面写实，翻页动作简单。",
         "它把认知和触觉放在同一页，让孩子先摸再命名。中英双语不要求逐词翻译，可以作为声音游戏的一部分。",
         "先用中文读一遍并摸一摸，再用英文说一次动物名字；孩子愿意就跟读，不愿意就继续翻页。",
         "A1 单册；豆瓣与 Open Library 同 ISBN 记录互证。年龄为编辑判断。"),
]


def main() -> None:
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    existing ={ item["id"] for item in data["books"]}
    for item in NEW_BOOKS:
        if item["id"] in existing:
            raise SystemExit(f"Duplicate book id:{ item['id']}")
        data["books"].append(item)
    data["updated_at"] = TODAY
    SOURCE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK: appended{ len(NEW_BOOKS)} A1 books; total{ len(data['books'])}")


if __name__ == "__main__":
    main()
