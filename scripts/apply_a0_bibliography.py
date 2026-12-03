#!/usr/bin/env python3
"""One-time A0 migration: fix Chinese editions and add cross-platform records."""
from __future__ import annotations

import json
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "data" / "books.json"
TODAY = "2026-12-03"


def fields(translator="", publisher="", year=0, isbn="", edition="", sources=(), notes=""):
    return {"translator": translator, "publisher": publisher, "published_year": year,
            "isbn": isbn, "edition": edition, "sources": list(sources), "notes": notes}


CONFIRMED = {
    "the-very-hungry-caterpillar": fields("郑明进", "明天出版社", 2008, "9787533256739", "2008-04 精装版；信谊世界精选图画书", ["https://book.douban.com/subject/3106707/", "https://openlibrary.org/isbn/9787533256739.json"], "修复 Philomel/1969/9780399226908 英文混版；豆瓣与OL月份不同，年份一致。"),
    "guess-how-much-i-love-you": fields("梅子涵", "少年儿童出版社", 2005, "9787532463459", "2005-04 中文首版；单册", ["https://book.douban.com/subject/1433640/", "https://openlibrary.org/isbn/9787532463459.json"], "修复 Candlewick/1994 英文混版及无效ISBN 9780763642641；不标作者国籍。"),
    "grandfather-has-a-plan": fields("宋珮", "明天出版社", 2008, "9787533257767", "2008-07 主记录；同ISBN另有2013-04印次线索", ["https://book.douban.com/subject/3187629/"], "补齐ISBN/译者/来源；保留印次差异。"),
    "ants-and-watermelon": fields("", "二十一世纪出版社", 2013, "9787539130453", "2013-04 单册；蒲蒲兰绘本馆出品", ["https://book.douban.com/subject/1436583/"], "统一出版社写法；个人译者未确认，不把品牌当译者。"),
    "frederick": fields("阿甲", "南海出版公司", 2010, "9787544246620", "2010 单册；李欧·李奥尼作品集", ["https://book.douban.com/subject/4744788/"], "补齐ISBN/译者/来源；月份线索冲突，仅保留年份。"),
    "brown-bear-brown-bear": fields("李坤珊", "明天出版社", 2009, "9787533258764", "2009-07 精装；单册", ["https://book.douban.com/subject/4005745/"], "移除错配ISBN 9780805017908（实为Michelangelo）及英文字段。"),
    "goodnight-moon": fields("阿甲", "北京联合出版公司", 2014, "9787550230507", "2014-06 简体中文版；单册", ["https://book.douban.com/subject/25887978/", "https://openlibrary.org/isbn/9787550230507.json"], "改为主流中文题名并定版2014版。"),
    "where-the-wild-things-are": fields("宋珮", "贵州人民出版社", 2014, "9787221119308", "2014-06 简体中文版；单册", ["https://book.douban.com/subject/25872646/"], "移除英文字段及英文封面；绘者页未单列，保留作品层面署名。"),
    "the-gruffalo": fields("任溶溶", "外语教学与研究出版社", 2005, "9787560048666", "2005-05 简体中文版；单册", ["https://book.douban.com/subject/1322752/"], "移除英文字段及英文封面；绘者按书目页绘者栏保留。"),
    "beng-beng-beng": fields("", "二十一世纪出版社", 2008, "9787539143507", "2008-10 简体中文版；蒲蒲兰绘本馆", ["https://book.douban.com/subject/3299715/", "https://openlibrary.org/isbn/9787539143507.json"], "蒲蒲兰为品牌，个人译者未确认。"),
    "swimmy": fields("彭懿", "南海出版公司", 2010, "9787544245906", "2010-01 简体中文版；单册", ["https://book.douban.com/subject/4237559/"], "不与2005版9787544238854混用。"),
    "the-magic-school-bus": fields("", "贵州人民出版社", 2018, "9787221111920", "2018-05 神奇校车·图画书版；单册", ["https://book.douban.com/subject/35785568/"], "不与2011阅读版、2022拼音版混用；个人译者未确认。"),
}

PENDING = {
    "pat-the-bunny": "未确认简体中文版权页；原ISBN 9780307123405校验失败且OL404；英文Golden Books版不能当中文版。",
    "baby-touch-peekaboo": "DK为品牌/原版机构，简体中文版权页与版次未确认。",
    "where-is-baby-bear": "只确认15册套装，目录未读到藏猫猫；套装ISBN/年份不能下放给单册。",
    "who-is-hiding": "同名来源为大西悟、二十一世纪社，与本条五味太郎/明天社冲突；禁止错配。",
    "pu-pu-pu": "同名来源为谷川俊太郎/元永定正、南海社，与本条长新太/少年儿童社冲突；禁止错配。",
    "frog-and-toad": "只确认明天社全四册套装；单册《好朋友》ISBN/译者/年份未确认。",
}


def new_book(book_id, title, original, author, illustrator, translator, age_min, age_max,
             categories, tags, minutes, difficulty, isbn, publisher, year, edition,
             sources, summary, why_read, reading_tip, notes="", volumes=None):
    book = {
        "id": book_id, "title": title, "original_title": original, "author": author,
        "illustrator": illustrator, "translator": translator, "age_min": age_min, "age_max": age_max,
        "categories": categories, "tags": tags, "summary": summary, "why_read": why_read,
        "reading_tip": reading_tip, "minutes": minutes, "difficulty": difficulty, "cover_url": "",
        "isbn": isbn, "publisher": publisher, "published_year": year,
        "source_type": "cross_platform_review", "source_urls": sources,
        "review_status": "approved", "featured": False, "added_at": TODAY,
        "edition": edition, "notes": notes or "跨平台候选已按定版入库；证据为B级可靠书目页。",
    }
    if volumes:
        book["volumes"] = volumes
    return book


NEW_BOOKS = [
    new_book("hug", "抱抱", "Hug", "杰兹·阿波罗", "杰兹·阿波罗", "信谊编辑部", 0, 1,
             ["亲情", "互动"], ["低幼", "拥抱", "亲子"], 4, "陪读", "9787533296049", "明天出版社", 2018,
             "2018-02 新版精装；信谊宝宝起步走；单册",
             ["https://book.douban.com/subject/30709588/", "https://openlibrary.org/isbn/9787533296049.json"],
             "小猩猩抱着妈妈不肯撒手，一路看见大象、狮子、长颈鹿等动物拥抱。画面连贯，文字很少，孩子能沿着情节猜到下一步。",
             "拥抱是孩子熟悉又明确的动作。简洁画面把亲情、分离和重聚连在一起，适合还不太能坐稳听长故事的小宝宝。",
             "每看到一种动物就停下来，让孩子找找谁抱住了谁；读完后给宝宝一个舒服的拥抱，不强求他回应。"),
    new_book("my-dad", "我爸爸", "My Dad", "安东尼·布朗", "安东尼·布朗", "余治莹", 2, 3,
             ["亲情", "想象"], ["父子", "睡前", "家庭"], 7, "陪读", "9787543464582", "河北教育出版社", 2007,
             "2007-04 精装；启发精选国际大师名作绘本；单册",
             ["https://book.douban.com/subject/2117875/", "https://openlibrary.org/isbn/9787543464582.json"],
             "孩子用充满想象的比喻介绍自己的爸爸：他像马一样能吃，像房子一样高大，也能在夜里变得温柔。熟悉的日常藏在夸张画面里。",
             "它让孩子练习观察和表达自己眼中的家人。比喻不按常理，却不要求孩子逐句解释，适合一起看图找细节。",
             "每翻一页先问“爸爸像什么”，再读文字；读完后让孩子用一种动物或东西形容自己的家人。",
             notes="OL同ISBN记2012-01-01，与豆瓣2007-04冲突；采用豆瓣首版2007，2012视为重印/编目差异。"),
    new_book("my-mum", "我妈妈", "My Mum", "安东尼·布朗", "安东尼·布朗", "余治莹", 2, 3,
             ["亲情", "想象"], ["母子", "家庭", "睡前"], 7, "陪读", "9787543464575", "河北教育出版社", 2007,
             "2007-04 精装；启发精选国际大师名作绘本；单册",
             ["https://book.douban.com/subject/2121010/", "https://openlibrary.org/isbn/9787543464575.json"],
             "孩子眼中的妈妈会做饭、会打扮，也会在夜深时变得柔软。她有许多模样，始终是孩子熟悉、安心的那个人。",
             "画面把妈妈的日常能力和可爱糗事放在一起，孩子容易发现家人的不同侧面，也愿意说说自己看到的妈妈。",
             "读到妈妈变换服装和职业时停一下，让孩子猜下一页；最后请孩子说出妈妈今天做过的一件小事。",
             notes="原作名My Mum；豆瓣与OL月份不一致，年份一致。"),
    new_book("tales-from-oak-forest", "橡树林的故事", "", "朱莉娅·唐纳森", "阿克塞尔·舍夫勒", "林小惠", 1, 2,
             ["认知", "生活习惯"], ["翻翻书", "纸板书", "双语", "8册套装"], 8, "陪读", "9787541775949", "未来出版社", 2024,
             "2024-01 大师经典翻翻书；全8册纸板书；乐乐趣出品", ["https://book.douban.com/subject/36794594/"],
             "八本纸板书围绕獾、鼹鼠、小猪、小猫、狐狸、小兔子、小松鼠和小熊展开。翻页把乐器、衣物、颜色和家居用品藏进小故事，文字简短，中英双语。",
             "每册一个生活主题，翻页带来清楚的寻找乐趣。可以按孩子当天的兴趣选一册，不必把八本一次读完。",
             "先选一册，翻页前让孩子猜藏起来的东西；读完请他找出家里一件同类物品，再说出它的名字。",
             notes="按全8册套书一条记录；不与3/5/6/11册组合混用。OL该ISBN返回404，仅豆瓣直接书目证据，等级B-。",
             volumes=["獾的乐队", "鼹鼠的眼镜丢了", "小猪捉迷藏", "小猫学做饭", "狐狸先生找袜子", "小兔子睡午觉", "小松鼠堆雪人", "小熊去送信"]),
]


def main():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    books = data["books"]
    by_id = {book["id"]: book for book in books}
    if len(by_id) != 18:
        raise SystemExit(f"Expected one-time 18-book source, found {len(books)}")
    for book_id, changes in CONFIRMED.items():
        book = by_id[book_id]
        for key, value in changes.items():
            if key == "sources":
                book["source_urls"] = list(dict.fromkeys(book.get("source_urls", []) + value))
            else:
                book[key] = value
        book["cover_url"] = ""
    by_id["brown-bear-brown-bear"]["title"] = "棕色的熊、棕色的熊，你在看什么？"
    by_id["goodnight-moon"]["title"] = "晚安，月亮"
    by_id["frederick"]["original_title"] = "Frédéric"
    by_id["the-gruffalo"]["author"] = "朱莉亚·唐纳森"
    by_id["the-gruffalo"]["illustrator"] = "艾赛尔·薛弗勒"
    by_id["where-the-wild-things-are"]["illustrator"] = ""
    by_id["where-the-wild-things-are"]["notes"] += " 绘者页未单列，清空以避免把作品作者惯例当成本版字段。"
    for book_id, note in PENDING.items():
        by_id[book_id].update(isbn="", publisher="", published_year=0, cover_url="",
                              edition="中文版具体版本待核对", review_status="pending", notes=note)
        by_id[book_id]["author"] = by_id[book_id]["author"].strip()
        by_id[book_id]["illustrator"] = by_id[book_id].get("illustrator", "").strip()
    for book in NEW_BOOKS:
        if book["id"] in by_id:
            raise SystemExit(f"Refusing duplicate new id: {book['id']}")
        books.append(book)
    data["updated_at"] = TODAY
    SOURCE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK: {len(books)} records; {len(NEW_BOOKS)} cross-platform additions")


if __name__ == "__main__":
    main()
