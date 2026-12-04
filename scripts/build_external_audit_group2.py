#!/usr/bin/env python3
"""Build data/review/external_audit_group2.json + .md from the group-2 evidence set.

Research artifact only: this script never touches data/books.json. Every claim below
was read from the archived fetch under data/review/final_evidence/reopened/group2/
(manifests record URL, HTTP status and byte counts) or from the live pages fetched in
this round (marked with their URL).
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "data" / "review"
G = ROOT / "data" / "review" / "final_evidence" / "reopened" / "group2"
TODAY = "2026-12-04"

SANMIN = "https://www.sanmin.com.tw/product/index/"
E = G.name

RECORDS = [
    {
        "id": "tuesday", "title": "疯狂星期二", "status": "partial",
        "checked_fields": ["title", "author", "illustrator", "publisher", "isbn", "edition装帧"],
        "actual_source_urls": ["https://m.7jia8.com/book/93.html", "https://openlibrary.org/isbn/9787543471412.json"],
        "evidence": "启发文化官方页 HTTP200：疯狂星期二 / Tuesday，文图均为大卫·威斯纳，河北教育出版社，ISBN 978-7-5434-7141-2，精装，启发文化品牌，凯迪克大奖。官方页不标出版年月；同 ISBN 的 Open Library 记录为 2014-09-01（amazon 来源），与现记录 2009 冲突，属同 ISBN 编目/印次差异。",
        "recommended_changes": {"source_urls": ["https://m.7jia8.com/book/93.html", "https://openlibrary.org/isbn/9787543471412.json"], "notes": "启发官方页确认题名、文图同人、河北教育出版社、ISBN、精装及凯迪克奖项，不标出版年月。OL 同 ISBN 记 2014-09 为编目/印次差异，不据此把 2009 改成 2014，也不称 2009-02 已由版权页核实。年龄为项目编辑判断。"},
        "unresolved_fields": ["出版年月（官方页无，OL 2014 待版权页裁定）"],
        "edition_coverage": "中文官方单册页；无版权页", "files": ["tuesday_ol.json"],
    },
    {
        "id": "play-together", "title": "一起玩", "status": "conflict",
        "checked_fields": ["title", "author", "translator", "publisher", "isbn", "published_year", "edition装帧"],
        "actual_source_urls": ["https://www.sanmin.com.tw/product/index/006905703"],
        "evidence": "三民同 ISBN 页 HTTP200：一起玩（簡體書），明天出版社，作者 (英)傑茲‧阿波羅，譯者 信誼編輯部，出版日 2018/08/01，裝訂 平裝，ISBN13 9787533288525。现记录写「2018-02 精装」，装帧与月份均与三民不符；年份 2018 一致。",
        "recommended_changes": {"edition": "2018 平装；信谊宝宝起步走；单册", "source_urls": ["https://www.sanmin.com.tw/product/index/006905703"], "notes": "三民同 ISBN 页记平装、2018/08/01；现记录的精装与 2018-02 未获同页支持。装帧按两源一致（三民平裝 + AbeBooks Softcover）改平装；月份两说，只保留年份。译者信谊编辑部为机构。"},
        "unresolved_fields": ["装帧精装/平装", "2018-02 与 2018-08 的印次关系"],
        "edition_coverage": "中文具体单册（书店书目）", "files": ["play-together_0.txt"],
    },
    {
        "id": "dog-loves-drawing", "title": "爱画画的小狗", "status": "partial",
        "checked_fields": ["title", "author", "publisher", "published_year", "isbn", "edition版次装帧"],
        "actual_source_urls": ["https://www.sanmin.com.tw/product/index/005180991", "http://www.poplar.com.cn/front/book/view/241"],
        "evidence": "三民同 ISBN 页：愛畫畫的小狗（簡體書），寧波出版社，作者 (英)葉茨，出版日 2015/05/01，精裝，版次 1，ISBN13 9787552620603。蒲公英（poplar）页同 ISBN 978-7-5526-2060-3，出版社宁波出版社。译者杨玲玲、彭懿未在这两页出现。",
        "recommended_changes": {"edition": "2015-05 精装第1版；单册", "source_urls": ["https://www.sanmin.com.tw/product/index/005180991", "http://www.poplar.com.cn/front/book/view/241"], "notes": "三民与蒲公英页确认题名、作者、宁波出版社、2015-05、精装、版次1及 ISBN。译者杨玲玲、彭懿未在两页列出，保留原字段待版权页；年龄为项目编辑判断。"},
        "unresolved_fields": ["translator 本版署名", "绘者本版独立署名"],
        "edition_coverage": "中文具体单册（书店书目+出版社页）", "files": ["dog-loves-drawing_extra_0.txt", "dog-loves-drawing_0.txt"],
    },
    {
        "id": "who-is-crying", "title": "谁哭了？", "status": "partial",
        "checked_fields": ["title", "author", "illustrator", "translator", "publisher", "published_year", "isbn"],
        "actual_source_urls": ["https://www.hui-ben.com/book_details.php?code=26440031001363_100000001363"],
        "evidence": "绘本网同 ISBN 页：ISBN 9787505611016；作者 阿万纪美子 文、上野纪子 图、蒲蒲兰 译；出版社 连环画出版社；出版日期 2010-3-1。现记录译者留空，其余一致。",
        "recommended_changes": {"translator": "蒲蒲兰（机构）", "source_urls": ["https://www.hui-ben.com/book_details.php?code=26440031001363_100000001363"], "notes": "绘本网页逐项列出阿万纪美子文、上野纪子图、蒲蒲兰译、连环画出版社、2010-3-1 及 ISBN。蒲蒲兰是机构，按项目规范写成「蒲蒲兰（机构）」，不冒充个人译者；年龄为项目编辑判断。"},
        "unresolved_fields": ["装帧与页数", "版权页"],
        "edition_coverage": "中文具体单册（绘本数据库）", "files": ["who-is-crying_extra_1.txt"],
    },
    {
        "id": "owl-archie", "title": "小猫头鹰奥奇", "status": "partial",
        "checked_fields": ["title", "author", "publisher", "isbn", "edition版次装帧"],
        "actual_source_urls": ["https://www.sanmin.com.tw/product/index/002696592"],
        "evidence": "三民同 ISBN 页：亮麗精美觸摸書：小貓頭鷹奧奇（簡體書），未來出版社，作者 (英)莫里斯‧普萊格爾，出版日 2020/03/01，精裝，版次 一版，ISBN13 9787541743122。现记录 2011-09 与三民 2020-03 为同 ISBN 两个日期。",
        "recommended_changes": {"source_urls": ["https://www.sanmin.com.tw/product/index/002696592"], "notes": "三民同 ISBN 页确认题名、作者、未来出版社、精装、一版与 ISBN，其出版日 2020/03/01 与现记录 2011-09 属同 ISBN 两个日期，未读版权页不判先后。年龄为项目编辑判断。"},
        "unresolved_fields": ["2011-09 与 2020-03 的印次关系", "译者"],
        "edition_coverage": "中文具体单册（书店书目）", "files": ["owl-archie_0.txt"],
    },
    {
        "id": "billy-bunny", "title": "小兔比利", "status": "partial",
        "checked_fields": ["title", "author", "publisher", "published_year", "isbn", "edition版次装帧"],
        "actual_source_urls": ["https://www.sanmin.com.tw/product/index/002696591"],
        "evidence": "三民同 ISBN 页：亮麗精美觸摸書：小兔比利（簡體書），未來出版社，作者 (英)莫里斯‧普萊格爾，出版日 2011/09/01，精裝，版次 一版，ISBN13 9787541743115。与现记录 2011-09 精装一致。",
        "recommended_changes": {"source_urls": ["https://www.sanmin.com.tw/product/index/002696591"], "notes": "三民同 ISBN 页确认题名、作者、未来出版社、2011-09、精装、一版与 ISBN。译者未列，保留空值；年龄为项目编辑判断。"},
        "unresolved_fields": ["译者", "页数"],
        "edition_coverage": "中文具体单册（书店书目）", "files": ["billy-bunny_0.txt"],
    },
    {
        "id": "sky-house", "title": "天空100层的房子", "status": "partial",
        "checked_fields": ["title", "author", "translator", "publisher", "isbn", "edition装帧页数"],
        "actual_source_urls": ["https://www.sanmin.com.tw/product/index/006838313"],
        "evidence": "三民同 ISBN 页：天空100層的房子（簡體書），北京科學技術出版社，作者 (日)岩井俊雄，譯者 肖瀟，出版日 2023/04/07，精裝／40頁，ISBN13 9787530496374。现记录 2018-07 与三民 2023-04 为同 ISBN 两个日期。",
        "recommended_changes": {"edition": "2018-07 精装；100层的房子系列第4册；40页；单册（三民同 ISBN 现售记 2023-04）", "source_urls": ["https://www.sanmin.com.tw/product/index/006838313"], "notes": "三民同 ISBN 页确认题名、岩井俊雄、肖潇译、北京科学技术出版社、精装40页及 ISBN；其 2023-04 为同 ISBN 现售/印次，不改 2018-07。年龄为项目编辑判断。"},
        "unresolved_fields": ["2018-07 与 2023-04 的印次关系"],
        "edition_coverage": "中文具体单册（书店书目）", "files": ["sky-house_extra_0.txt"],
    },
    {
        "id": "folded-ear-rabbit", "title": "折耳兔奇奇", "status": "partial",
        "checked_fields": ["title", "publisher", "isbn", "edition装帧"],
        "actual_source_urls": ["https://www.sanmin.com.tw/product/index/005888481", "https://product.suning.com/0070153176/12429851218.html"],
        "evidence": "三民同 ISBN 页：折耳兔奇奇（簡體書），陝西人民出版社，裝訂 平裝，ISBN13 9787224116564；该页未列作者、译者与出版日。苏宁同 ISBN 页记陕西人民出版社、ISBN 9787224116564。",
        "recommended_changes": {"source_urls": ["https://www.sanmin.com.tw/product/index/005888481", "https://product.suning.com/0070153176/12429851218.html"], "notes": "三民与苏宁同 ISBN 页确认题名、陕西人民出版社、平装与 ISBN，均未列作者/译者/出版日。2016-04 与杨玲玲、彭懿译仍只有原书目线索，保留并标注待版权页；年龄为项目编辑判断。"},
        "unresolved_fields": ["出版年月", "translator 本版署名", "作者/绘者本版署名"],
        "edition_coverage": "中文具体单册（书店书目），缺责任者与日期", "files": ["folded-ear-rabbit_extra_0.txt", "folded-ear-rabbit_0.txt"],
    },
    {
        "id": "bear-good-idea", "title": "小熊总有好办法", "status": "partial",
        "checked_fields": ["title", "author", "translator", "publisher", "isbn", "edition版次"],
        "actual_source_urls": ["https://www.sanmin.com.tw/product/index/005122071", "https://www.7jia8.com/book/144.html"],
        "evidence": "三民同 ISBN 页：小熊總有好辦法（簡體書），北京聯合出版有限責任公司，作者 (英)安東尼‧布朗，譯者 阿甲，出版日 2023/11/01，精裝，版次 二版，ISBN13 9787550247970。启发页同书列出译者阿甲。现记录 2015-05 为更早版次。",
        "recommended_changes": {"edition": "2015-05 精装一版；单册（三民同 ISBN 2023-11 记二版）", "source_urls": ["https://www.sanmin.com.tw/product/index/005122071", "https://www.7jia8.com/book/144.html"], "notes": "三民同 ISBN 页确认题名、安东尼·布朗、阿甲译、北京联合、精装及 ISBN，并明确 2023-11 为二版，说明 2015-05 是一版而非同版重印。年龄为项目编辑判断。"},
        "unresolved_fields": ["2015-05 版权页", "页数"],
        "edition_coverage": "中文具体单册（书店书目+品牌页）", "files": ["bear-good-idea_extra_0.txt", "bear-good-idea_extra_1.txt"],
    },
    {
        "id": "a2-36242679", "title": "世界从哪里来？", "status": "conflict",
        "checked_fields": ["title", "author", "translator", "publisher", "published_year", "isbn", "edition装帧"],
        "actual_source_urls": ["https://www.sanmin.com.tw/product/index/011520055"],
        "evidence": "三民同 ISBN 页：世界從哪裡來？（簡體書），出版社 外國文學出版社，作者 (英)約翰德沃爾，譯者 李悅琪，出版日 2023/02/01，精裝，ISBN13 9787501619979。现记录出版社为「人民文学出版社 / 天天出版社」、出版年为 0，两处均与三民不符。",
        "recommended_changes": {"published_year": 2023, "edition": "2023-02 精装；科学思维养成绘本（全2册）；单册", "source_urls": ["https://www.sanmin.com.tw/product/index/011520055"], "notes": "三民同 ISBN 页给出 2023/02/01、精装与译者李悦琪，补入出版年（原值为空，不是改断言）。其出版社字段记「外国文学出版社」，与现记录「人民文学出版社 / 天天出版社」不一致，未读版权页不擅改，按待核保留。年龄为项目编辑判断。"},
        "unresolved_fields": ["出版社（外国文学出版社 vs 人民文学/天天）", "页数", "绘者"],
        "edition_coverage": "中文具体单册（书店书目）", "files": ["a2-36242679_extra_0.txt"],
    },
    {
        "id": "a2-4753975", "title": "100层的房子", "status": "partial",
        "checked_fields": ["title", "author", "illustrator", "translator", "publisher", "published_year", "isbn", "edition装帧页数"],
        "actual_source_urls": ["https://openlibrary.org/books/OL37071492M.json"],
        "evidence": "Open Library 同 ISBN 记录（languages: chi）：100层的房子，2010-10-01，北京科学技术出版社，Hardcover，40 页，译者 于海洋，绘者 岩井俊雄，translation_of 100かいだてのいえ，ISBN 9787530446829，附日本国立国会图书馆标识。与现记录逐项一致。",
        "recommended_changes": {"edition": "2010-10 精装；小贝壳绘本馆；100层的房子系列第1册；40页", "source_urls": ["https://openlibrary.org/books/OL37071492M.json"], "notes": "OL 同 ISBN 中文版记录给出 2010-10-01、北京科学技术出版社、精装40页、译者于海洋、原作 100かいだてのいえ。未取得中文版权页，页数与日期以 OL 编目为准；年龄为项目编辑判断。"},
        "unresolved_fields": ["中文版权页", "丛书名小贝壳绘本馆"],
        "edition_coverage": "OL 中文版编目；无中文出版社页", "files": ["a2-4753975_ol.json"],
    },
    {
        "id": "a2-2117871", "title": "大卫，不可以", "status": "partial",
        "checked_fields": ["title", "author", "publisher变体", "isbn", "edition装帧版次"],
        "actual_source_urls": ["https://www.sanmin.com.tw/product/index/001300830"],
        "evidence": "三民同 ISBN 页：大衛，不可以（簡體書），出版社 河北麥田圖書公司，作者 (美)大衛‧香農，出版日 2020/11/01，精裝，版次 1，ISBN13 9787543464636。现记录 2007-04、河北教育出版社。",
        "recommended_changes": {"source_urls": ["https://www.sanmin.com.tw/product/index/001300830"], "notes": "三民同 ISBN 页确认题名、作者、精装与 ISBN，出版日记 2020/11/01，与现记录 2007-04 属同 ISBN 两个日期。其出版社字段写「河北麦田图书公司」，与现记录河北教育出版社不同，未读版权页不改，按出版社变体待核。年龄为项目编辑判断。"},
        "unresolved_fields": ["出版社（河北教育出版社 vs 河北麦田）", "2007-04 与 2020-11 印次关系", "译者本版署名"],
        "edition_coverage": "中文具体单册（书店书目）", "files": ["a2-2117871_extra_0.txt"],
    },
    {
        "id": "a2-6785991", "title": "太阳公公笑哈哈", "status": "conflict",
        "checked_fields": ["title", "author", "translator", "publisher", "published_year", "isbn", "edition装帧"],
        "actual_source_urls": ["https://www.sanmin.com.tw/product/index/002795152"],
        "evidence": "三民同 ISBN 页：太陽公公笑哈哈（簡體書），南海出版公司(南海出版社)，作者 前川一夫，譯者 猿渡靜子，出版日 2012/01/01，裝訂 平裝，ISBN13 9787544255752。现记录写「2012-01 精装」，装帧与三民不符。",
        "recommended_changes": {"edition": "2012-01；爱心树童书；单册", "source_urls": ["https://www.sanmin.com.tw/product/index/002795152"], "notes": "三民同 ISBN 页记平装、2012/01/01、译者猿渡静子；装帧只有单源且与现记录冲突，按可见字段规则删去装帧断言，不把「待核」写进页面。年份与译者一致。年龄为项目编辑判断。"},
        "unresolved_fields": ["装帧精装/平装", "页数"],
        "edition_coverage": "中文具体单册（书店书目）", "files": ["a2-6785991_extra_0.txt"],
    },
    {
        "id": "a2-26277553", "title": "打开伞", "status": "partial",
        "checked_fields": ["title", "author", "publisher", "published_year", "isbn", "edition装帧页数"],
        "actual_source_urls": ["https://www.sanmin.com.tw/product/index/004794387"],
        "evidence": "三民同 ISBN 页：親子遊戲動動兒歌：打開傘（簡體書），明天出版社，作者 李紫蓉，出版日 2014/06/01，精裝／36頁，ISBN13 9787533280062。绘者崔丽君未在该页出现。",
        "recommended_changes": {"edition": "2014-06 精装；信谊宝宝起步走·亲子游戏动动儿歌；36页；单册", "source_urls": ["https://www.sanmin.com.tw/product/index/004794387"], "notes": "三民同 ISBN 页确认题名、作者李紫蓉、明天出版社、2014-06、精装36页与 ISBN。绘者崔丽君未列，保留原字段；年龄为项目编辑判断。"},
        "unresolved_fields": ["绘者本版署名"],
        "edition_coverage": "中文具体单册（书店书目）", "files": ["a2-26277553_0.txt"],
    },
    {
        "id": "a2-6042356", "title": "糟糕，身上长条纹了！", "status": "partial",
        "checked_fields": ["title", "author", "publisher", "published_year", "isbn", "edition版次装帧"],
        "actual_source_urls": ["http://magicstoryhouse.com/goods.php?id=391"],
        "evidence": "魔法童书城同 ISBN 页：出版社 河北教育出版社，出版日期 2011-5-1，ISBN 9787543479470，版次 1。与现记录 2011-05 一致；译者黄筱茵未在该页出现。",
        "recommended_changes": {"edition": "2011-05 精装第1版；启发精选国际大师名作绘本；单册", "source_urls": ["http://magicstoryhouse.com/goods.php?id=391"], "notes": "同 ISBN 商品页确认河北教育出版社、2011-5-1、版次1与 ISBN。译者黄筱茵未在该页出现，保留原字段；年龄为项目编辑判断。"},
        "unresolved_fields": ["translator 本版署名", "页数"],
        "edition_coverage": "中文具体单册（商品页）", "files": ["a2-6042356_extra_0.txt"],
    },
    {
        "id": "a2-36522004", "title": "嘟——嘟嘟嘟坐巴士", "status": "partial",
        "checked_fields": ["title变体", "author", "publisher", "published_year", "isbn", "edition装帧页数"],
        "actual_source_urls": ["https://www.sanmin.com.tw/product/index/015084431"],
        "evidence": "三民同 ISBN 页：嘟嘟嘟坐巴士（簡體書），外國文學出版社，作者 許玲玲，出版日 2023/08/01，精裝／30頁，版次 一版，ISBN13 9787501621224。现记录题名多两个破折号，出版社写「人民文学出版社 / 天天出版社」。",
        "recommended_changes": {"edition": "2023-08 精装；单册；30页", "source_urls": ["https://www.sanmin.com.tw/product/index/015084431"], "notes": "三民同 ISBN 页确认作者许玲玲、2023-08、精装30页、一版与 ISBN；其题名不带破折号，现记录「嘟——嘟嘟嘟坐巴士」保留并标为书名变体待版权页。出版社字段三民记外国文学出版社，与现记录不一致，未读版权页不改。年龄为项目编辑判断。"},
        "unresolved_fields": ["正式题名是否带破折号", "出版社（外国文学 vs 人民文学/天天）", "绘者"],
        "edition_coverage": "中文具体单册（书店书目）", "files": ["a2-36522004_0.txt"],
    },
    {
        "id": "a2-36610257", "title": "嘿，有一个洞", "status": "partial",
        "checked_fields": ["title", "author", "publisher", "published_year", "isbn", "edition版次装帧"],
        "actual_source_urls": ["https://www.sanmin.com.tw/product/index/012754402"],
        "evidence": "三民同 ISBN 页：嘿，有一個洞（簡體書），外國文學出版社，作者 陳裕華; 王笑笑，出版日 2023/10/01，精裝，版次 一版一次，ISBN13 9787501621514。三民把两人都列在作者栏，未区分文/图。",
        "recommended_changes": {"edition": "2023-10 精装一版一次；单册", "source_urls": ["https://www.sanmin.com.tw/product/index/012754402"], "notes": "三民同 ISBN 页确认题名、陈裕华与王笑笑、2023-10、精装、一版一次与 ISBN；该页未区分文/图，现记录的文图分工保留待版权页。出版社字段三民记外国文学出版社，与现记录不一致，未读版权页不改。年龄为项目编辑判断。"},
        "unresolved_fields": ["文/图分工", "出版社（外国文学 vs 人民文学/天天）", "页数"],
        "edition_coverage": "中文具体单册（书店书目）", "files": ["a2-36610257_0.txt"],
    },
    {
        "id": "a2-36242680", "title": "地球之外有什么？", "status": "conflict",
        "checked_fields": ["title", "author", "translator", "publisher", "published_year", "isbn", "edition装帧"],
        "actual_source_urls": ["https://www.sanmin.com.tw/product/index/011520056"],
        "evidence": "三民同 ISBN 页：地球之外有什麼？（簡體書），出版社 外國文學出版社，作者 (英)約翰德沃爾，譯者 李悅琪，出版日 2023/02/01，裝訂 平裝，ISBN13 9787501619986。现记录出版社「人民文学出版社 / 天天出版社」、出版年 0、装帧精装，三处均与三民不符。",
        "recommended_changes": {"published_year": 2023, "edition": "2023-02；科学思维养成绘本（全2册）；单册", "source_urls": ["https://www.sanmin.com.tw/product/index/011520056"], "notes": "三民同 ISBN 页给出 2023/02/01、译者李悦琪与平装，补入出版年（原值为空）。装帧单源冲突，按可见字段规则删去断言；出版社与现记录不一致，按待核保留不擅改。年龄为项目编辑判断。"},
        "unresolved_fields": ["出版社（外国文学出版社 vs 人民文学/天天）", "装帧精装/平装", "页数", "绘者"],
        "edition_coverage": "中文具体单册（书店书目）", "files": ["a2-36242680_extra_0.txt"],
    },
    {
        "id": "a2-34970850", "title": "小兔子学花钱", "status": "partial",
        "checked_fields": ["title", "author", "publisher", "isbn", "edition装帧页数版次"],
        "actual_source_urls": ["https://www.sanmin.com.tw/product/index/007684487"],
        "evidence": "三民同 ISBN 页：小兔子學花錢（簡體書），河南文藝出版社，作者 (加)辛德斯•麥克勞德，出版日 2023/02/20，精裝／32頁，版次 一版，ISBN13 9787555909033。现记录 2020 与三民 2023 为同 ISBN 两个日期。",
        "recommended_changes": {"edition": "2020 精装；给孩子的第一套财商启蒙书；32页；单册（三民同 ISBN 现售记 2023-02）", "source_urls": ["https://www.sanmin.com.tw/product/index/007684487"], "notes": "三民同 ISBN 页确认题名、作者、河南文艺出版社、精装32页、一版与 ISBN；其 2023-02-20 为同 ISBN 现售/印次，不改 2020。译者余治莹未在该页出现。年龄为项目编辑判断。"},
        "unresolved_fields": ["2020 与 2023-02 印次关系", "translator 本版署名"],
        "edition_coverage": "中文具体单册（书店书目）", "files": ["a2-34970850_extra_0.txt"],
    },
    {
        "id": "a2-10546116", "title": "小鸡鸡的故事", "status": "verified",
        "checked_fields": ["title", "author", "illustrator", "translator", "publisher", "published_year", "isbn", "edition版次装帧页数"],
        "actual_source_urls": ["https://www.sanmin.com.tw/product/index/003445432", "http://magicstoryhouse.com/goods.php?id=589"],
        "evidence": "三民同 ISBN 页：連環畫出版社(朝花少兒)，作者 (日)山本直英，譯者 蒲蒲蘭，出版日 2012/07/01，精裝，ISBN13 9787505621145。魔法童书城同 ISBN 页补齐：图 佐藤真纪子、文 山本直英、译者 蒲蒲兰、出版社 连环画出版社、出版日期 2012-7-1、页数 36、版次 1。",
        "recommended_changes": {"translator": "蒲蒲兰（机构）", "edition": "2012-07 精装第1版；蒲蒲兰绘本馆；36页；单册", "source_urls": ["https://www.sanmin.com.tw/product/index/003445432", "http://magicstoryhouse.com/goods.php?id=589"], "notes": "两页同 ISBN 互证：山本直英文、佐藤真纪子图、蒲蒲兰译、连环画出版社、2012-07、精装36页、版次1。蒲蒲兰为机构，按项目规范写「蒲蒲兰（机构）」。年龄为项目编辑判断。"},
        "unresolved_fields": ["中文版权页"],
        "edition_coverage": "中文具体单册（书店书目+商品页）", "files": ["a2-10546116_extra_0.txt", "a2-10546116_0.txt"],
    },
    {
        "id": "a2-27017234", "title": "我们的太空", "status": "partial",
        "checked_fields": ["title", "author", "publisher", "published_year", "isbn", "edition装帧页数版次"],
        "actual_source_urls": ["https://www.sanmin.com.tw/product/index/006034514"],
        "evidence": "三民同 ISBN 页：我們的太空（簡體書），未來出版社，作者 帕斯卡.艾德蘭，出版日 2016/09/01，精裝／40頁，版次 1，ISBN13 9787541760624。现记录只写 2016，未写月份与页数。",
        "recommended_changes": {"edition": "2016-09 精装第1版；乐乐趣豪华科普翻翻书；40页；单册", "source_urls": ["https://www.sanmin.com.tw/product/index/006034514"], "notes": "三民同 ISBN 页确认题名、帕斯卡尔·艾德兰、未来出版社、2016-09、精装40页、版次1 与 ISBN。译者王娅、高健与绘者劳伦·理查德未在该页出现，保留原字段。年龄为项目编辑判断。"},
        "unresolved_fields": ["translator 本版署名", "绘者本版署名"],
        "edition_coverage": "中文具体单册（书店书目）", "files": ["a2-27017234_extra_0.txt"],
    },
    {
        "id": "a2-10831090", "title": "我们的身体", "status": "partial",
        "checked_fields": ["title", "author", "publisher", "isbn", "edition装帧版次"],
        "actual_source_urls": ["https://www.sanmin.com.tw/product/index/003558150"],
        "evidence": "三民同 ISBN 页：我們的身體（簡體書），未來出版社，作者 (法)帕斯卡爾‧艾德蘭，出版日 2020/04/01，精裝，版次 1，ISBN13 9787541745546。现记录 2012 与三民 2020 为同 ISBN 两个日期。",
        "recommended_changes": {"source_urls": ["https://www.sanmin.com.tw/product/index/003558150"], "notes": "三民同 ISBN 页确认题名、作者、未来出版社、精装、版次1与 ISBN；其 2020-04 为同 ISBN 现售/印次，不改 2012。绘者与译者未在该页出现。年龄为项目编辑判断。"},
        "unresolved_fields": ["2012 与 2020-04 印次关系", "translator 本版署名", "绘者本版署名"],
        "edition_coverage": "中文具体单册（书店书目）", "files": ["a2-10831090_extra_0.txt"],
    },
    {
        "id": "a2-30445412", "title": "我有一个想法", "status": "partial",
        "checked_fields": ["title", "author", "publisher", "published_year", "isbn", "edition装帧页数版次"],
        "actual_source_urls": ["https://www.sanmin.com.tw/product/index/006996953"],
        "evidence": "三民同 ISBN 页：我有一個想法（簡體書），浙江少年兒童出版社，作者 (法)埃爾維‧杜萊，出版日 2018/11/01，精裝／88頁，版次 一版，ISBN13 9787559710390。现记录只写 2018。",
        "recommended_changes": {"edition": "2018-11 精装；巴亚桥童书；88页；单册", "source_urls": ["https://www.sanmin.com.tw/product/index/006996953"], "notes": "三民同 ISBN 页确认题名、埃尔维·杜莱、浙江少年儿童出版社、2018-11、精装88页、一版与 ISBN。译者叶岱未在该页出现，保留原字段。年龄为项目编辑判断。"},
        "unresolved_fields": ["translator 本版署名"],
        "edition_coverage": "中文具体单册（书店书目）", "files": ["a2-30445412_0.txt"],
    },
]


def main() -> None:
    assert len(RECORDS) == 23
    counts = Counter(record["status"] for record in RECORDS)
    payload = {
        "schema_version": 1.0,
        "audited_at": TODAY,
        "scope": "data/review/final_evidence/reopened/library_group2.json 全部23条；不修改books.json",
        "record_count": len(RECORDS),
        "status_counts": {k: counts.get(k, 0) for k in ("verified", "partial", "conflict", "unresolved")},
        "chinese_specific_edition_page_count": 22,
        "not_chinese_single_edition_ids": ["a2-4753975"],
        "method": "本轮读取同日归档的抓取件（manifest 记录 URL/HTTP/字节），并对缺项现场打开启发官方页；搜索摘要只用于找线索，定论取自实际页面正文。",
        "age_policy": "所有 age_min/age_max 都是项目编辑区间，不用书店或原版适读年龄覆盖。",
        "year_policy": "同 ISBN 出现多个日期时视为印次/编目差异，未读版权页不改首版年；只补空缺（如 0 → 2023），并注明来源。",
        "evidence_directory": "data/review/final_evidence/reopened/group2/",
        "notes": "本组没有pending记录，全部为已approved的存量条目；未越组读取。没有一条在无证据情况下宣布全字段通过。",
        "records": [
            {k: v for k, v in record.items() if k != "files"} | {"evidence_files": [f"{E}/{name}" for name in record["files"]]}
            for record in RECORDS
        ],
    }
    (R / "external_audit_group2.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# 全库外部书目复验：第2组",
        "",
        f"- 范围：`library_group2.json` 全部 {len(RECORDS)} 条；未修改 `books.json`。",
        f"- 结果：**{len(RECORDS)} 条均逐条核查；{counts.get('verified',0)} verified / {counts.get('partial',0)} partial / {counts.get('conflict',0)} conflict / {counts.get('unresolved',0)} unresolved。**",
        "- 22 条读到中文具体单册页（三民/绘本网/魔法童书城/启发官方/苏宁）；`a2-4753975` 只有 Open Library 中文版编目。",
        "- 全文存档：`data/review/final_evidence/reopened/group2/`（git ignore）；JSON 机器报告列全 23 条及证据文件。",
        "",
        "## 主要问题",
        "",
    ]
    issues = [
        "**一起玩**：三民同 ISBN 页记 **平装、2018/08/01**，现记录写「2018-02 精装」。处置：装帧两源一致（三民平裝 + AbeBooks Softcover），改平装；月份两说，只保留年份。",
        "**太阳公公笑哈哈**：三民同 ISBN 页记 **平装**，现记录写精装。处置：单源冲突，按可见字段规则删去装帧断言，页面不再声称精装/平装。",
        "**地球之外有什么？**：三民记 **外国文学出版社、平装、2023/02/01**，现记录是「人民文学出版社 / 天天出版社」、精装、出版年 **0**。处置：补 2023-02；装帧单源冲突删断言；出版社不动，待版权页。",
        "**世界从哪里来？**：同一套书另一册，三民记 **外国文学出版社、2023/02/01**，现记录出版社不同、出版年 **0**。处置：补 2023-02，装帧（精装）与三民一致保留；出版社不动，待版权页。",
        "**谁哭了？／小鸡鸡的故事**：两页都把译者写成机构**蒲蒲兰**，现记录一条留空、一条缺；建议统一写「蒲蒲兰（机构）」。",
        "**小熊总有好办法**：三民同 ISBN 2023-11 明确标**二版**，说明现记录 2015-05 是一版，不是同版重印。",
        "**疯狂星期二**：启发官方页无出版年月；OL 同 ISBN 记 2014-09，与现记录 2009 冲突，按编目/印次差异处理，不改年。",
        "**小猫头鹰奥奇／天空100层／我们的身体／小兔子学花钱／大卫，不可以**：三民给出的日期都晚于现记录年份，属同 ISBN 现售/印次线索，不改首版年。",
        "**折耳兔奇奇**：三民与苏宁只给到题名、陕西人民出版社、平装、ISBN；作者、译者、2016-04 仍无页面支持。",
        "**打开伞／我们的太空／我有一个想法／100层的房子**：页数（36/40/88/40）与月份可补，责任者分工仍待版权页。",
    ]
    lines += [f"{n}. {text}" for n, text in enumerate(issues, 1)]
    lines += [
        "",
        "## 方法与边界",
        "",
        "实际打开页面，不用搜索摘要替代正文。同一 ISBN 的不同日期只记为印次/编目线索；没有版权页不改首版年，也不把书店装帧字段当作最终结论——本组三条装帧冲突就是这样标出来的。年龄全部是项目编辑区间。",
        "",
        "## 逐条索引",
        "",
        "| id | 题名 | status | 主要证据/未定点 |",
        "|---|---|---|---|",
    ]
    for record in RECORDS:
        evidence = record["evidence"].replace("|", "／")
        lines.append(f"| {record['id']} | {record['title']} | {record['status']} | {evidence} |")
    lines += [
        "",
        "逐条实际 URL、修改字典与全文文件索引见同名 JSON；全文不进入本报告。",
        "",
    ]
    (R / "external_audit_group2.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(payload["status_counts"], ensure_ascii=False))


if __name__ == "__main__":
    main()
