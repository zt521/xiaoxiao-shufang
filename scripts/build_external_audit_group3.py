#!/usr/bin/env python3
"""Build data/review/external_audit_group3.json + .md from the group-3 evidence set.

Research artifact only: this script never touches data/books.json.

Evidence rules for this group:
  * Only pages whose manifest flag isbn_in_body == true count as the same-ISBN page.
    The group-3 manifest carries two false hits (sanmin 015588991 / 015937064) on every
    record; those are other books and are excluded here.
  * a2-1436584 has no isbn_in_body == true sanmin page; it is covered by a same-ISBN
    specialist bookstore page (ato-shoten) plus an Open Library catalogue record.
  * Search snippets are never used as fact; every claim below was read out of the
    archived page text under data/review/final_evidence/reopened/group3/.
  * Visible fields (edition / summary / why_read / reading_tip) lose an assertion when
    the evidence contradicts it or does not support it. No "待核" is written into them;
    uncertainty goes to notes.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "data" / "review"
TODAY = "2026-12-04"
E = "data/review/final_evidence/reopened/group3"

SANMIN = "https://www.sanmin.com.tw/product/index/"
QIFA = "https://m.7jia8.com/book/"

RECORDS = [
    {
        "id": "a2-10809718",
        "title": "我爱幼儿园",
        "status": "conflict",
        "checked_fields": ["title", "author", "translator", "publisher", "published_year", "isbn", "edition装帧", "summary"],
        "field_notes": {
            "title": "三民 我愛幼兒園（簡體書）；缺书网 我爱幼儿园，一致。",
            "author": "三民 (法)塞爾日‧布洛克；缺书网 [法]塞尔日·布洛克 著，一致。",
            "translator": "缺书网记「张艳 译」；三民未列译者。原字段保留，来源已可支持。",
            "publisher": "三民与缺书网均记北京科学技术出版社。",
            "published_year": "缺书网记 2012.8；三民同 ISBN 记 2014/03/01，属同 ISBN 两个日期，不改 2012。",
            "isbn": "三民与缺书网均为 9787530459324。",
            "edition装帧": "三民记精装，与库内一致；「小贝壳绘本馆」本轮两页均未列。",
            "summary": "原摘要把全书写成「入园一天按顺序讲清楚」，页面简介是开学第一天的抗拒加上后来爱上幼儿园，不是一天流程。",
        },
        "actual_source_urls": [SANMIN + "003074226", "http://www.queshu.com/book/13647772/"],
        "evidence": "三民同 ISBN 页 HTTP200：我愛幼兒園（簡體書），北京科學技術出版社，(法)塞爾日‧布洛克，出版日 2014/03/01，精裝，ISBN13 9787530459324。缺书网同 ISBN 页 HTTP200：出版 2012.8，48 页，定价 32.80，[法]塞尔日·布洛克 著、张艳 译，ISBN-13 9787530459324。",
        "recommended_changes": {
            "summary": "莱昂入园第一天不肯起床，觉得幼儿园「真是恐怖」，还担心自己会被卖掉；后来他爱上了幼儿园，因为有老师和朋友，也学会运动、分享和照顾自己。",
            "why_read": "它不承诺「幼儿园一定好玩」，而是把第一天的害怕、别扭和后来的喜欢都画出来。孩子能在莱昂身上认出自己，家长也能借故事说出分离这件事。",
            "notes": "三民同 ISBN 页确认题名、作者、北京科学技术出版社、精装与 ISBN，其出版日 2014/03/01 与缺书网 2012.8 属同 ISBN 两个日期，未读版权页不改 2012。译者张艳由缺书网确认。原摘要写「入园一天按顺序讲清楚、吃饭睡觉等放学」，与两页简介不符，已按简介改写。丛书名「小贝壳绘本馆」本轮无页面支持，保留待版权页。年龄为项目编辑判断。",
            "source_urls": [SANMIN + "003074226", "http://www.queshu.com/book/13647772/"],
        },
        "unresolved_fields": ["丛书名小贝壳绘本馆", "页数", "中文版权页"],
        "edition_coverage": "中文具体单册（书店书目+书目数据库）",
        "files": ["9787530459324_2.txt", "nursery_queshu.txt"],
    },
    {
        "id": "a2-21318865",
        "title": "独一无二的你",
        "status": "conflict",
        "checked_fields": ["title", "author", "publisher", "published_year", "isbn", "edition装帧", "summary"],
        "field_notes": {
            "title": "三民 獨一無二的你（簡體書），一致。",
            "author": "三民作者栏 (美)克蘭茲，名人推荐写「作者琳達·克蘭茲」，一致。",
            "publisher": "三民记北京科学技术出版社，一致。",
            "published_year": "三民 2013/02/01，与库内 2013 一致。",
            "isbn": "三民 9787530463628，一致。",
            "edition装帧": "三民记「平裝」，库内写「精装」，单源冲突。",
            "summary": "三民简介是小鱼丹尼独自出发前，父母分享「坚持自己也与人相处好」的智慧；原摘要的「保持好奇、善待朋友」和画面描述无页面支持。",
        },
        "actual_source_urls": [SANMIN + "003629666"],
        "evidence": "三民同 ISBN 页 HTTP200：獨一無二的你（簡體書），北京科學技術出版社，作者 (美)克蘭茲，出版日 2013/02/01，裝訂 平裝，ISBN13 9787530463628。名人推薦：作者琳達·克蘭茲為世界閱讀協會兒童的選擇大獎獲獎作家。商品簡介：小魚丹尼獨自出發探索世界之前，爸爸媽媽把如何在堅持自己的同時與人相處好的智慧分享給他。",
        "recommended_changes": {
            "edition": "2013；100层童书馆；单册",
            "summary": "小鱼丹尼要独自出发去探索世界，出发前爸爸妈妈把「坚持自己、也与人相处好」的智慧说给他听。丹尼明白自己是独一无二的，带着这些话出发了。",
            "notes": "三民同 ISBN 页确认题名、琳达·克兰兹、北京科学技术出版社、2013/02/01 与 ISBN；该页记装订为平装，与库内「精装」单源冲突，按可见字段规则删去装帧断言。译者薛亚男与丛书名「100层童书馆」本轮页面未列，保留待版权页。原摘要的「保持好奇、善待朋友」与「彩色鱼群、海底场景」无页面支持，已按简介改写。年龄为项目编辑判断。",
            "source_urls": [SANMIN + "003629666"],
        },
        "unresolved_fields": ["装帧精装/平装", "translator 本版署名", "丛书名100层童书馆"],
        "edition_coverage": "中文具体单册（书店书目）",
        "files": ["9787530463628_2.txt"],
    },
    {
        "id": "a2-34782065",
        "title": "世界上最棒的礼物",
        "status": "conflict",
        "checked_fields": ["title", "author", "publisher", "published_year", "isbn", "edition装帧页数", "summary"],
        "field_notes": {
            "title": "三民 世界上最棒的禮物（簡體書）；启发官方同名，一致。",
            "author": "三民与启发官方均为赖马，文图同人。",
            "publisher": "三民 北京聯合出版有限責任公司；官方 北京联合出版公司，一致。",
            "published_year": "三民 2019/06/01；官方作者自述落款 2019.6.9，年份一致。",
            "isbn": "三民 9787559633507；官方 978-7-5596-3350-7，一致。",
            "edition装帧页数": "三民记精裝／30 頁、版次 1 版；官方记精装。",
            "summary": "官方内容介绍与作者自述的主题是「孩子，是世界上最棒的礼物」，不是「心意比包装更重要」。",
        },
        "actual_source_urls": [SANMIN + "007326804", QIFA + "856.html"],
        "evidence": "三民同 ISBN 页 HTTP200：世界上最棒的禮物（簡體書），北京聯合出版有限責任公司，賴馬，出版日 2019/06/01，裝訂／頁數 精裝／30頁，版次 1 版，ISBN13 9787559633507。启发官方同 ISBN 页 HTTP200：ISBN 978-7-5596-3350-7，北京联合出版公司，精装，2–6 岁；作者的话「孩子，是世界上最棒的礼物」；每个场景相遇的动物合计 10 只，跨页里藏着数字 1 到 10。",
        "recommended_changes": {
            "edition": "2019-06 精装；启发精选华语原创优秀绘本；30页；单册",
            "summary": "天使镇有件开心的大事，动物朋友们带着各式各样的礼物去祝贺：1 只长颈鹿遇上 9 只乌龟，2 只河马遇上 8 只蜥蜴，每个场景凑起来都是 10 只，画面里还藏着数字。",
            "notes": "三民与启发官方同 ISBN 互证题名、赖马文图、北京联合出版公司、2019-06、精装 30 页与 ISBN；页数取三民。原摘要写「读到最后才明白心意比包装更重要」，与官方内容介绍和作者自述的「孩子，是世界上最棒的礼物」不符，已改写为可点数、找数字的内容。年龄为项目编辑判断（官方标 2–6 岁）。",
            "source_urls": [SANMIN + "007326804", QIFA + "856.html"],
        },
        "unresolved_fields": ["丛书名启发精选华语原创优秀绘本（两页均未列）", "中文版权页"],
        "edition_coverage": "中文具体单册（书店书目+出版社官网）",
        "files": ["9787559633507_2.txt", "gift_official.txt"],
    },
    {
        "id": "a2-35611276",
        "title": "谁咬了我的大饼",
        "status": "conflict",
        "checked_fields": ["title", "author", "publisher", "published_year", "isbn", "edition装帧", "summary"],
        "field_notes": {
            "title": "三民 誰咬了我的大餅精裝（簡體書）；城邦 誰咬了我的大餅，一致。",
            "author": "三民 徐志江；城邦 徐志江 文/圖，一致。",
            "publisher": "三民记江苏少年儿童出版社，库内记江苏凤凰少年儿童出版社（同社新旧称），不改。",
            "published_year": "两页均 2021-09，与库内 2021-09 一致。",
            "isbn": "两页均 9787558424748，一致。",
            "edition装帧": "三民与城邦均记精装、一版，与库内一致。",
            "summary": "城邦简介是每只动物各在大饼上咬一口、比对齿痕；原摘要写「大家张嘴一比」，动作不准确。",
        },
        "actual_source_urls": [SANMIN + "010213831", "https://www.cite.com.my/product_info.php?products_id=1210891"],
        "evidence": "三民同 ISBN 页 HTTP200：誰咬了我的大餅精裝（簡體書），江蘇少年兒童出版社，徐志江，出版日 2021/09/01，精裝，版次 一版，ISBN13 9787558424748。城邦阅读花园同 ISBN 页 HTTP200：裝訂 精裝、全彩印刷，出版日期 2021-09-01，作者 徐志江 文/圖；內容簡介：小豬做了一個大餅，睡著時被咬了一口，他讓小鳥、小兔、狐狸、鱷魚、河馬都在大餅上咬一口，檢查齒痕，結果都不是他們。",
        "recommended_changes": {
            "summary": "小猪做好一张大饼，睡着时被咬了一口。为了找出是谁，它请小鸟、小兔、狐狸、鳄鱼和河马各在大饼上咬一口，再比对留下的齿痕。齿痕都对不上，到底是谁咬的？",
            "why_read": "重复的询问和比对让孩子主动观察齿痕形状，也练习排除和推理。适合读完后回头再翻一遍，看看线索在哪。",
            "reading_tip": "读到每种动物时先让孩子看齿痕，再猜是不是它；最后翻回第一页，把所有齿痕再对比一遍。",
            "notes": "三民与城邦同 ISBN 互证题名、徐志江文图、2021-09、精装、一版与 ISBN。三民出版社栏写「江苏少年儿童出版社」，库内为「江苏凤凰少年儿童出版社」，属同一社的新旧称，未取得版权页不改。原摘要写「大家张嘴一比，牙印都不一样」，实际是每只动物各咬一口再比对齿痕，已改；结局两页都只留问句，摘要不写答案。丛书名「东方娃娃」本轮页面未列。年龄为项目编辑判断。",
            "source_urls": [SANMIN + "010213831", "https://www.cite.com.my/product_info.php?products_id=1210891"],
        },
        "unresolved_fields": ["出版社法定全称（江苏少年儿童 vs 江苏凤凰少年儿童）", "丛书名东方娃娃", "页数"],
        "edition_coverage": "中文具体单册（书店书目+书店书目）",
        "files": ["9787558424748_2.txt", "pie_cite_extra.txt"],
    },
    {
        "id": "a2-25767901",
        "title": "100层的巴士",
        "status": "conflict",
        "checked_fields": ["title", "author", "publisher", "published_year", "isbn", "edition装帧", "summary"],
        "field_notes": {
            "title": "三民 100層的巴士（簡體書），一致。",
            "author": "三民 (英)史密斯，作者简介 麥克·史密斯，一致。",
            "publisher": "三民 二十一世紀出版社，一致。",
            "published_year": "三民 2014/01/01，与库内 2014-01 一致；作者简介的 2013 是英国麦克米伦原版年。",
            "isbn": "三民 9787539192673，一致。",
            "edition装帧": "三民记精装、版次 1，与库内一致。",
            "summary": "三民简介只说「每一层都不一样」，没有「每十层一个功能区」的结构。",
        },
        "actual_source_urls": [SANMIN + "004324292"],
        "evidence": "三民同 ISBN 页 HTTP200：100層的巴士（簡體書），二十一世紀出版社，作者 (英)史密斯，出版日 2014/01/01，精裝，版次 1，ISBN13 9787539192673。商品簡介：司機駛向一條從未去過的小路，巴士從一個城鎮開到另一個城鎮、漂洋過海，新乘客把巴士搭建得越來越高，半年後巴士走不動了；內附超大拉頁，百層巴士每一層都不一樣。作者簡介：麥克·史密斯，2013 年由英國麥克米倫出版原版。",
        "recommended_changes": {
            "summary": "巴士司机每天走同一条路，这天他拐进一条从没走过的小路。巴士一路开过城镇、漂洋过海，新上车的乘客把车一层层往上搭，越搭越高。半年后巴士走不动了，旅程却没有结束。",
            "notes": "三民同 ISBN 页确认题名、麦克·史密斯、二十一世纪出版社、2014-01、精装、版次 1 与 ISBN；简介原文是「每一层都不一样」，没有「每十层一个功能区」，原摘要据此改写。2013 为英国麦克米伦原版年，不是中文版年。译者孙慧阳与丛书名「麦克米伦世纪童书」本轮页面未列，保留待版权页。年龄为项目编辑判断。",
            "source_urls": [SANMIN + "004324292"],
        },
        "unresolved_fields": ["translator 本版署名", "丛书名麦克米伦世纪童书", "页数"],
        "edition_coverage": "中文具体单册（书店书目）",
        "files": ["9787539192673_2.txt"],
    },
    {
        "id": "a2-4874114",
        "title": "七彩下雨天",
        "status": "partial",
        "checked_fields": ["title", "author", "illustrator", "translator", "publisher", "published_year", "isbn", "edition装帧页数"],
        "field_notes": {
            "title": "三民 七彩下雨天（簡體書），一致。",
            "author": "三民作者栏 金靜華; 姜香英，作者简介说明两人经历，一致。",
            "illustrator": "三民作者简介：姜香英毕业自插画专业、「由她作画的作品有……」，支持其为画者。",
            "translator": "三民记译者 蒲蒲蘭，机构/品牌，库内「蒲蒲兰」一致。",
            "publisher": "三民 二十一世紀出版社，一致。",
            "published_year": "三民 2020/05/01，与库内 2010-05 为同 ISBN 两个日期。",
            "isbn": "三民 9787539156941，一致。",
            "edition装帧页数": "三民记精裝／25 頁、版次 一版、系列名 蒲蒲蘭繪本館，装帧与库内一致，页数可补。",
        },
        "actual_source_urls": [SANMIN + "001294207"],
        "evidence": "三民同 ISBN 页 HTTP200：七彩下雨天（簡體書），系列名 蒲蒲蘭繪本館，二十一世紀出版社，作者 金靜華; 姜香英，譯者 蒲蒲蘭，出版日 2020/05/01，裝訂／頁數 精裝／25頁，版次 一版，ISBN13 9787539156941。導讀：紅、橙、黃、綠各色的雨，有顏色、有形狀、有味道、有氣息。",
        "recommended_changes": {
            "edition": "2010-05 精装；蒲蒲兰绘本馆；25页；单册",
            "notes": "三民同 ISBN 页确认题名、金静华与姜香英（姜为画者）、蒲蒲兰译、二十一世纪出版社、精装 25 页、一版与 ISBN；其出版日 2020/05/01 与库内 2010-05 为同 ISBN 两个日期，未读版权页不改年份，只记为印次线索。原摘要与导读一致，未改。年龄为项目编辑判断。",
            "source_urls": [SANMIN + "001294207"],
        },
        "unresolved_fields": ["2010-05 与 2020-05 的印次关系", "中文版权页"],
        "edition_coverage": "中文具体单册（书店书目）",
        "files": ["9787539156941_2.txt"],
    },
    {
        "id": "a2-30258477",
        "title": "你为什么不开花",
        "status": "conflict",
        "checked_fields": ["title", "author", "publisher", "published_year", "isbn", "edition装帧页数", "summary"],
        "field_notes": {
            "title": "三民 中信童書世界精選繪本：你為什麼不開花（簡體書），一致。",
            "author": "三民 (捷克)卡塔琳娜‧瑪卡諾娃，作者简介 著/绘，一致。",
            "publisher": "三民 中信出版社，一致。",
            "published_year": "三民 2018/05/23，与库内 2018-04 月份不同、年份一致。",
            "isbn": "三民 9787508682761，一致。",
            "edition装帧页数": "三民记精裝／32 頁，装帧一致，页数可补。",
            "summary": "三民简介是小熊在花园里「看到一棵奇怪的植物」，不是「种下一颗种子」。",
        },
        "actual_source_urls": [SANMIN + "006805709"],
        "evidence": "三民同 ISBN 页 HTTP200：中信童書世界精選繪本：你為什麼不開花（簡體書），中信出版社，作者 (捷克)卡塔琳娜‧瑪卡諾娃，出版日 2018/05/23，裝訂／頁數 精裝／32頁，ISBN13 9787508682761。商品簡介：小熊在他的花園裡看到了一棵奇怪的植物，每天為它澆水、太曬時撐傘、早晨問好、夜晚道晚安，它總是不開花；他不知道地底下有什麼神奇的事情正在發生。",
        "recommended_changes": {
            "edition": "2018 精装；单册；32页",
            "summary": "小熊在花园里发现一棵奇怪的植物，每天浇水、撑伞、问好，晚上还不忘道晚安，可它总是不开花。小熊不知道，地底下正发生着神奇的事。",
            "notes": "三民同 ISBN 页确认题名、卡塔琳娜·玛卡诺娃著绘、中信出版社、精装 32 页与 ISBN；其出版日 2018/05/23 与库内 2018-04 月份不同，无第三源，按规则只保留年份。原摘要写「小熊种下一颗种子」，与简介的「发现一棵植物」不符，已改。译者郭超本轮页面未列，保留待版权页。年龄为项目编辑判断。",
            "source_urls": [SANMIN + "006805709"],
        },
        "unresolved_fields": ["translator 本版署名", "出版月份（04 与 05/23）"],
        "edition_coverage": "中文具体单册（书店书目）",
        "files": ["9787508682761_2.txt"],
    },
    {
        "id": "a2-24847432",
        "title": "出门之前",
        "status": "conflict",
        "checked_fields": ["title", "author", "illustrator", "publisher", "published_year", "isbn", "edition装帧页数", "summary"],
        "field_notes": {
            "title": "三民 出門之前（簡體書），一致。",
            "author": "三民 (日)筒井賴子，一致。",
            "illustrator": "三民作者简介「配上繪者林明子溫暖的色彩」，支持绘者。",
            "publisher": "三民 新星出版社，一致。",
            "published_year": "三民 2013/09/01，与库内 2013-09 一致。",
            "isbn": "三民 9787513312844，一致。",
            "edition装帧页数": "三民记精裝／23 頁、版次 一版，装帧一致，页数可补。",
            "summary": "三民简介是綾子帮忙装饭盒、拉提包越帮越忙；原摘要的「穿鞋、找东西、看蚂蚁」不在页面里。",
        },
        "actual_source_urls": [SANMIN + "004015924"],
        "evidence": "三民同 ISBN 页 HTTP200：出門之前（簡體書），新星出版社，作者 (日)筒井賴子，出版日 2013/09/01，裝訂／頁數 精裝／23頁，版次 一版，ISBN13 9787513312844。商品簡介：星期天的早晨，綾子早早起床，今天要和爸爸媽媽一起去郊外野餐；她一會兒幫忙裝飯盒，一會兒幫忙拉提包，結果越幫越忙，爸爸媽媽一邊說「哎呀呀」一邊耐心收拾殘局。",
        "recommended_changes": {
            "edition": "2013-09 精装；林明子经典绘本；23页；单册",
            "summary": "星期天，绫子要和爸爸妈妈去郊外野餐。她帮忙装饭盒、拉提包，结果越帮越忙；爸爸妈妈一边说「哎呀呀」，一边耐心收拾，一家人还是出门了。",
            "why_read": "它把「孩子想帮忙却越帮越忙」画得温柔又好笑。孩子能认出自己的热心，家长也能看到收拾残局不必变成责备。",
            "reading_tip": "读之前先问孩子出门前能帮什么忙；读完后真的让他负责一件，家长只提醒、不接手。",
            "notes": "三民同 ISBN 页确认题名、筒井赖子文、林明子图、新星出版社、2013-09、精装 23 页、一版与 ISBN。原摘要写「穿鞋、找东西、看蚂蚁」，与页面简介的「帮装饭盒、拉提包越帮越忙」不符，已改。译者季颖与丛书名「林明子经典绘本」本轮页面未列，保留待版权页。年龄为项目编辑判断。",
            "source_urls": [SANMIN + "004015924"],
        },
        "unresolved_fields": ["translator 本版署名", "丛书名林明子经典绘本"],
        "edition_coverage": "中文具体单册（书店书目）",
        "files": ["9787513312844_2.txt"],
    },
    {
        "id": "a2-27157143",
        "title": "勇敢小火车：卡尔的特别任务",
        "status": "conflict",
        "checked_fields": ["title", "author", "publisher", "published_year", "isbn", "edition装帧", "summary"],
        "field_notes": {
            "title": "三民 勇敢小火車：卡爾的特別任務（簡體書），一致。",
            "author": "三民 賴馬，一致。",
            "publisher": "三民社内栏记河北麥田圖書公司，库内记河北教育出版社；未读版权页不改。",
            "published_year": "三民 2017/03/01，与库内 2017-03 一致。",
            "isbn": "三民 9787554535134，一致；启发官方现售页已换新 ISBN 9787559673367。",
            "edition装帧": "三民记精装，与库内一致。",
            "summary": "三民简介是温蒂接到送勇气礼物的任务后出故障、卡尔自告奋勇代替妈妈；原摘要写成「卡尔接到任务」。",
        },
        "actual_source_urls": [SANMIN + "006315247", QIFA + "604.html"],
        "evidence": "三民同 ISBN 页 HTTP200：勇敢小火車：卡爾的特別任務（簡體書），河北麥田圖書公司，作者 賴馬，出版日 2017/03/01，裝訂 精裝，ISBN13 9787554535134。商品簡介：聖誕老公公要給特別勇敢的小朋友寄「勇氣禮物」，不巧貨運火車溫蒂出故障了，從沒出過遠門的小火車卡爾自告奮勇代替媽媽出任務。启发官方同书名页 HTTP200（m.7jia8.com/book/604.html）：現售版 ISBN 978-7-5596-7336-7、北京联合出版公司、精装，内容介绍与三民一致。",
        "recommended_changes": {
            "summary": "圣诞老人要给特别勇敢的小朋友寄「勇气礼物」，负责送货的火车温蒂却出了故障。从没出过远门的小火车卡尔自告奋勇，代替妈妈把礼物送到。",
            "notes": "三民同 ISBN 页确认题名、赖马、2017-03、精装与 ISBN，商品简介说明是温蒂接任务、卡尔代妈妈出发。启发官方现售页已换新 ISBN 9787559673367、北京联合出版公司，只能作作品层补充，不能覆盖 2017 年旧版。原摘要写「卡尔接到一项特别任务、会停下来想办法」，与简介不符，已改。出版社栏三民记「河北麦田图书公司」、库内记「河北教育出版社」，未读版权页不改。年龄为项目编辑判断。",
            "source_urls": [SANMIN + "006315247", QIFA + "604.html"],
        },
        "unresolved_fields": ["出版社（河北教育出版社 vs 河北麦田）", "丛书名", "页数"],
        "edition_coverage": "中文具体单册（书店书目+出版社官网新版本）",
        "files": ["9787554535134_2.txt", "train_mobile.txt"],
    },
    {
        "id": "a2-26816453",
        "title": "千变万化的手",
        "status": "conflict",
        "checked_fields": ["title", "author", "illustrator", "translator", "publisher", "published_year", "isbn", "edition装帧页数", "summary"],
        "field_notes": {
            "title": "三民 千變萬化的手（簡體書），一致。",
            "author": "三民 (日)喜多村惠，一致。",
            "illustrator": "三民作者简介「著繪者：喜多村惠」，支持文图同人。",
            "translator": "三民记译者 柳漾，一致。",
            "publisher": "三民 廣西師範大學出版社，一致。",
            "published_year": "三民 2022/02/01，与库内 2016-05 为同 ISBN 两个日期。",
            "isbn": "三民 9787549582174，一致。",
            "edition装帧页数": "三民记精裝／32 頁、版次 一版、系列名 魔法象·圖畫書王國，装帧与库内一致，页数可补。",
            "summary": "三民简介列的是推、拉、挠痒痒、摸、画画、走路、指方向、再见、击掌；原摘要的「变成动物、工具」不在页面里。",
        },
        "actual_source_urls": [SANMIN + "006069537"],
        "evidence": "三民同 ISBN 页 HTTP200：千變萬化的手（簡體書），系列名 魔法象·圖畫書王國，替代書名 My Hand，廣西師範大學出版社，作者 (日)喜多村惠，譯者 柳漾，出版日 2022/02/01，裝訂／頁數 精裝／32頁，版次 一版，ISBN13 9787549582174。商品簡介：手能推、能拉、能撓癢癢、能摸，能畫畫、能走路、能指方向說再見，還能擊掌。",
        "recommended_changes": {
            "edition": "2016-05 精装；魔法象·图画书王国；32页；单册",
            "summary": "每个人都有一双手。这本书一页页展示手能做什么：推、拉、挠痒痒、摸，还能画画、走路、指方向说再见，也可以击掌。",
            "notes": "三民同 ISBN 页确认题名、喜多村惠著绘、柳漾译、广西师范大学出版社、精装 32 页、一版与 ISBN；其出版日 2022/02/01 与库内 2016-05 为同 ISBN 两个日期，未读版权页不改年份。原摘要写手「变成动物、工具和游戏伙伴」，页面简介只列具体动作，已改。年龄为项目编辑判断。",
            "source_urls": [SANMIN + "006069537"],
        },
        "unresolved_fields": ["2016-05 与 2022-02 的印次关系", "中文版权页"],
        "edition_coverage": "中文具体单册（书店书目）",
        "files": ["9787549582174_2.txt"],
    },
    {
        "id": "a2-5257488",
        "title": "古纳什小兔",
        "status": "partial",
        "checked_fields": ["title", "author", "illustrator", "translator", "publisher", "published_year", "isbn", "edition装帧", "reading_tip"],
        "field_notes": {
            "title": "三民 古納什小兔（簡體書），一致。",
            "author": "三民 (美)威廉斯，作者简介确认莫·威廉斯。",
            "illustrator": "三民作者简介「插圖作者：（美國）莫·威廉斯」；Disney 原版页 Illustrated By Mo Willems，一致。",
            "translator": "三民作者简介「譯者：阿甲」，一致。",
            "publisher": "三民 南海出版公司(南海出版社)，一致。",
            "published_year": "三民 2010/10/01，与库内 2010-10 一致。",
            "isbn": "三民 9787544246644，一致。",
            "edition装帧": "三民记精装、版次 1，与库内一致。",
            "reading_tip": "共读动作预设「爸爸最终明白了她」；本轮页面没有谁先理解丢兔的证据。",
        },
        "actual_source_urls": [SANMIN + "001397022", "https://books.disney.com/book/knuffle-bunny-a-cautionary-tale/"],
        "evidence": "三民同 ISBN 页 HTTP200：美國凱迪克大獎作品：古納什小兔（簡體書），南海出版公司(南海出版社)，作者 (美)威廉斯，出版日 2010/10/01，精裝，版次 1，ISBN13 9787544246644；作者簡介：譯者 阿甲，插圖作者 莫·威廉斯。Disney 原版页 HTTP200：Trixie、Daddy 和古納什小兔去街角自助洗衣店，Trixie 發現心愛的玩偶被落下，故事講「爸爸主事時事情如何亂套」。",
        "recommended_changes": {
            "reading_tip": "读之前让孩子记住玩偶的样子；读到洗衣店时回头找一找，最后问「翠西想告诉爸爸什么？大人可以怎么理解她？」",
            "notes": "三民同 ISBN 页确认题名、莫·威廉斯文图、阿甲译、南海出版公司、2010-10、精装、版次 1 与 ISBN；Disney 原版页确认故事为洗衣店丢玩偶、爸爸主事时乱套。原共读动作预设「爸爸最终明白了她」，本轮页面没有谁先理解丢兔的证据，改为开放式提问。丛书名「新经典文库·爱心树绘本馆」本轮未核实。年龄为项目编辑判断。",
            "source_urls": [SANMIN + "001397022", "https://books.disney.com/book/knuffle-bunny-a-cautionary-tale/"],
        },
        "unresolved_fields": ["丛书名新经典文库·爱心树绘本馆", "页数", "中文版权页"],
        "edition_coverage": "中文具体单册（书店书目+原版出版社页）",
        "files": ["9787544246644_2.txt", "knuffle_original.txt"],
    },
    {
        "id": "a2-3040952",
        "title": "团圆",
        "status": "partial",
        "checked_fields": ["title", "author", "illustrator", "publisher", "published_year", "isbn", "edition装帧页数", "summary"],
        "field_notes": {
            "title": "三民 團圓（簡體書），一致。",
            "author": "三民 余麗瓊；文轩 余丽琼 文，一致。",
            "illustrator": "文轩记「朱成梁 绘」，支持绘者。",
            "publisher": "三民与文轩均记明天出版社。",
            "published_year": "三民 2008/01/01、文轩 2008 年 04 月，与库内 2008-02 三说，年份一致。",
            "isbn": "三民与文轩均 9787533255879。",
            "edition装帧页数": "三民记精裝／48 頁、系列名 信誼原創圖畫書系列，装帧一致，页数可补。",
            "summary": "两页简介（含作者的话）只有过年赶回家、硬币与再次守望，没有「包汤圆、看舞龙」。",
        },
        "actual_source_urls": [SANMIN + "001155145", "https://wenxuanbookstore.com/products/9787533255879"],
        "evidence": "三民同 ISBN 页 HTTP200：團圓（簡體書），系列名 信誼原創圖畫書系列，替代書名 A NEW YEAR'S REUNION，明天出版社，作者 余麗瓊，出版日 2008/01/01，裝訂／頁數 精裝／48頁，ISBN13 9787533255879。文轩书苑同 ISBN 页 HTTP200：作者 余丽琼 文、朱成梁 绘，出版社 明天出版社，出版时间 2008 年 04 月。作者的話：父親因蓋房子常出差，故事中趕回家團圓的「爸爸」……故事裡的「我」有了一枚硬幣……「爸爸」離去後再次的守望。",
        "recommended_changes": {
            "edition": "2008 精装；信谊原创图画书系列；48页；单册",
            "summary": "在外地工作的爸爸赶回家过年，女儿起初有些生疏，一家人重新亲近起来。爸爸留下一枚硬币，也留下又一次分别之后的守望。",
            "why_read": "它把过年回家放进一个家庭的具体动作里，不只讲热闹，也讲分离和想念。适合在团聚或分别前共读。",
            "notes": "三民与文轩同 ISBN 互证题名、余丽琼文、朱成梁绘、明天出版社、精装与 ISBN；两页出版月份分别记 2008/01 与 2008/04，与库内 2008-02 三说，按规则只保留年份。原摘要写「一起包汤圆、看舞龙」，本轮页面（含作者的话）没有这两项，已删去，只保留页面支持的过年回家、硬币与再次守望。年龄为项目编辑判断（文轩标 5–8 岁）。",
            "source_urls": [SANMIN + "001155145", "https://wenxuanbookstore.com/products/9787533255879"],
        },
        "unresolved_fields": ["出版月份（01 / 02 / 04 三说）", "包汤圆、舞龙等情节是否在正文", "中文版权页"],
        "edition_coverage": "中文具体单册（书店书目+书店书目）",
        "files": ["9787533255879_2.txt", "reunion_wenxuan.txt"],
    },
    {
        "id": "a2-10527092",
        "title": "大脚丫游巴黎",
        "status": "conflict",
        "checked_fields": ["title", "author", "illustrator", "translator", "publisher", "published_year", "isbn", "edition装帧", "summary"],
        "field_notes": {
            "title": "三民 大腳丫遊巴黎（簡體書），一致。",
            "author": "三民 (美)埃米‧揚，一致。",
            "illustrator": "启发官方索引页「文/图 埃米·扬」，一致。",
            "translator": "三民作者简介「譯者：柯倩華」，一致。",
            "publisher": "三民社内栏记河北麥田圖書公司，但同页名人推荐明写「由河北教育出版社出版」，库内出版社可证。",
            "published_year": "三民 2012/06/01，与库内 2012-06 一致。",
            "isbn": "三民 9787543489950，一致。",
            "edition装帧": "三民记精装、版次 1，与库内一致。",
            "summary": "三民简介只有「鞋子被运到帕果帕果、脚太大没有合脚鞋」；原摘要的「行李」「大街小巷寻找」「遇到愿意帮忙的人」无页面支持。",
        },
        "actual_source_urls": [SANMIN + "003078457", "https://www.7jia8.com/books/index.html?keyword=%E5%A4%A7%E8%84%9A%E4%B8%AB%E6%B8%B8%E5%B7%B4%E9%BB%8E"],
        "evidence": "三民同 ISBN 页 HTTP200：大腳丫遊巴黎（簡體書），系列名 啟發精選美國凱迪克大獎繪本，社內出版社欄 河北麥田圖書公司，出版日 2012/06/01，精裝，版次 1，ISBN13 9787543489950；作者簡介 譯者 柯倩華；名人推薦「《大腳丫游巴黎》由河北教育出版社出版」；商品簡介：琳達要與巴黎最好的舞團合作演出，鞋子被運到帕果帕果，由於腳非常大沒有適合的鞋。启发官方索引页 HTTP200：「大脚丫游巴黎」3-8岁，文/图 埃米·扬。",
        "recommended_changes": {
            "summary": "大脚丫女孩要到巴黎和最好的舞团合作演出，鞋子却被运到帕果帕果。她的脚太大，找不到合脚的舞鞋，只能想办法解决这场意外。",
            "reading_tip": "读到鞋子被运走时，让孩子先说一个办法；读完后一起想：如果明天要上台，鞋却不合脚，可以怎么办。",
            "why_read": "故事把「计划被打乱」摊成一场具体的意外：演出在即，鞋却没到。孩子可以跟着想「接下来怎么办」，也能聊遇到麻烦时先做什么。",
            "notes": "三民同 ISBN 页确认题名、埃米·扬文图、柯倩华译、2012-06、精装、版次 1 与 ISBN，正文并写明由河北教育出版社出版（社内出版社栏记「河北麦田图书公司」，为出品方），出版社字段据此保留。原摘要写「行李和舞鞋出差错、在大街小巷寻找、遇到愿意帮忙的人」，页面简介只有鞋子被运走、没有合脚鞋，已按简介改写；共读动作里的「画出从旅馆到剧院的路线」同样无页面支持，一并改。年龄为项目编辑判断（官方标 3–8 岁）。",
            "source_urls": [SANMIN + "003078457", "https://www.7jia8.com/books/index.html?keyword=%E5%A4%A7%E8%84%9A%E4%B8%AB%E6%B8%B8%E5%B7%B4%E9%BB%8E"],
        },
        "unresolved_fields": ["页数", "丛书名写法（启发文化 vs 启发精选美国凯迪克大奖绘本）"],
        "edition_coverage": "中文具体单册（书店书目+出版社官网索引）",
        "files": ["9787543489950_2.txt", "belinda_extra.txt"],
    },
    {
        "id": "a2-27160908",
        "title": "如果我是一只香蕉",
        "status": "partial",
        "checked_fields": ["title", "author", "publisher", "published_year", "isbn", "edition装帧", "summary"],
        "field_notes": {
            "title": "三民 如果我是一隻香蕉（簡體書），一致。",
            "author": "三民作者栏并列两位新西兰作者，与库内 author/illustrator 分工不冲突但不支持。",
            "publisher": "三民 浙江少年兒童出版社，一致。",
            "published_year": "三民 2019/06/01 早于库内 2021-08，同 ISBN 两个日期。",
            "isbn": "三民 9787559702012，一致。",
            "edition装帧": "三民记精装、系列名 奇想國童書·世界經典圖畫書浙少繪本館，装帧一致。",
            "summary": "三民简介只到「如果是一只香蕉」「如果是一棵树」，没有「鸟」。",
        },
        "actual_source_urls": [SANMIN + "007370198"],
        "evidence": "三民同 ISBN 页 HTTP200：如果我是一隻香蕉（簡體書），系列名 奇想國童書·世界經典圖畫書浙少繪本館，浙江少年兒童出版社，作者 (新西蘭)亞曆山德拉‧泰利; (新西蘭)基蘭‧林哈特，出版日 2019/06/01，裝訂 精裝，ISBN13 9787559702012。商品簡介：如果我是一隻香蕉，我就是那一隻黃燦燦、胖嘟嘟、結結實實的；如果我是一棵樹，我會十分高興……故事的最後，小男孩總結，最令他滿意的是做自己。",
        "recommended_changes": {
            "summary": "如果自己是一只香蕉，就是那根黄灿灿、胖嘟嘟的；如果自己是一棵树，就算变老也很高兴。小男孩把看到的事物一个个假设过去，最后发现最满意的是做自己。",
            "why_read": "它用一连串「如果」把身边的事物变成假设，句式重复、适合接话，最后落回「做自己最好」，不空讲道理。",
            "notes": "三民同 ISBN 页确认题名、两位新西兰作者、浙江少年儿童出版社、精装与 ISBN；其出版日 2019/06/01 早于库内 2021-08，属同 ISBN 两个日期，未读版权页不改年份，只记为印次线索。原摘要写「香蕉、鸟或别的什么东西」，页面简介只到香蕉与树，已改。文/图分工与译者常立本轮页面未分列，保留待版权页。年龄为项目编辑判断。",
            "source_urls": [SANMIN + "007370198"],
        },
        "unresolved_fields": ["文/图分工", "translator 本版署名", "2019-06 与 2021-08 的印次关系"],
        "edition_coverage": "中文具体单册（书店书目）",
        "files": ["9787559702012_2.txt"],
    },
    {
        "id": "a2-14267763",
        "title": "妈妈发火了",
        "status": "conflict",
        "checked_fields": ["title", "author", "translator", "publisher", "published_year", "isbn", "edition装帧", "summary"],
        "field_notes": {
            "title": "三民 麥田繪本館：媽媽發火了（簡體書），正题名一致。",
            "author": "三民 (韓國) 崔琡僖，一致。",
            "translator": "三民记译者 麥田文化，机构，一致。",
            "publisher": "三民 天津人民美術出版社，一致。",
            "published_year": "三民 2012/08/01，与库内 2012-08 一致。",
            "isbn": "三民 9787530549308，一致。",
            "edition装帧": "三民记「平裝」，库内写「精装」，单源冲突。",
            "summary": "三民简介是小山被神秘力量变没、妈妈翻山越岭寻找、一句真心话带来转变；原摘要的「双方慢慢靠近、修复」不符。",
        },
        "actual_source_urls": [SANMIN + "003512008"],
        "evidence": "三民同 ISBN 页 HTTP200：麥田繪本館：媽媽發火了（簡體書），天津人民美術出版社，作者 (韓國) 崔琡僖，譯者 麥田文化，出版日 2012/08/01，裝訂 平裝，ISBN13 9787530549308。商品簡介：小山開心地吃炸醬麵、認真畫圖、努力玩泡泡，卻又惹媽媽生氣；媽媽發火時一股神祕力量把小山變沒了，媽媽翻山越嶺、跋山涉水尋找，一句真心話產生了重大的轉變。",
        "recommended_changes": {
            "edition": "2012-08；麦田绘本馆；单册",
            "summary": "小山吃炸酱面、画画、玩泡泡，却又惹妈妈生气了。妈妈发火时，一股神秘的力量把小山变没了；妈妈翻山越岭找他，直到一句真心话带来转变。",
            "notes": "三民同 ISBN 页确认题名、崔琡僖、麦田文化（机构）译、天津人民美术出版社、2012-08 与 ISBN；装帧单源记平装，与库内「精装」冲突，按可见字段规则删去断言。原摘要写「故事没有停在责备，而是让双方慢慢靠近、修复」，与简介的「小山被变没、妈妈寻找」不符，已改。丛书名页面作「麦田绘本馆」，库内「韩国崔琡僖作品系列」本轮无支持，改用页面所记。年龄为项目编辑判断。",
            "source_urls": [SANMIN + "003512008"],
        },
        "unresolved_fields": ["装帧精装/平装", "页数", "中文版权页"],
        "edition_coverage": "中文具体单册（书店书目）",
        "files": ["9787530549308_2.txt"],
    },
    {
        "id": "a2-5346688",
        "title": "小仙女艾丽斯",
        "status": "conflict",
        "checked_fields": ["title", "author", "illustrator", "translator", "publisher", "published_year", "isbn", "edition装帧页数", "summary"],
        "field_notes": {
            "title": "三民 小仙女艾麗斯（簡體書）；官方同名，一致。",
            "author": "三民 (美國)大衛‧香農；官方 [美]大卫·香农，一致。",
            "illustrator": "官方「图 : [美] 大卫·香农」，一致。",
            "translator": "三民与官方均记余治莹，一致。",
            "publisher": "官方 河北教育出版社；三民社内栏记河北麥田圖書公司（出品方）。",
            "published_year": "三民 2010/10/01，与库内 2010-10 一致。",
            "isbn": "三民 9787543473713；官方 978-7-5434-7371-3，一致。",
            "edition装帧页数": "三民与官方均记精装，三民并记 40 页、系列名 啟發精選國際大師名作繪本。",
            "summary": "官方内容介绍是变走饼干、变出衣服王冠、指挥树叶、水中画图、隐形、燕麦粥变蛋糕；原摘要的「弄乱房间、爸爸变声、不睡觉」不在其中。",
        },
        "actual_source_urls": [SANMIN + "001397013", QIFA + "151.html"],
        "evidence": "三民同 ISBN 页 HTTP200：小仙女艾麗斯（簡體書），系列名 啟發精選國際大師名作繪本，河北麥田圖書公司，作者 (美國)大衛‧香農，譯者 余治瑩，出版日 2010/10/01，裝訂／頁數 精裝／40頁，ISBN13 9787543473713。启发官方同 ISBN 页 HTTP200（m.7jia8.com/book/151.html）：ISBN 978-7-5434-7371-3，河北教育出版社，精装，译者余治莹，2–6 岁；内容介绍：将爸爸的饼干「变」成她的，之后为公爵大人（爸爸）变出新的衣服和王冠；用魔棍指挥树叶飘落、在水中画出图画；让自己隐形，还能将燕麦粥变成蛋糕。",
        "recommended_changes": {
            "edition": "2010-10 精装；启发精选国际大师名作绘本；40页；单册",
            "summary": "艾丽斯自称小仙女，把爸爸的饼干「变」成自己的，再为爸爸变出新衣服和王冠；她用魔棍指挥树叶落下，在水里画出图画，还能让自己隐形。",
            "why_read": "它把孩子的假装游戏完整地保留下来，不急着纠正。孩子能看到想象和现实可以同时存在。",
            "notes": "三民与启发官方同 ISBN 互证题名、大卫·香农文图、余治莹译、河北教育出版社、2010-10、精装 40 页与 ISBN。原摘要写「把房间弄乱、让爸爸变声、让自己不睡觉」，三处都不在官方或三民的内容介绍里，已按官方内容改写。年龄为项目编辑判断（官方标 2–6 岁）。",
            "source_urls": [SANMIN + "001397013", QIFA + "151.html"],
        },
        "unresolved_fields": ["中文版权页"],
        "edition_coverage": "中文具体单册（书店书目+出版社官网）",
        "files": ["9787543473713_2.txt", "alice_extra.txt"],
    },
    {
        "id": "a2-25882862",
        "title": "小火车头做到了",
        "status": "partial",
        "checked_fields": ["title", "author", "translator", "publisher", "published_year", "isbn", "edition装帧页数", "summary"],
        "field_notes": {
            "title": "三民 小火車頭做到了(全彩)（簡體書），一致。",
            "author": "三民 (美)華提‧派爾普，一致。",
            "translator": "三民记译者 飛思少兒出版中心，机构，一致。",
            "publisher": "三民 電子工業出版社，一致。",
            "published_year": "三民 2019/11/01，与库内 2014-04 为同 ISBN 两个日期。",
            "isbn": "三民 9787121225352，一致。",
            "edition装帧页数": "三民记精裝／48 頁、版次 一版、系列名 愛與心靈成長國際大獎圖畫書，装帧与库内一致，页数可补。",
            "summary": "三民简介只写「把玩具送给山那边的孩子」，没有「食物」。",
        },
        "actual_source_urls": [SANMIN + "004495213"],
        "evidence": "三民同 ISBN 页 HTTP200：小火車頭做到了(全彩)（簡體書），系列名 愛與心靈成長國際大獎圖畫書，替代書名 The little engine that cloud，電子工業出版社，作者 (美)華提‧派爾普，譯者 飛思少兒出版中心，出版日 2019/11/01，裝訂／頁數 精裝／48頁，版次 一版，ISBN13 9787121225352。商品簡介：快樂的小火車出故障，車上的玩具小丑和玩偶們要趕在天亮前翻越山嶺，把玩具送給山那邊的小朋友；各種火車頭都不願幫忙，藍色小火車頭決定試一試，一路念「我想我能做到」。",
        "recommended_changes": {
            "edition": "2014-04 精装；爱与心灵成长国际大奖图画书；48页；单册",
            "summary": "运送玩具的小火车在半路出了故障，车上的玩具小丑和玩偶们急着要在天亮前翻过山岭。路过的火车头都不肯帮忙，那辆看起来最不可能帮上忙的蓝色小火车头决定试一试。",
            "notes": "三民同 ISBN 页确认题名、华提·派尔普、飞思少儿出版中心（机构）译、电子工业出版社、精装 48 页、一版与 ISBN；其出版日 2019/11/01 与库内 2014-04 为同 ISBN 两个日期，未读版权页不改年份。原摘要写「玩具和食物」，页面简介只提玩具，已删「食物」。绘者罗伦·朗本轮页面未列，保留待版权页。年龄为项目编辑判断。",
            "source_urls": [SANMIN + "004495213"],
        },
        "unresolved_fields": ["绘者本版署名", "2014-04 与 2019-11 的印次关系"],
        "edition_coverage": "中文具体单册（书店书目）",
        "files": ["9787121225352_2.txt"],
    },
    {
        "id": "a2-30437115",
        "title": "帕拉帕拉山的妖怪",
        "status": "verified",
        "checked_fields": ["title", "author", "illustrator", "publisher", "published_year", "isbn", "edition装帧页数", "summary"],
        "field_notes": {
            "title": "三民与官方同名，一致。",
            "author": "三民与官方均为赖马，一致。",
            "illustrator": "官方「图 : 赖马」，一致。",
            "publisher": "官方 河北教育出版社；三民社内栏记河北麥田圖書公司（出品方）。",
            "published_year": "三民 2018/09/01，与库内 2018-09 一致。",
            "isbn": "三民 9787554545096；官方 978-7-5545-4509-6，一致。",
            "edition装帧页数": "三民与官方均记精装，三民并记 44 页、系列名 啟發精選華語原創優秀繪本。",
            "summary": "两页简介均为白猪鲁鲁滚下山喊「有妖怪」、弹珠村慌乱、两只豪猪出现真相大白，与原摘要一致。",
        },
        "actual_source_urls": [SANMIN + "007009342", QIFA + "768.html"],
        "evidence": "三民同 ISBN 页 HTTP200：帕拉帕拉山的妖怪（簡體書），系列名 啟發精選華語原創優秀繪本，河北麥田圖書公司，作者 賴馬，出版日 2018/09/01，裝訂／頁數 精裝／44頁，ISBN13 9787554545096；商品簡介：白豬魯魯從山上滾下來，昏倒前喃喃說「有妖怪」，整個彈珠村亂作一團，直到兩隻豪豬出現才真相大白。启发官方同 ISBN 页 HTTP200（m.7jia8.com/book/768.html）：ISBN 978-7-5545-4509-6，河北教育出版社，精装，3–6 岁，内容介绍与三民一致，并注明属「启发精选华语原创优秀绘本」系列。",
        "recommended_changes": {
            "edition": "2018-09 精装；启发精选华语原创优秀绘本；44页；单册",
            "notes": "三民与启发官方同 ISBN 互证题名、赖马文图、河北教育出版社、2018-09、精装 44 页、系列名与 ISBN；官方出版社栏为河北教育出版社，三民栏记「河北麦田图书公司」为出品方，出版社字段保留。摘要与官方内容介绍逐句一致，本组不改文字。年龄为项目编辑判断（官方标 3–6 岁）。",
            "source_urls": [SANMIN + "007009342", QIFA + "768.html"],
        },
        "unresolved_fields": ["中文版权页"],
        "edition_coverage": "中文具体单册（书店书目+出版社官网）",
        "files": ["9787554545096_2.txt", "monster_extra.txt"],
    },
    {
        "id": "a2-26438446",
        "title": "带着月亮去散步",
        "status": "conflict",
        "checked_fields": ["title", "author", "illustrator", "translator", "publisher", "published_year", "isbn", "edition装帧页数", "summary"],
        "field_notes": {
            "title": "三民 帶著月亮去散步（簡體書）；绘本网同名，一致。",
            "author": "三民 (英)卡洛琳‧克緹斯；绘本网 卡罗琳·克缇斯 著，一致。",
            "illustrator": "绘本网 艾莉森·简 绘，一致。",
            "translator": "三民未列译者，绘本网 柳漾 译，支持原字段。",
            "publisher": "三民与绘本网均记外语教学与研究出版社。",
            "published_year": "三民 2015/06/17；绘本网 2015 年 6 月，与库内 2015-06 一致。",
            "isbn": "两页均 9787513560818。",
            "edition装帧页数": "三民记精裝／31 頁、版次 1、系列名 大獎章繪本5，装帧一致，页数可补。",
            "summary": "两页简介是穿过森林、绕过教堂、越过小桥，最后目送走进家门、伴入梦乡；原摘要的「街道、田野、屋顶」「把月亮送回天空」不符。",
        },
        "actual_source_urls": [SANMIN + "005190900", "https://www.hui-ben.com/book_details.php?code=42124118008230_100000008230"],
        "evidence": "三民同 ISBN 页 HTTP200：帶著月亮去散步（簡體書），系列名 大獎章繪本5，外語教學與研究出版社，作者 (英)卡洛琳‧克緹斯，出版日 2015/06/17，裝訂／頁數 精裝／31頁，版次 1，ISBN13 9787513560818。绘本网同 ISBN 页 HTTP200：作者 卡罗琳·克缇斯 著、艾莉森·简 绘、柳漾 译，出版社 外语教学与研究出版社，出版日期 2015 年 6 月；内容简介：月亮如同朋友，跟着一起穿过森林、绕过教堂、越过小桥，最后目送着我们走进家门，伴我们进入梦乡。",
        "recommended_changes": {
            "edition": "2015-06 精装；大奖章绘本；31页；单册",
            "summary": "夜里，小男孩和他的月亮朋友出发散步：穿过森林、绕过教堂、越过小桥。月亮一路跟着他，最后目送他走进家门，陪他进入梦乡。",
            "notes": "三民与绘本网同 ISBN 互证题名、卡罗琳·克缇斯文、艾莉森·简图、柳漾译、外研社、2015-06、精装 31 页与 ISBN。原摘要写「走过街道、田野和屋顶」「最后把月亮送回天空」，与两页简介的「森林、教堂、小桥」和「目送走进家门」不符，已改。年龄为项目编辑判断（绘本网标 5–6 岁）。",
            "source_urls": [SANMIN + "005190900", "https://www.hui-ben.com/book_details.php?code=42124118008230_100000008230"],
        },
        "unresolved_fields": ["丛书名（大奖章绘本 / 大奖章绘本5）", "中文版权页"],
        "edition_coverage": "中文具体单册（书店书目+绘本数据库）",
        "files": ["9787513560818_2.txt", "moon_huiben_extra.txt"],
    },
    {
        "id": "a2-4265920",
        "title": "形状游戏",
        "status": "conflict",
        "checked_fields": ["title", "author", "illustrator", "translator", "publisher", "published_year", "isbn", "edition装帧", "summary"],
        "field_notes": {
            "title": "三民 形狀遊戲（簡體書）；官方同名，一致。",
            "author": "三民与官方均为安东尼·布朗，一致。",
            "illustrator": "官方「图 : [英] 安东尼•布朗」，一致。",
            "translator": "官方 宋珮；三民未列译者，官方支持原字段。",
            "publisher": "官方 河北教育出版社；三民社内栏记河北麥田圖書公司（出品方）。",
            "published_year": "三民 2010/03/01；官方无日期，与库内 2010 一致，月份只有单源。",
            "isbn": "三民 9787543473737；官方 ISBN 栏排作 978-7-534-7373-7（少一位），不作精确证据。",
            "edition装帧": "官方记精装，三民记平装，按证据分级取官方。",
            "summary": "两页简介主线是妈妈生日要求全家去美术馆、爸爸和两兄弟从勉强到看进去；原摘要把形状接龙写成主线。",
        },
        "actual_source_urls": [SANMIN + "001234200", QIFA + "138.html"],
        "evidence": "三民同 ISBN 页 HTTP200：啓發精選國際大師名作繪本：形狀遊戲（簡體書），河北麥田圖書公司，作者 (英)安東尼‧布朗，出版日 2010/03/01，裝訂 平裝，ISBN13 9787543473737；商品簡介：一家四口以媽媽的生日活動去美術館，爸爸和兩兄弟本來勉強跟去，隨媽媽解說，弟弟先有興趣，哥哥和爸爸也進入狀況，甚至一起走進畫裡。启发官方同 ISBN 页 HTTP200（m.7jia8.com/book/138.html）：河北教育出版社，精装，译者宋珮，4–12 岁；ISBN 栏排作 978-7-534-7373-7。",
        "recommended_changes": {
            "edition": "2010 精装；启发精选国际大师名作绘本；单册",
            "summary": "妈妈生日这天要求全家去美术馆，爸爸和两兄弟本来只是勉强跟去。随着妈妈逐幅解说，弟弟先有了兴趣，哥哥和爸爸也慢慢看进去，最后一起走进画里。",
            "notes": "三民与启发官方同 ISBN 互证题名、安东尼·布朗文图、宋珮译、河北教育出版社与 ISBN 主体；装帧官方记精装、三民记平装，按证据分级取官方，三民差异记于此。月份三民记 2010/03、库内 2010-01，无第三源，只保留年份。原摘要把主线写成「妈妈教形状接龙」，实际主线是美术馆参观，形状游戏是书末延伸活动，已改。官方页 ISBN 栏漏一位，不作精确 ISBN 证据。年龄为项目编辑判断（官方标 4–12 岁）。",
            "source_urls": [SANMIN + "001234200", QIFA + "138.html"],
        },
        "unresolved_fields": ["装帧（官方精装 / 三民平装）", "出版月份", "页数"],
        "edition_coverage": "中文具体单册（书店书目+出版社官网）",
        "files": ["9787543473737_2.txt", "shape_extra.txt"],
    },
    {
        "id": "a2-1436584",
        "title": "彩虹色的花",
        "status": "conflict",
        "checked_fields": ["title", "author", "publisher", "published_year", "isbn", "edition装帧页数"],
        "field_notes": {
            "title": "亜東書店 彩虹色的花（にじいろのはな），一致。",
            "author": "亜東書店责任者栏把細野綾子列在麦克·格雷涅茨之后，未分文/图；作者字段不改。",
            "publisher": "亜東書店 二十一世紀出版社；OL publishers 21th Century Publishing House，一致。",
            "published_year": "亜東書店 2005 年 08 月，与库内 2005-08 一致；OL 记 2010-07-01，为另一编目日期。",
            "isbn": "亜東書店与 OL 均 9787539130460。",
            "edition装帧页数": "亜東書店记 B5 小／32p／精装，与库内「平装」冲突；页数可补。",
        },
        "actual_source_urls": ["https://www.ato-shoten.co.jp/index.php/product-32679.html", "https://openlibrary.org/isbn/9787539130460.json"],
        "evidence": "三民三页 isbn_in_body 全为 false，本组无三民命中页。亜東書店（中国書籍輸入書店）同 ISBN 页 HTTP200：彩虹色的花（にじいろのはな），蒲蒲蘭絵本館，麦克·格雷涅茨図／細野綾子／蒲蒲蘭訳，二十一世紀出版社，2005 年 08 月，ISBN 9787539130460，備考 B5 小／32p／精装。Open Library 同 ISBN 记录：publish_date 2010-07-01，publishers 21th Century Publishing House。",
        "recommended_changes": {
            "edition": "2005-08；蒲蒲兰绘本馆；32页；单册",
            "notes": "三民无同 ISBN 命中页（manifest 三页 isbn_in_body 均为 false），本轮以亜東書店同 ISBN 页与 Open Library 编目互证题名、二十一世纪出版社、2005-08 与 ISBN，页数 32 取书店页。装帧只有书店单源记精装、与库内「平装」冲突，按可见字段规则删去断言。该页责任者栏未分文/图，作者字段不改；OL 的 2010-07 为另一编目日期，不改 2005。年龄为项目编辑判断。",
            "source_urls": ["https://www.ato-shoten.co.jp/index.php/product-32679.html", "https://openlibrary.org/isbn/9787539130460.json"],
        },
        "unresolved_fields": ["装帧精装/平装", "責任者分工（麦克·格雷涅茨 / 細野綾子）", "中文版权页"],
        "edition_coverage": "中文具体单册（专门书店书目+馆藏编目），无出版社页",
        "files": ["rainbow_extra.txt", "rainbow_ol_extra.json", "9787539130460_search.txt"],
    },
    {
        "id": "a2-34494132",
        "title": "快乐的光脚丫先生",
        "status": "partial",
        "checked_fields": ["title", "author", "publisher", "published_year", "isbn", "edition装帧单册", "summary"],
        "field_notes": {
            "title": "AbeBooks 快乐的光脚丫先生(3-6岁)(精)/快乐的力量大师经典绘本；三民 快樂的力量經典繪本‧第一輯，题名主体一致。",
            "author": "AbeBooks (英)昆廷·布莱克；三民作者栏 余治瑩（该辑编者），库内作者可证。",
            "publisher": "AbeBooks Fudan University Press；三民 復旦大學出版社，一致。",
            "published_year": "AbeBooks 2019；三民 2019/08/07，与库内 2019 一致。",
            "isbn": "两页均 9787309142785。",
            "edition装帧单册": "AbeBooks 记 Hardcover 单册；三民同 ISBN 记「第一輯」平裝 132 頁、定價 195.6 元。维护者确认该系列共四册（快乐的光脚丫先生、安婆婆有个鸟宝宝、小不点想当大骑士、天使有支魔法笔），同社同年同作者、仅译者不同，132 页与四册套装相符。",
            "summary": "AbeBooks Synopsis 只有一只鞋、吹旧喇叭、玩水、拿水果玩杂耍；原摘要的「宠物和古怪收藏」无页面支持。",
        },
        "actual_source_urls": [
            "https://www.abebooks.com/9787309142785/%E5%BF%AB%E4%B9%90%E7%9A%84%E5%85%89%E8%84%9A%E4%B8%AB%E5%85%88%E7%94%9F3-6%E5%B2%81%E7%B2%BE%E5%BF%AB%E4%B9%90%E7%9A%84%E5%8A%9B%E9%87%8F%E5%A4%A7%E5%B8%88%E7%BB%8F%E5%85%B8%E7%BB%98%E6%9C%AC-7309142780/plp",
            SANMIN + "007275754",
        ],
        "evidence": "AbeBooks 同 ISBN 页 HTTP200：快乐的光脚丫先生(3-6岁)(精)/快乐的力量大师经典绘本，Hardcover，Fudan University Press，2019，ISBN 9787309142785；Synopsis：弄丢一只鞋，只有一只鞋也能吹旧喇叭、玩水玩出大水花、拿水果玩杂耍。三民同 ISBN 页 HTTP200：快樂的力量經典繪本‧第一輯（簡體書），復旦大學出版社，作者 余治瑩，出版日 2019/08/07，裝訂／頁數 平裝／132頁，定價 195.6 元。",
        "recommended_changes": {
            "edition": "2019 精装；快乐的力量大师经典绘本",
            "summary": "光脚丫先生弄丢了一只鞋，只剩一只，他还是照样吹旧喇叭、玩水玩出大水花，还拿水果玩起杂耍。日子照样热闹。",
            "notes": "该系列共四册：快乐的光脚丫先生、安婆婆有个鸟宝宝、小不点想当大骑士、天使有支魔法笔；四册出版社、出版时间、作者相同，只有译者不同（维护者提供）。AbeBooks 同 ISBN 页记 Hardcover 单册、Fudan University Press、2019；三民同 ISBN 页记「第一辑」平裝 132 頁、定價 195.6 元，132 页与四册套装相符。同一 ISBN 同时出现在套装页与单册页，未取得版权页前不写「单册」，也不改 ISBN、出版社与年份。月份三民记 2019/08/07、库内 2019-07，无第三源，只保留年份。原摘要的「朋友、宠物和古怪收藏」本轮页面未提，已删。译者余治莹在三民页被列为该辑作者栏，保留原字段待版权页。年龄为项目编辑判断。",
            "source_urls": [
                "https://www.abebooks.com/9787309142785/%E5%BF%AB%E4%B9%90%E7%9A%84%E5%85%89%E8%84%9A%E4%B8%AB%E5%85%88%E7%94%9F3-6%E5%B2%81%E7%B2%BE%E5%BF%AB%E4%B9%90%E7%9A%84%E5%8A%9B%E9%87%8F%E5%A4%A7%E5%B8%88%E7%BB%8F%E5%85%B8%E7%BB%98%E6%9C%AC-7309142780/plp",
                SANMIN + "007275754",
            ],
        },
        "unresolved_fields": ["同 ISBN 是单册还是第一辑四册套装", "单册自身 ISBN", "出版月份", "translator 本版署名"],
        "edition_coverage": "中文具体版（AbeBooks 版本页+书店书目；同 ISBN 的套装与单册两种说法并存）",
        "files": ["9787309142785_2.txt", "magnolia_abe_extra.txt"],
    },
    {
        "id": "a2-27000118",
        "title": "我变成一只喷火龙了",
        "status": "conflict",
        "checked_fields": ["title", "author", "illustrator", "publisher", "published_year", "isbn", "edition装帧页数系列", "why_read", "reading_tip"],
        "field_notes": {
            "title": "三民 我變成一隻噴火龍了!（簡體書）；官方同名，一致。",
            "author": "三民与官方均为赖马，一致。",
            "illustrator": "官方「图 : 赖马」，一致。",
            "publisher": "官方 河北教育出版社；三民社内栏记河北麥田圖書公司（出品方）。",
            "published_year": "三民 2016/11/01，与库内 2016-11 一致。",
            "isbn": "三民 9787554529843；官方 978-7-5545-2984-3，一致。",
            "edition装帧页数系列": "三民与官方均记精装，三民并记 52 页；系列名两说不一（三民 啟發精選世界優秀暢銷繪本 / 库内 启发精选华语原创优秀绘本）。",
            "why_read": "原推荐语说故事「给出可操作的降温办法」，两页简介的解药是「又哭又笑，大火熄掉」。",
            "reading_tip": "原共读动作写「一起试三次慢慢呼气，把火吹小」，把家长延伸活动写成书里的解药。",
        },
        "actual_source_urls": [SANMIN + "006143895", QIFA + "80.html"],
        "evidence": "三民同 ISBN 页 HTTP200：我變成一隻噴火龍了!（簡體書），系列名 啟發精選世界優秀暢銷繪本，河北麥田圖書公司，作者 賴馬，出版日 2016/11/01，裝訂／頁數 精裝／52頁，版次 一版，ISBN13 9787554529843；商品簡介：蚊子波泰傳染噴火病，古怪國的阿古力一開口就噴火，故事在「又哭又笑，大火熄掉」的解藥中結束。启发官方同 ISBN 页 HTTP200（m.7jia8.com/book/80.html）：ISBN 978-7-5545-2984-3，河北教育出版社，精装，3–6 岁。",
        "recommended_changes": {
            "edition": "2016-11 精装；52页；单册",
            "why_read": "它把生气画成看得见的火，孩子容易理解情绪的力量；故事用「又哭又笑，大火熄掉」的幽默收尾，把情绪演出来，而不是讲道理。",
            "reading_tip": "读到阿古力喷火时，问问孩子生气时身体哪里也有「火」；读完后可以一起做表情游戏。若练慢呼气，说清这是家长的延伸活动，不是书里的解药。",
            "notes": "三民与启发官方同 ISBN 互证题名、赖马文图、河北教育出版社、2016-11、精装 52 页与 ISBN；系列名两说不一（三民记「启发精选世界优秀畅销绘本」，库内记「启发精选华语原创优秀绘本」），无第三源，按可见字段规则删去系列名。原推荐语与共读动作把「三次慢慢呼气」写成书里的降温办法，两页简介的解药是「又哭又笑，大火熄掉」，已改。年龄为项目编辑判断（官方标 3–6 岁）。",
            "source_urls": [SANMIN + "006143895", QIFA + "80.html"],
        },
        "unresolved_fields": ["系列名（世界优秀畅销绘本 vs 华语原创优秀绘本）", "中文版权页"],
        "edition_coverage": "中文具体单册（书店书目+出版社官网）",
        "files": ["9787554529843_2.txt", "dragon2_extra.txt"],
    },
]


# Records whose why_read / reading_tip were re-anchored to the same-ISBN page text
# because the rewritten summary no longer matched the old wording.
TEXT_SYNCED = {
    "a2-10809718", "a2-24847432", "a2-10527092", "a2-3040952",
    "a2-5346688", "a2-27160908", "a2-35611276",
}
for _record in RECORDS:
    if _record["id"] in TEXT_SYNCED:
        _record["recommended_changes"]["notes"] += (
            " 摘要改写后推荐语/共读动作里仍留着旧情节，已按同一条规则一并改写。")

assert len(TEXT_SYNCED) == 7


def main() -> None:
    assert len(RECORDS) == 23
    counts = Counter(record["status"] for record in RECORDS)
    payload = {
        "schema_version": 1.0,
        "audit_group": 3,
        "audited_at": TODAY,
        "scope": "data/review/final_evidence/reopened/library_group3.json 全部 23 条；不修改 data/books.json",
        "record_count": len(RECORDS),
        "status_counts":{ k: counts.get(k, 0) for k in ("verified", "partial", "conflict", "unresolved")},
        "same_isbn_page_coverage": 23,
        "records_without_sanmin_hit": ["a2-1436584"],
        "evidence_directory": E + "/",
        "method": (
            "按 access_manifest.json 的 isbn_in_body 过滤：false 的 015588991 / 015937064 两页是错书，"
            "全部 23 条只读 true 的那一页；a2-1436584 三民三页全 false，改用同 ISBN 的亜東書店页与 "
            "Open Library 编目。补充页（启发官网、城邦、绘本网、文轩、AbeBooks、Disney、缺书网）逐条列在 "
            "actual_source_urls。搜索摘要不作事实，定论取自页面正文。"
        ),
        "visible_field_policy": (
            "edition / summary / why_read / reading_tip 属页面可见字段：证据与记录冲突且只有单源时删去该断言；"
            "有出版社官网支持时按官网取值；证据只是未支持（未被反驳）的具体细节时删去该细节。"
            "「待核」「两说」一律只进 notes，不写进可见字段。"
        ),
        "year_policy": "同 ISBN 出现多个日期视为印次/编目差异；本组 23 条 published_year 均已有值，一条都没有改。",
        "identity_policy": "author / illustrator / publisher / isbn 未作任何改动；出版社与三民「出品方」栏不一致的，只在 notes 记录。",
        "notes": "本组 23 条全部为已 approved 的存量记录，不涉及状态变更；没有任何一条在无证据情况下宣布全字段通过。",
        "records": [
           { k: v for k, v in record.items() if k != "files"}
            | {"evidence_files": [E + "/" + name for name in record["files"]]}
            for record in RECORDS
        ],
    }
    (R / "external_audit_group3.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def cell(text: str) -> str:
        return text.replace("|", "／").replace("\n", " ")

    lines = [
        "# 全库外部书目复验：第3组",
        "",
        f"- 范围：`library_group3.json` 全部{ len(RECORDS)} 条；**未修改 `books.json`**。",
        "- 结果：**%d verified / %d partial / %d conflict / %d unresolved**，共 %d 条。"
        % (counts.get("verified", 0), counts.get("partial", 0), counts.get("conflict", 0),
           counts.get("unresolved", 0), len(RECORDS)),
        "- 具体版页面覆盖 **23/23**：22 条命中三民同 ISBN 商品页（`isbn_in_body=true`），"
        "`a2-1436584` 三民三页全是错书，改用亜東書店同 ISBN 页 + Open Library 编目。",
        "- 补充来源：启发文化官网 6 条（世界上最棒的礼物、勇敢小火车、小仙女艾丽斯、帕拉帕拉山的妖怪、形状游戏、我变成一只喷火龙了）、"
        "城邦阅读花园、绘本网、文轩书苑、AbeBooks、Disney 原版页、缺书网、Open Library。",
        "- 全文存档：`data/review/final_evidence/reopened/group3/`（git ignore）；JSON 机器报告列全 23 条及证据文件。",
        "",
        "## 1. 这一组的主要问题：摘要是凭印象写的",
        "",
        "第 1、2 组的问题集中在字段冲突和年份；这一组最集中的问题是**摘要写错了情节**。"
        "16 条 conflict 里有 15 条是摘要与同 ISBN 页简介不符，不是版本问题：",
        "",
        "| 记录 | 原摘要 | 页面实际 |",
        "|---|---|---|",
        "| 我爱幼儿园 | 入园一天按顺序讲清楚，吃饭、睡觉、等放学 | 开学第一天抗拒 + 后来爱上幼儿园，不是一天流程 |",
        "| 世界上最棒的礼物 | 读到最后才明白心意比包装更重要 | 官方主题是「孩子，是世界上最棒的礼物」；每个场景动物合计 10 只、画面藏数字 |",
        "| 谁咬了我的大饼 | 大家张嘴一比，牙印都不一样 | 每只动物各咬一口，比对齿痕 |",
        "| 100层的巴士 | 每十层有不同住户和功能 | 简介只说「每一层都不一样」，无十层结构 |",
        "| 你为什么不开花 | 小熊种下一颗种子 | 小熊在花园里发现一棵奇怪的植物 |",
        "| 出门之前 | 孩子被穿鞋、找东西、看蚂蚁吸引 | 帮忙装饭盒、拉提包，越帮越忙 |",
        "| 勇敢小火车 | 卡尔接到一项特别任务，会停下来想办法 | 妈妈温蒂接任务后出故障，卡尔自告奋勇代替妈妈 |",
        "| 千变万化的手 | 手变成动物、工具和游戏伙伴 | 手能推、拉、挠痒痒、摸、画画、走路、指方向、击掌 |",
        "| 大脚丫游巴黎 | 行李和舞鞋出差错，在大街小巷寻找，遇到愿意帮忙的人 | 鞋子被运到帕果帕果，脚太大没有合脚的鞋 |",
        "| 妈妈发火了 | 故事让双方慢慢靠近、修复 | 小山被神秘力量变没，妈妈翻山越岭寻找，一句真心话带来转变 |",
        "| 小仙女艾丽斯 | 把房间弄乱、让爸爸变声、让自己不睡觉 | 变走饼干、变出衣服王冠、指挥树叶、水中画图、隐形 |",
        "| 带着月亮去散步 | 走过街道、田野和屋顶，最后把月亮送回天空 | 穿过森林、绕过教堂、越过小桥，最后目送走进家门、伴入梦乡 |",
        "| 形状游戏 | 妈妈教孩子用一个形状接一个形状画画 | 妈妈生日要求全家去美术馆，全家从勉强到看进去 |",
        "| 如果我是一只香蕉 | 变成香蕉、鸟或别的什么东西 | 简介只到香蕉与树，最后「最满意的是做自己」 |",
        "| 小火车头做到了 | 把玩具和食物送给山那边的孩子 | 简介只提玩具，没有食物 |",
        "",
        "另 1 条是推荐语/共读动作把家长延伸活动写成书里的内容，另有 1 条（古纳什小兔，partial）是共读动作预设了页面没写的结局：",
        "",
        "- **我变成一只喷火龙了**：原推荐语写「给出可操作的降温办法」、共读动作写「试三次慢慢呼气，把火吹小」，"
        "两页简介的解药是「又哭又笑，大火熄掉」。已改推荐语与共读动作，并注明慢呼气是家长延伸活动。",
        "- **古纳什小兔**：共读动作预设「爸爸最终明白了她」，本轮页面（三民 + Disney 原版）没有谁先理解丢兔的证据，改成开放式提问。",
        "",
        "**回填时补的 7 条**：摘要改对之后，推荐语/共读动作里还留着旧情节的，按同一条规则一并改，否则页面上摘要和推荐语会互相打架：",
        "",
        "| 记录 | 原推荐语/共读动作 | 问题 |",
        "|---|---|---|",
        "| 我爱幼儿园 | 「让孩子提前知道一天会发生什么」「可预测的流程」 | 新摘要已不是一天流程 |",
        "| 出门之前 | 「孩子拖延、大人催」 | 实际是越帮越忙，不是磨蹭 |",
        "| 大脚丫游巴黎 | 「求助、变通」「认识巴黎的地标与方向」 | 简介没有这些 |",
        "| 团圆 | 「把春节的习俗放进具体动作」 | 习俗细节本轮无页面支持 |",
        "| 小仙女艾丽斯 | 「幽默的失败」 | 简介未写魔法失灵 |",
        "| 如果我是一只香蕉 | 「不急着给唯一答案」 | 简介结尾就是「做自己」 |",
        "| 谁咬了我的大饼 | 「结局轻巧」「找出真正的答案」 | 简介只留问句，没披露结局 |",
        "",
        "## 2. 装帧与形态冲突（可见字段）",
        "",
        "| 记录 | 库内 | 同 ISBN 页面 | 处置 |",
        "|---|---|---|---|",
        "| 独一无二的你 | 精装 | 三民：平裝（单源） | 删装帧断言 → `2013；100层童书馆；单册` |",
        "| 妈妈发火了 | 精装 | 三民：平裝（单源） | 删装帧断言 → `2012-08；麦田绘本馆；单册` |",
        "| 彩虹色的花 | 平装 | 亜東書店：精装（单源，三民无命中页） | 删装帧断言 → `2005-08；蒲蒲兰绘本馆；32页；单册` |",
        "| 形状游戏 | 精装 | 三民：平裝；启发官网：精装 | 按证据分级取**官方精装**，保留 |",
        "| 快乐的光脚丫先生 | 精装；单册 | AbeBooks：Hardcover 单册；三民：第一輯 平裝 132 頁（四册套装） | 保留精装，**删「单册」** → `2019 精装；快乐的力量大师经典绘本` |",
        "",
        "这一组没有像第 2 组那样把两条装帧改成另一个说法——单源冲突一律删断言，只有出版社官网能压过书店。",
        "",
        "## 3. 年份与印次",
        "",
        "23 条 `published_year` 全部已有值，**一条都没改**。同 ISBN 出现另一个日期的 9 条只记为印次线索：",
        "",
        "| 记录 | 库内 | 同 ISBN 页面日期 |",
        "|---|---|---|",
        "| 我爱幼儿园 | 2012 | 三民 2014/03（缺书网 2012.8 支持库内） |",
        "| 七彩下雨天 | 2010-05 | 三民 2020/05 |",
        "| 千变万化的手 | 2016-05 | 三民 2022/02 |",
        "| 如果我是一只香蕉 | 2021-08 | 三民 2019/06（**早于**库内） |",
        "| 小火车头做到了 | 2014-04 | 三民 2019/11 |",
        "| 彩虹色的花 | 2005-08 | OL 2010-07 |",
        "| 你为什么不开花 | 2018-04 | 三民 2018/05/23（同月不同日） |",
        "| 团圆 | 2008-02 | 三民 2008/01、文轩 2008/04 |",
        "| 形状游戏 | 2010-01 | 三民 2010/03 |",
        "",
        "月份三说/两说又无第三源的，只保留年份（团圆、形状游戏、你为什么不开花、快乐的光脚丫先生）。"
        "`如果我是一只香蕉` 的三民日期比库内早两年，是唯一一条「库内可能把后印当首版」的线索，"
        "按规则不改年份，只写进 notes 与 unresolved。",
        "",
        "## 4. 身份字段：一条都没动",
        "",
        "- `author` / `illustrator` / `publisher` / `isbn` 全部冻结，本组 0 处改动。",
        "- **出版社与三民「出品方」栏不一致的 6 条**（勇敢小火车、大脚丫游巴黎、小仙女艾丽斯、帕拉帕拉山的妖怪、"
        "形状游戏、我变成一只喷火龙了）：三民社内栏写「河北麦田图书公司」，库内写「河北教育出版社」。"
        "其中大脚丫游巴黎（三民正文「由河北教育出版社出版」）与其余 4 条启发官网都明写河北教育出版社，"
        "说明三民那一栏是出品方，库内出版社成立；勇敢小火车只有旧版三民页，未取得官网旧版页，只记 notes。",
        "- **谁咬了我的大饼**：三民写「江苏少年儿童出版社」，库内写「江苏凤凰少年儿童出版社」（同社新旧称），不改。",
        "- **彩虹色的花**：亜東書店责任者栏把細野綾子列在麦克·格雷涅茨之后、未分文/图，作者字段不改，只记 unresolved。",
        "",
        "## 5. 方法与边界",
        "",
        "实际打开页面正文，不用搜索摘要替代。manifest 里 `isbn_in_body=false` 的两页（三民 015588991、015937064）"
        "在 23 条里全部出现，是搜索落到的错书（Bluey 套书等），本组一律不用。"
        "同一 ISBN 的不同日期只记为印次/编目线索；没有版权页不改首版年，也不把书店装帧字段当最终结论。"
        "年龄、分钟、难度仍是项目编辑判断，不采用书店或原版适读年龄。",
        "",
        "**没有做的事**：没有读版权页，没有通读内页；摘要按同 ISBN 页的商品简介改写，不是逐页核过的内容提要。"
        "`快乐的光脚丫先生` 的同 ISBN 是单册还是第一辑套装仍未解。",
        "",
        "## 6. 待确认的处置口径",
        "",
        "1. **%d 条摘要改写**是否接受按同 ISBN 页简介重写（清单见第 1 节）。摘要现在与页面简介一致，但会失去原先的「共读视角」措辞。"
        % sum(1 for record in RECORDS if "summary" in record["recommended_changes"]),
        "2. **3 条删装帧断言**（独一无二的你、妈妈发火了、彩虹色的花）是否按第 2 组口径处理——单源冲突就删，不改成另一个说法。",
        "3. **形状游戏**取官方「精装」压过三民「平装」，是否同意这个分级用法（本组唯一一处用官网压书店）。",
        "4. **快乐的光脚丫先生**：维护者确认《快乐的力量大师经典绘本》共四册（快乐的光脚丫先生、安婆婆有个鸟宝宝、"
        "小不点想当大骑士、天使有支魔法笔），同社同年同作者、仅译者不同；三民同 ISBN 记第一辑平装 132 页、定价 195.6，"
        "与四册套装相符。已删「单册」、保留精装，系列结构写进 notes。**如果要求更严，可再挂 pending 等单册版权页——一行就能改。**",
        "5. **月份删除 4 条**（团圆、形状游戏、你为什么不开花、快乐的光脚丫先生）只保留年份，是否同意。",
        "",
        "## 7. 逐条索引",
        "",
        "| id | 题名 | status | 主要证据 / 未定点 |",
        "|---|---|---|---|",
    ]
    for record in RECORDS:
        lines.append(
            "| " + record["id"] + " | " + record["title"] + " | " + record["status"] + " | " + cell(record["evidence"]) + " |")
    lines += [
        "",
        "逐条实际 URL、字段观察、修改字典与全文文件索引见同名 JSON；全文不进入本报告。",
        "",
    ]
    (R / "external_audit_group3.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(payload["status_counts"], ensure_ascii=False))
    print("changed records:", sum(1 for r in RECORDS if r["recommended_changes"]))


if __name__ == "__main__":
    main()
