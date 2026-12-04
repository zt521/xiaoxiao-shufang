#!/usr/bin/env python3
"""Build a human-review workbook from the MediaCrawler candidate queue.

Input: data/review/mediacrawler_candidates.json
Output: data/review/manual_review_2026-12-03.xlsx and .csv
The workbook is a review aid only; it never changes books.json.
"""
from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "review" / "mediacrawler_candidates.json"
OUT_XLSX = ROOT / "data" / "review" / "manual_review_2026-12-03_v13.xlsx"
OUT_CSV = ROOT / "data" / "review" / "manual_review_2026-12-03_v13.csv"
TODAY = "2026-12-04"

PRIORITY_8 = {
    "抱抱",
    "猜猜我有多爱你",
    "好饿的毛毛虫",
    "波西和皮普",
    "妈妈买绿豆",
    "爷爷一定有办法",
    "蚂蚁和西瓜",
    "田鼠阿佛",
}

# These are scope/series decisions, not final rejection decisions.
LIKELY_NON_PICTURE_BOOK = {
    "阅读手册",
    "亲子共读“栉风沐雨”成语故事",
    "幼儿绘本阅读的实践与研究",
    "给03岁孩子的60本图画书",
    "阅读力进阶",
    "百年孤独",
    "窗边的小豆豆",
    "英雄",
    "超人",
    "小松鼠找花生",
    "小故事大道理",
}
SERIES_OR_COLLECTION = {
    "浣熊侦探",
    "森林里的怪声",
    "海滩迷踪",
    "消失的秘方",
    "屁屁侦探",
    "不一样的卡梅拉",
    "古力小超人",
    "大惊小怪",
    "天空100层的房子",
    "奇先生妙小姐",
    "学会爱自己",
    "孩子没关系",
    "小兔比利",
    "小小科学家",
    "小熊和最好的爸爸",
    "小熊总有好办法",
    "小猫头鹰奥奇",
    "小白鱼",
    "就是找不到",
    "巴巴爸爸",
    "幼儿食育翻翻书",
    "恐龙",
    "打喷嚏大赛",
    "折耳兔奇奇",
    "汽车嘟嘟",
    "波西和皮普",
    "要是你给老鼠吃饼干",
    "这是规定",
    "青蛙弗洛格",
    "橡树林的故事",
    "我爱你",
    "谁哭了",
    "小红书",
    "能说会唱的双语早教发声书",
}
ALIAS_OR_VERSION_CHECK = {
    "小王子",
    "小王子（纯美珍藏绘本）",
    "晚安月亮",
    "糟糕身上长条纹了",
    "妈妈买绿豆",
    "SeeTouchFeel",
    "it’srainingtoday",
    "小红小黑",
    "100层的房子",
    "天空100层的房子",
    "世界从哪里来",
    "我从哪里来",
}

RESEARCH_LEADS = [
    {
        "title": "抱抱", "candidate_id": "mc-抱抱", "batch": "跨平台 + HANDOFF 优先",
        "recommendation": "可收录", "version": "明天出版社 2018 新版（另有 2009 经典版）",
        "isbn": "9787533296049 / 9787533258795", "translator": "信谊编辑部（2018 版）",
        "age": "官方未确认；编辑建议 0–3 岁",
        "issue": "选定 2018 或 2009 主版本；排除国产同名书与繁体版",
        "sources": "https://book.douban.com/subject/30709588/ ; https://book.douban.com/subject/3712514/",
    },
    {
        "title": "猜猜我有多爱你", "candidate_id": "mc-猜猜我有多爱你", "batch": "跨平台 + HANDOFF 优先 + 现有书库",
        "recommendation": "需修正/补充", "version": "少年儿童出版社 2005 首版；明天出版社 2008 多版",
        "isbn": "9787532463459 / 9787533258092 / 9787533274269", "translator": "梅子涵",
        "age": "官方未确认；编辑建议 2–5 岁",
        "issue": "现有英文 ISBN 9780763642641 校验位错误；必须拆版",
        "sources": "https://book.douban.com/subject/1433640/ ; https://book.douban.com/subject/26429208/",
    },
    {
        "title": "好饿的毛毛虫", "candidate_id": "mc-好饿的毛毛虫", "batch": "跨平台 + HANDOFF 优先 + 现有书库",
        "recommendation": "需修正/补充", "version": "明天出版社 2008 精装（另有 2018 纸板书）",
        "isbn": "9787533256739 / 9787533297022", "translator": "郑明进",
        "age": "官方未确认；编辑建议 1–4 岁",
        "issue": "现有 Philomel/1969/9780399226908 为英文混版",
        "sources": "https://book.douban.com/subject/3106707/ ; https://openlibrary.org/isbn/9780399226908.json",
    },
    {
        "title": "我爸爸", "candidate_id": "mc-我爸爸", "batch": "跨平台",
        "recommendation": "可收录", "version": "河北教育出版社 2007",
        "isbn": "9787543464582", "translator": "余治莹",
        "age": "启发官方 2–8 岁；项目需落单一区间",
        "issue": "排除莉娜·布拉普同名书；与《我妈妈》独立记录",
        "sources": "https://book.douban.com/subject/2117875/ ; https://m.7jia8.com/book/108.html",
    },
    {
        "title": "我妈妈", "candidate_id": "mc-我妈妈", "batch": "跨平台",
        "recommendation": "可收录", "version": "河北教育出版社 2007",
        "isbn": "9787543464575", "translator": "余治莹",
        "age": "启发官方 2–8 岁；项目需落单一区间",
        "issue": "与《我爸爸》独立记录；候选原表缺来源",
        "sources": "https://book.douban.com/subject/2121010/ ; https://m.7jia8.com/book/109.html",
    },
    {
        "title": "橡树林的故事", "candidate_id": "mc-橡树林的故事", "batch": "跨平台",
        "recommendation": "可收录为套书", "version": "未来出版社 2024 全 8 册",
        "isbn": "9787541775949", "translator": "林小惠",
        "age": "官方未确认",
        "issue": "另有 3/5/6/11 册组合；先定套书或分册策略",
        "sources": "https://book.douban.com/subject/36794594/",
    },
    {
        "title": "波西和皮普", "candidate_id": "mc-波西和皮普", "batch": "HANDOFF 优先",
        "recommendation": "需补充", "version": "外语教学与研究出版社 11 册纸板套装",
        "isbn": "9787521339710", "translator": "未确认",
        "age": "官方未确认；候选线索 2–4 岁",
        "issue": "系列名不能直接当单册；2021/2022 年信息冲突",
        "sources": "https://www.baidu.com/s?wd=%E6%B3%A2%E8%A5%BF%E5%92%8C%E7%9A%AE%E6%99%AE%20%E5%85%A8%E5%A5%97%2011%E5%86%8C%20ISBN",
    },
    {
        "title": "妈妈买绿豆", "candidate_id": "mc-妈妈买绿豆", "batch": "HANDOFF 优先",
        "recommendation": "可入库", "version": "明天出版社 2010-11",
        "isbn": "9787533264062", "translator": "无（中文创作）",
        "age": "官方未确认；编辑建议 2–5 岁",
        "issue": "正式题名《妈妈，买绿豆！》；绘者万华国",
        "sources": "https://book.douban.com/subject/5333081/",
    },
    {
        "title": "爷爷一定有办法", "candidate_id": "mc-爷爷一定有办法", "batch": "HANDOFF 优先 + 现有书库",
        "recommendation": "可补字段", "version": "明天出版社；2008-07 / 2013-04 印次线索",
        "isbn": "9787533257767", "translator": "宋珮",
        "age": "官方未确认；编辑建议 3–6 岁",
        "issue": "月份/印次按所持版权页终定",
        "sources": "https://book.douban.com/subject/3187629/",
    },
    {
        "title": "蚂蚁和西瓜", "candidate_id": "mc-蚂蚁和西瓜", "batch": "HANDOFF 优先 + 现有书库",
        "recommendation": "可补字段", "version": "二十一世纪出版社 2013-04",
        "isbn": "9787539130453", "translator": "个人译者未确认；蒲蒲兰绘本馆出品",
        "age": "官方未确认；编辑建议 2–5 岁",
        "issue": "不要把品牌名当个人译者；统一出版社写法",
        "sources": "https://book.douban.com/subject/1436583/",
    },
    {
        "title": "田鼠阿佛", "candidate_id": "mc-田鼠阿佛", "batch": "HANDOFF 优先 + 现有书库",
        "recommendation": "可补字段", "version": "南海出版公司 2010；月份线索冲突",
        "isbn": "9787544246620", "translator": "阿甲",
        "age": "官方未确认；编辑建议 3–6 岁",
        "issue": "2010.1 / 2010-09 按所持版权页终定",
        "sources": "https://book.douban.com/subject/4744788/",
    },
]


def join(values: list[str]) -> str:
    return ", ".join(values)


def priority(candidate: dict) -> tuple[int, str, str]:
    title = candidate["title"]
    platforms = candidate["platforms"]
    signals = set(candidate["signals"])
    reasons: list[str] = []
    score = 0

    if title in PRIORITY_8:
        score += 100
        reasons.append("HANDOFF 优先书目")
    if candidate.get("existing_book_id"):
        score += 80
        reasons.append("已匹配现有书库，需复核版本字段")
    if title in LIKELY_NON_PICTURE_BOOK:
        score += 70
        reasons.append("范围存疑：可能不是 0–6 岁单册绘本")
    if title in SERIES_OR_COLLECTION:
        score += 30
        reasons.append("系列/合集：需拆册或限定册数")
    if title in ALIAS_OR_VERSION_CHECK:
        score += 20
        reasons.append("别名/版本：需交叉核对")
    if len(platforms) > 1:
        score += 60
        reasons.append("跨平台重复出现")
    score += min(candidate["mention_count"], 8) * 5
    if candidate["mention_count"] >= 3:
        reasons.append("提及次数较高")
    if "negative" in signals:
        score += 15
        reasons.append("有负评信号")
    if "original_or_ai" in signals:
        score += 15
        reasons.append("有原创/AI/自制信号")
    if "age_question" in signals:
        score += 10
        reasons.append("年龄存在疑问")
    if "marketing" in signals:
        score += 5
        reasons.append("含营销话术")
    if not candidate["source_urls"]:
        score += 10
        reasons.append("缺可点击来源")
    if not candidate["age_hints"]:
        score += 10
        reasons.append("缺年龄线索")

    if title in PRIORITY_8 or candidate.get("existing_book_id") or len(platforms) > 1:
        tier = "A0"
    elif (
        candidate["mention_count"] >= 3
        or "negative" in signals
        or "original_or_ai" in signals
        or title in LIKELY_NON_PICTURE_BOOK
        or title in SERIES_OR_COLLECTION
    ):
        tier = "A1"
    elif candidate["mention_count"] >= 2 or "marketing" in signals or "age_question" in signals or title in ALIAS_OR_VERSION_CHECK:
        tier = "A2"
    else:
        tier = "A3"
    return score, tier, "；".join(reasons) or "常规候选"


def actions(candidate: dict) -> str:
    title = candidate["title"]
    signals = set(candidate["signals"])
    result: list[str] = []
    if candidate.get("existing_book_id"):
        result.append("先审现有书记录，确认是否需修正或仅合并候选")
    if title in PRIORITY_8:
        result.append("按 HANDOFF 优先顺序核对")
    if len(candidate["platforms"]) > 1:
        result.append("对照多平台证据，确认是否同一作品/同一版本")
    if title in LIKELY_NON_PICTURE_BOOK:
        result.append("范围复核：可能不是 0–6 岁单册绘本")
    if title in SERIES_OR_COLLECTION:
        result.append("系列/合集：确认具体册名、册数与是否拆条")
    if title in ALIAS_OR_VERSION_CHECK:
        result.append("别名/版本：与现有条目及相似书名交叉核对")
    if "original_or_ai" in signals:
        result.append("重点核实作者、ISBN、出版社与正版来源")
    if "negative" in signals:
        result.append("复核负评对应的内容/装帧/年龄问题")
    if "age_question" in signals:
        result.append("按页数、文字量和互动方式重判年龄")
    if "marketing" in signals:
        result.append("剔除营销表述，只保留可核验事实")
    if not candidate["source_urls"]:
        result.append("补齐 A 层书目来源")
    if not candidate["age_hints"]:
        result.append("补充适读年龄依据")
    if not result:
        result.append("完成书目、年龄、内容、版权四项常规审核")
    return "；".join(result)


A0_DECISIONS = {
    "mc-猜猜我有多爱你": ("已核对", "合并", "guess-how-much-i-love-you", "少年儿童出版社 2005-04 中文首版", "9787532463459", "梅子涵", "编辑建议2–3岁", "B：豆瓣+Open Library", "可占位", "已修正英文混版及无效ISBN；未使用旧英文封面。"),
    "mc-好饿的毛毛虫": ("已核对", "合并", "the-very-hungry-caterpillar", "明天出版社 2008-04 精装版", "9787533256739", "郑明进", "编辑建议2–3岁", "B：豆瓣+Open Library", "可占位", "已修正Philomel/1969英文混版；2018纸板书另版。"),
    "mc-爷爷一定有办法": ("已核对", "合并", "grandfather-has-a-plan", "明天出版社 2008-07 主记录", "9787533257767", "宋珮", "编辑建议3–4岁", "B：豆瓣", "可占位", "同ISBN另有2013-04印次线索；仅按主记录入库。"),
    "mc-蚂蚁和西瓜": ("已核对", "合并", "ants-and-watermelon", "二十一世纪出版社 2013-04", "9787539130453", "", "编辑建议4–5岁", "B：豆瓣", "可占位", "个人译者未确认；蒲蒲兰为出品品牌。"),
    "mc-田鼠阿佛": ("已核对", "合并", "frederick", "南海出版公司 2010", "9787544246620", "阿甲", "编辑建议4–5岁", "B：豆瓣", "可占位", "月份来源冲突，仅保留年份。"),
    "mc-小黑鱼": ("已核对", "合并", "swimmy", "南海出版公司 2010-01", "9787544245906", "彭懿", "编辑建议4–5岁", "B：豆瓣", "可占位", "不与2005版混用。"),
    "mc-抱抱": ("已核对", "通过", "hug", "明天出版社 2018-02 新版", "9787533296049", "信谊编辑部", "编辑建议0–1岁", "B：豆瓣+Open Library", "可占位", "新增；排除国产同名书与2009版。"),
    "mc-我妈妈": ("已核对", "通过", "my-mum", "河北教育出版社 2007-04", "9787543464575", "余治莹", "编辑建议2–3岁", "B：豆瓣+Open Library", "可占位", "新增独立单册；原作名My Mum。"),
    "mc-我爸爸": ("已核对", "通过", "my-dad", "河北教育出版社 2007-04", "9787543464582", "余治莹", "编辑建议2–3岁", "B：豆瓣+Open Library", "可占位", "新增独立单册；OL2012记录按重印/编目差异处理。"),
    "mc-橡树林的故事": ("已核对", "通过", "tales-from-oak-forest", "未来出版社 2024-01 全8册", "9787541775949", "林小惠", "编辑建议1–2岁", "B-：仅豆瓣；OL 404", "可占位", "按8册套书一条入库；不与3/5/6/11册混用。"),
    "mc-波西和皮普": ("已归档", "补充资料", "", "系列名，未定分册", "", "", "未确认", "仅项目旧审计线索", "未核对", "保留A1候选；先确定具体分册，不能以系列名直接入库。"),
    "mc-妈妈买绿豆": ("已归档", "补充资料", "", "《妈妈，买绿豆！》明天出版社2010", "9787533264062", "", "编辑建议2–3岁", "B：豆瓣", "可占位", "书目可确认，但不在本轮跨平台6条范围；保留后续队列。"),
}


A1_ADD = {
    "最好的面包店": ("best-bakery", "北京联合出版公司 2022-08", "9787559663238", "", "编辑建议3–4岁", "B：豆瓣+OL", "A1单册；无封面授权，标题占位。"),
    "疯狂的星期二": ("tuesday", "河北教育出版社 2009-02", "9787543471412", "", "编辑建议4–5岁", "B：豆瓣+OL", "正式书名更正；无字图画书。"),
    "一起玩": ("play-together", "明天出版社 2018-02", "9787533288525", "信谊编辑部", "编辑建议1–2岁", "B：豆瓣", "A1单册；OL未命中该ISBN。"),
    "爱画画的小狗": ("dog-loves-drawing", "宁波出版社 2015-05", "9787552620603", "杨玲玲、彭懿", "编辑建议3–4岁", "B：豆瓣", "A1单册。"),
    "谁哭了": ("who-is-crying", "连环画出版社 2010-03", "9787505611016", "", "编辑建议0–1岁", "B：豆瓣", "正式题名《谁哭了？》；蒲蒲兰为品牌，不冒充个人译者。"),
    "小猫头鹰奥奇": ("owl-archie", "未来出版社 2011-09", "9787541743122", "", "编辑建议0–1岁", "B：豆瓣+OL", "触摸书单册。"),
    "小兔比利": ("billy-bunny", "未来出版社 2011-09", "9787541743115", "", "编辑建议0–1岁", "B：豆瓣+OL", "中英双语触摸书单册。"),
    "天空100层的房子": ("sky-house", "北京科学技术出版社 2018-07", "9787530496374", "肖潇", "编辑建议4–5岁", "B：豆瓣", "100层的房子系列第4册；只入单册。"),
    "折耳兔奇奇": ("folded-ear-rabbit", "陕西人民出版社 2016-04", "9787224116564", "杨玲玲、彭懿", "编辑建议2–3岁", "B：豆瓣", "暖绘本·奇奇好棒单册。"),
    "小熊总有好办法": ("bear-good-idea", "北京联合出版公司 2015-05", "9787550247970", "阿甲", "编辑建议2–3岁", "B：豆瓣", "单册；系列其他册不并入。"),
}

A1_EXCLUDE = {
    "小故事大道理": "同名版本为成人处世故事合集，未确认0–6岁单册绘本。",
    "阅读手册": "家长自主阅读指导书，不是绘本。",
    "亲子共读“栉风沐雨”成语故事": "B站视频大赛作品，未确认正式出版物。",
    "幼儿绘本阅读的实践与研究": "幼儿园教科研主题，不是绘本书名。",
    "百年孤独": "成人长篇小说，超出0–6岁范围。",
    "超人": "本地语境为电影讨论，不是绘本。",
    "阅读力进阶": "阅读发展理论书，不是0–6岁绘本。",
    "给03岁孩子的60本图画书": "家长/教师选书指南，不是其中某一本绘本。",
    "胡萝卜的长胡子": "作者明确为原创AI自制，未确认正式出版与授权，不纳入公共书库。",
    "耳朵先生不见了": "原创自制故事，未确认出版社/ISBN/授权。",
    "大和小": "原创自制故事或教案素材，未确认正式出版。",
    "颜色变变变": "原创自制绘本，未确认正式出版与授权。",
    "颜色找朋友": "原创自制绘本，未确认正式出版与授权。",
    "下雨啦": "原创自制低幼故事，未确认正式出版与授权。",
    "摔倒的小蘑菇": "原创自制系列故事，未确认正式出版与授权。",
    "长颈鹿的长脖子理发店": "原创自制故事，未确认正式出版与授权。",
    "哭不能解决问题": "原创自制故事，未确认正式出版与授权。",
    "小猪的大响屁": "原创自制故事，未确认正式出版与授权。",
    "蔬菜猜猜乐": "原创自制故事，未确认正式出版与授权。",
    "这是规定": "豆瓣同名条目为204页成人/非低幼书，且候选列入踩雷，属同名不同书/错对象。",
}

A1_DEFER_NOTES = {
    "窗边的小豆豆": "作品成立，但为长篇童年纪实，超出0–6岁低幼绘本主范围；保留延后共读候选。",
    "小松鼠找花生": "只确认合辑/课本语境，低幼单册版本未确认。",
    "英雄": "仅确认朗诵视频，正式绘本与出版信息未确认。",
    "不一样的卡梅拉": "系列总名，需锁具体分册与中文版。",
    "青蛙弗洛格": "系列总名，需锁具体分册与版本。",
    "浣熊侦探": "3册系列；候选含营销话术，先拆册并核书目。",
    "森林里的怪声": "与《海滩迷踪》《消失的秘方》同属3册套装，需合并/逐册核书目。",
    "海滩迷踪": "同一3册套装分册，需与套装统一。",
    "消失的秘方": "同一3册套装分册，需与套装统一。",
    "天空100层的房子": "系列/卷名关系待核，不能按系列总名入库。",
    "打喷嚏大赛": "系列名，具体分册未锁定。",
    "汽车嘟嘟": "系列名，具体分册未锁定。",
    "这是规定": "系列名且候选列为踩雷，先核内容与版本。",
    "古力小超人": "系列名，具体分册未锁定。",
    "小白鱼": "系列名，具体分册未锁定。",
    "折耳兔奇奇": "系列名，具体分册未锁定。",
    "要是你给老鼠吃饼干": "系列/书名关系待核，先锁单册版本。",
    "幼儿食育翻翻书": "10册套装，不能作为单册入库。",
    "小熊和最好的爸爸": "系列名，具体分册未锁定。",
    "小熊总有好办法": "系列名，具体分册未锁定。",
    "屁屁侦探": "系列名，需按具体分册入库。",
    "我爱你": "三册套装，作者/出版社/分册尚未唯一对应。",
    "大惊小怪": "已确认3册系列，需按分册核书目。",
    "学会爱自己": "同名系列存在14/18册等多版本，先定辑次。",
    "孩子没关系": "存在不同册数套装，先定版本。",
    "小红书": "正式书名与出版信息未确认。",
    "奇先生妙小姐": "系列/译本众多，需锁具体分册。",
    "小小科学家": "系列/套装身份待核，先锁作者与分册。",
    "就是找不到": "系列名，需锁具体分册。",
    "巴巴爸爸": "系列总名，需按具体故事分册入库。",
    "恐龙": "泛称，可能对应多套恐龙绘本，不能唯一识别。",
    "能说会唱的双语早教发声书": "通用商品名，出版社/ISBN/版本未确认。",
    "宝宝你好": "12册套装，不能作为单册入库。",
    "小熊亨利瓦尔登湖": "亨利系列分册/套装关系未确认。",
    "形状变变变": "3册套装，需按分册核书目。",
    "恐龙专家": "9册系列，需按分册核书目。",
    "米米没问题": "10册套装，不能作为单册入库。",
}


A2_DECISIONS_PATH = ROOT / "data" / "review" / "a2_decisions.json"
A2_DECISIONS = json.loads(A2_DECISIONS_PATH.read_text(encoding="utf-8")) if A2_DECISIONS_PATH.exists() else{ }


A3_DECISIONS_PATH = ROOT / "data" / "review" / "a3_decisions.json"
A3_DECISIONS = json.loads(A3_DECISIONS_PATH.read_text(encoding="utf-8")) if A3_DECISIONS_PATH.exists() else {}


def raw_decision_for(candidate: dict) -> tuple[str, ...]:
    if candidate["candidate_id"] in A0_DECISIONS:
        return A0_DECISIONS[candidate["candidate_id"]]
    if candidate["candidate_id"] in A3_DECISIONS:
        return tuple(A3_DECISIONS[candidate["candidate_id"]])
    if candidate["candidate_id"] in A2_DECISIONS:
        return tuple(A2_DECISIONS[candidate["candidate_id"]])
    title = candidate["title"]
    if title in A1_ADD:
        library_id, edition, isbn, translator, age, evidence, notes = A1_ADD[title]
        return ("已核对", "通过", library_id, edition, isbn, translator, age, evidence, "可占位", notes)
    if title in A1_EXCLUDE:
        return ("已归档", "排除", "", "", "", "", "", "本轮不采信社交平台为书目事实", "未核对", A1_EXCLUDE[title])
    if candidate["tier"] == "A1":
        return ("已归档", "补充资料", "", "", "", "", "", "需补A层书目与具体版本", "未核对", A1_DEFER_NOTES.get(title, "需补具体分册、版本与书目来源。"))
    return ("待审核", "待审核", "", "", "", "", "", "", "未核对", "")



LIBRARY_CURRENT = {b["id"]: b for b in json.loads((ROOT / "data" / "books.json").read_text(encoding="utf-8"))["books"]}


def load_external_audits() -> list[dict]:
    """Merge whatever external-audit groups exist; the final file wins on duplicate ids."""
    merged: dict[str, dict] = {}
    paths = sorted((ROOT / "data" / "review").glob("external_audit_group*.json"))
    final = ROOT / "data" / "review" / "external_audit_final.json"
    if final.exists():
        paths.append(final)
    for path in paths:
        payload = json.loads(path.read_text(encoding="utf-8-sig"))
        for record in payload.get("records", []):
            merged[record["id"]] = record
    return [merged[key] for key in sorted(merged)]


EXTERNAL_RECORDS = load_external_audits()

APPLIED_PATH = ROOT / "data" / "review" / "external_audit_group1_applied.json"
APPLIED_FIELDS = (
    {record["id"]: sorted(record["fields"]) for record in json.loads(APPLIED_PATH.read_text(encoding="utf-8"))["records"]}
    if APPLIED_PATH.exists()
    else {}
)


def decision_for(candidate: dict) -> tuple[str, ...]:
    """Keep decision identity, but project current verified library fields."""
    result = raw_decision_for(candidate)
    target = LIBRARY_CURRENT.get(result[2])
    if target and result[1] in ("通过", "合并"):
        if target["review_status"] != "approved":
            return ("已归档", "补充资料", "", "", "", "", "未确认", result[7], "未核对", "关联书目本轮外核尚有未解冲突，暂不公开。 " + target.get("notes", ""))
        return (result[0], result[1], result[2], target.get("edition", result[3]), target["isbn"], target.get("translator", ""),
                f"编辑建议{target['age_min']}–{target['age_max']}岁", 
                result[7] + "；" + "; ".join(target["source_urls"]), result[8],
                result[9] + "；当前书库注记：" + target.get("notes", ""))
    return result


def style_sheet(sheet, widths: dict[int, float], freeze: str = "A2") -> None:
    sheet.freeze_panes = freeze
    sheet.auto_filter.ref = sheet.dimensions
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="244062")
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    for index, width in widths.items():
        sheet.column_dimensions[get_column_letter(index)].width = width
    sheet.row_dimensions[1].height = 32


def main() -> None:
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    candidates = data["candidates"]
    if len(candidates) != 162:
        raise SystemExit(f"Expected 162 candidates, found {len(candidates)}")

    enriched = []
    for candidate in candidates:
        score, tier, reason = priority(candidate)
        enriched.append({**candidate, "score": score, "tier": tier, "priority_reason": reason, "actions": actions(candidate)})
    enriched.sort(key=lambda row: (row["tier"], -row["score"], -row["mention_count"], row["title"]))

    headers = [
        "rank", "tier", "score", "candidate_id", "title", "platforms", "platform_count",
        "note_count", "comment_count", "mention_count", "age_hints", "signals",
        "existing_book_id", "source_url_count", "source_urls", "priority_reason",
        "review_actions", "human_status", "verified_title", "author", "illustrator",
        "translator", "publisher", "published_year", "isbn", "edition_or_series",
        "verified_age", "bibliographic_sources", "rights_status", "decision", "reviewer", "reviewed_at", "review_notes", "library_book_id",
    ]
    csv_rows = []
    library = json.loads((ROOT / "data" / "books.json").read_text(encoding="utf-8"))["books"]
    library_by_id = {book["id"]: book for book in library}
    for rank, row in enumerate(enriched, 1):
        status, decision, library_id, edition, isbn, translator, age, sources, rights, notes = decision_for(row)
        target = library_by_id.get(library_id, {})
        values = [
            rank, row["tier"], row["score"], row["candidate_id"], row["title"],
            join(row["platforms"]), len(row["platforms"]), row["note_count"],
            row["comment_count"], row["mention_count"], join(row["age_hints"]),
            join(row["signals"]), row["existing_book_id"] or "", len(row["source_urls"]),
            join(row["source_urls"]), row["priority_reason"], row["actions"],
            status, target.get("title", row["title"] if status == "已核对" else ""), target.get("author", ""), target.get("illustrator", ""),
            translator or target.get("translator", ""), target.get("publisher", ""), target.get("published_year", ""),
            isbn or target.get("isbn", ""), edition, age, sources, rights, decision,
            "XL" if status != "待审核" else "", TODAY if status != "待审核" else "", notes, library_id,
        ]
        csv_rows.append(values)

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(headers)
        writer.writerows(csv_rows)

    workbook = Workbook()
    guide = workbook.active
    guide.title = "使用说明"
    guide_rows = [
        ["小小书架 · 162 候选人工审核工作簿", "v13：收尾清单 1/4/5/6 定版后；v1–v12保留"],
        ["生成日期", datetime.now().astimezone().isoformat(timespec="seconds")],
        ["数据来源", "data/review/mediacrawler_candidates.json"],
        ["候选总数", len(candidates)],
        ["跨平台重复", sum(len(row["platforms"]) > 1 for row in candidates)],
        ["匹配现有书库", sum(bool(row["existing_book_id"]) for row in candidates)],
        ["缺可点击来源", sum(not row["source_urls"] for row in candidates)],
        ["缺年龄线索", sum(not row["age_hints"] for row in candidates)],
        ["结构化书目字段", "0/162（候选原表没有作者、ISBN、出版社、版本字段）"],
        ["A0", sum(row["tier"] == "A0" for row in enriched)],
        ["A1", sum(row["tier"] == "A1" for row in enriched)],
        ["A2", sum(row["tier"] == "A2" for row in enriched)],
        ["A3", sum(row["tier"] == "A3" for row in enriched)],
        ["", ""],
        ["审核顺序", "A0：跨平台重复、HANDOFF 优先书目、现有书库匹配；A1：高提及/负评/原创AI；A2：年龄或营销疑问；A3：常规候选。"],
        ["书目事实", "以出版社、图书馆目录、ISBN、Open Library 为 A 层来源；社交平台只作阅读体验线索。"],
        ["版本规则", "同书不同译本/出版社/ISBN 不混用；系列先确认具体册名和册数；英文原版字段不能直接当中文版字段。"],
        ["决策字段", "human_status 与 decision 使用下拉；A0–A3共162条均已形成决策；归档不等于出版物不存在。"],
        ["版权字段", "rights_status=可占位表示使用标题占位，不代表已取得封面授权。"],
        ["A0回填", "10条定版回填（4新增+6合并），2条归档待后续。"],
        ["A1回填", "63条：10条单册入库；20条排除；33条拆册/合并/补证归档。"],
        ["A2回填", "75条：58条单册入库；1条合并；2条排除；14条补证归档。"],
        ["A3回填", f"12条：{sum(decision_for(r)[1]=='通过' for r in enriched if r['tier']=='A3')}条单册入库；其余已说明缺项归档。"],
        ["库状态", f"{len(library)}条书目记录：{sum(b['review_status']=='approved' for b in library)} approved、{sum(b['review_status']=='pending' for b in library)} pending；pending不进入books.js。"],
        ["证据等级", "A=算术校验/官网；B=可靠书目页；B-=单一可靠来源；搜索摘要不作事实。"], 
        ["证据边界", "Evidence 工作表含 B 层平台片段，仅用于本地人工复核；公开仓库或公开报告不要复制这些片段。外部复核支持的字段见 External Audit，不将partial当完整版权页核实。"],
        ["外部复核覆盖", f"External Audit 共 {len(EXTERNAL_RECORDS)} 条（已合并的 group 文件），对应全库 {len(library)} 条；未覆盖书目只保留本地一致性结论，不冒充外部重验。"],
        ["", ""],
        ["工作表", "Review Queue=全部候选；Cross-platform=6个跨平台候选；Priority 8=交接优先书目；Existing Matches=现有书库匹配；Research Leads=11条核查线索；Risk Triage=风险动作；Library Changes=现有书库修复与新增；Evidence=本地采集证据。"],
    ]
    for row in guide_rows:
        guide.append(row)
    guide.column_dimensions["A"].width = 24
    guide.column_dimensions["B"].width = 110
    for cell in guide[1]:
        cell.font = Font(bold=True, size=14, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="244062")
    for row in guide.iter_rows():
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    guide.freeze_panes = "A2"

    queue = workbook.create_sheet("Review Queue")
    queue.append(headers)
    for values in csv_rows:
        queue.append(values)
    widths = {
        1: 7, 2: 7, 3: 8, 4: 28, 5: 30, 6: 18, 7: 10, 8: 10, 9: 11,
        10: 11, 11: 18, 12: 34, 13: 28, 14: 12, 15: 55, 16: 42, 17: 58,
        18: 14, 19: 28, 20: 22, 21: 22, 22: 22, 23: 24, 24: 14, 25: 20,
        26: 30, 27: 18, 28: 55, 29: 16, 30: 16, 31: 16, 32: 20, 33: 50, 34: 30,
    }
    style_sheet(queue, widths, "F2")
    status_validation = DataValidation(type="list", formula1='"待审核,审核中,已核对,已归档"', allow_blank=False)
    decision_validation = DataValidation(type="list", formula1='"待审核,通过,补充资料,排除,合并"', allow_blank=False)
    rights_validation = DataValidation(type="list", formula1='"未核对,可占位,已授权,需替换"', allow_blank=False)
    queue.add_data_validation(status_validation)
    queue.add_data_validation(decision_validation)
    queue.add_data_validation(rights_validation)
    status_validation.add(f"R2:R{queue.max_row}")
    decision_validation.add(f"AD2:AD{queue.max_row}")
    rights_validation.add(f"AC2:AC{queue.max_row}")

    def subset_sheet(name: str, rows: list[dict], columns: list[tuple[str, object]], widths: dict[int, float]) -> None:
        sheet = workbook.create_sheet(name)
        sheet.append([label for label, _ in columns])
        for row in rows:
            sheet.append([getter(row) for _, getter in columns])
        style_sheet(sheet, widths, "A2")

    cross = [row for row in enriched if len(row["platforms"]) > 1]
    subset_sheet(
        "Cross-platform", cross,
        [
            ("tier", lambda r: r["tier"]), ("score", lambda r: r["score"]),
            ("candidate_id", lambda r: r["candidate_id"]), ("title", lambda r: r["title"]),
            ("platforms", lambda r: join(r["platforms"])), ("note_count", lambda r: r["note_count"]),
            ("comment_count", lambda r: r["comment_count"]), ("age_hints", lambda r: join(r["age_hints"])),
            ("signals", lambda r: join(r["signals"])), ("existing_book_id", lambda r: r["existing_book_id"] or ""),
            ("source_urls", lambda r: join(r["source_urls"])), ("review_actions", lambda r: r["actions"]),
            ("library_book_id", lambda r: decision_for(r)[2]), ("decision", lambda r: decision_for(r)[1]),
            ("verified_isbn", lambda r: decision_for(r)[4]), ("notes", lambda r: decision_for(r)[9]),
        ],
        {1: 7, 2: 8, 3: 28, 4: 28, 5: 18, 6: 10, 7: 11, 8: 18, 9: 34, 10: 28, 11: 60, 12: 60, 13: 30, 14: 16, 15: 22, 16: 60},
    )
    priority_order = [
        "抱抱", "猜猜我有多爱你", "好饿的毛毛虫", "波西和皮普",
        "妈妈买绿豆", "爷爷一定有办法", "蚂蚁和西瓜", "田鼠阿佛",
    ]
    priority_rows = sorted(
        [row for row in enriched if row["title"] in PRIORITY_8],
        key=lambda row: priority_order.index(row["title"]),
    )
    subset_sheet(
        "Priority 8", priority_rows,
        [
            ("tier", lambda r: r["tier"]), ("score", lambda r: r["score"]),
            ("candidate_id", lambda r: r["candidate_id"]), ("title", lambda r: r["title"]),
            ("platforms", lambda r: join(r["platforms"])), ("mention_count", lambda r: r["mention_count"]),
            ("age_hints", lambda r: join(r["age_hints"])), ("signals", lambda r: join(r["signals"])),
            ("existing_book_id", lambda r: r["existing_book_id"] or ""),
            ("source_urls", lambda r: join(r["source_urls"])), ("review_actions", lambda r: r["actions"]),
        ],
        {1: 7, 2: 8, 3: 28, 4: 28, 5: 18, 6: 11, 7: 18, 8: 34, 9: 28, 10: 60, 11: 60},
    )
    existing_rows = [row for row in enriched if row["existing_book_id"]]
    subset_sheet(
        "Existing Matches", existing_rows,
        [
            ("candidate_id", lambda r: r["candidate_id"]), ("title", lambda r: r["title"]),
            ("existing_book_id", lambda r: r["existing_book_id"]), ("platforms", lambda r: join(r["platforms"])),
            ("mention_count", lambda r: r["mention_count"]), ("age_hints", lambda r: join(r["age_hints"])),
            ("signals", lambda r: join(r["signals"])), ("source_urls", lambda r: join(r["source_urls"])),
            ("review_actions", lambda r: r["actions"]),
        ],
        {1: 28, 2: 28, 3: 30, 4: 18, 5: 11, 6: 18, 7: 34, 8: 60, 9: 65},
    )
    library_changes = [
        {"id": book["id"], "title": book["title"], "status": book["review_status"],
         "publisher": book.get("publisher", ""), "year": book.get("published_year", 0),
         "isbn": book.get("isbn", ""), "edition": book.get("edition", ""),
         "notes": book.get("notes", ""), "sources": "; ".join(book.get("source_urls", []))}
        for book in library
        if book.get("notes") or book.get("source_type") == "cross_platform_review"
    ]
    subset_sheet(
        "Library Changes", library_changes,
        [
            ("id", lambda r: r["id"]), ("title", lambda r: r["title"]), ("status", lambda r: r["status"]),
            ("publisher", lambda r: r["publisher"]), ("year", lambda r: r["year"]),
            ("isbn", lambda r: r["isbn"]), ("edition", lambda r: r["edition"]),
            ("notes", lambda r: r["notes"]), ("sources", lambda r: r["sources"]),
        ],
        {1: 30, 2: 30, 3: 14, 4: 26, 5: 10, 6: 22, 7: 48, 8: 80, 9: 80},
    )
    subset_sheet(
        "Research Leads", RESEARCH_LEADS,
        [
            ("title", lambda r: r["title"]), ("candidate_id", lambda r: r["candidate_id"]),
            ("batch", lambda r: r["batch"]), ("recommendation", lambda r: r["recommendation"]),
            ("recommended_version", lambda r: r["version"]), ("isbn", lambda r: r["isbn"]),
            ("translator", lambda r: r["translator"]), ("age", lambda r: r["age"]),
            ("key_issue", lambda r: r["issue"]), ("bibliographic_sources", lambda r: r["sources"]),
        ],
        {1: 24, 2: 28, 3: 34, 4: 18, 5: 42, 6: 42, 7: 30, 8: 34, 9: 55, 10: 75},
    )
    subset_sheet(
        "Risk Triage", enriched,
        [
            ("tier", lambda r: r["tier"]), ("score", lambda r: r["score"]),
            ("candidate_id", lambda r: r["candidate_id"]), ("title", lambda r: r["title"]),
            ("platforms", lambda r: join(r["platforms"])), ("signals", lambda r: join(r["signals"])),
            ("age_hints", lambda r: join(r["age_hints"])), ("priority_reason", lambda r: r["priority_reason"]),
            ("review_actions", lambda r: r["actions"]),
        ],
        {1: 7, 2: 8, 3: 28, 4: 30, 5: 18, 6: 38, 7: 18, 8: 45, 9: 75},
    )
    subset_sheet(
        "Evidence", enriched,
        [
            ("candidate_id", lambda r: r["candidate_id"]), ("title", lambda r: r["title"]),
            ("platforms", lambda r: join(r["platforms"])), ("source_keywords", lambda r: join(r["source_keywords"])),
            ("source_note_ids", lambda r: join(r["source_note_ids"])), ("source_urls", lambda r: join(r["source_urls"])),
            ("sample_context", lambda r: "\n---\n".join(r["sample_context"])),
            ("captured_at", lambda r: r["captured_at"]),
        ],
        {1: 28, 2: 30, 3: 18, 4: 38, 5: 45, 6: 60, 7: 110, 8: 34},
    )

    external_records = EXTERNAL_RECORDS
    external = workbook.create_sheet("External Audit")
    external.append(["id", "title", "library_status", "external_status", "applied_fields", "checked_fields", "actual_source_urls", "evidence", "unresolved_fields"])
    for record in external_records:
        book = library_by_id.get(record["id"], {})
        external.append([record["id"], book.get("title", ""), book.get("review_status", ""), record.get("status", ""),
                         "; ".join(APPLIED_FIELDS.get(record["id"], [])),
                         "; ".join(record.get("checked_fields", [])), "; ".join(record.get("actual_source_urls", [])),
                         record.get("evidence", ""), "; ".join(record.get("unresolved_fields", []))])
    style_sheet(external, {1: 30, 2: 30, 3: 16, 4: 20, 5: 34, 6: 40, 7: 75, 8: 85, 9: 45})

    workbook.save(OUT_XLSX)

    # Reopen and verify the deliverable rather than trusting the write.
    check = Workbook()
    check = __import__("openpyxl").load_workbook(OUT_XLSX, read_only=True, data_only=False)
    assert check.sheetnames == ["使用说明", "Review Queue", "Cross-platform", "Priority 8", "Existing Matches", "Library Changes", "Research Leads", "Risk Triage", "Evidence", "External Audit"]
    assert check["Review Queue"].max_row == 163
    assert check["Review Queue"].max_column == 34
    assert check["Cross-platform"].max_row == 7
    assert check["Priority 8"].max_row == 9
    assert check["Existing Matches"].max_row == 7
    assert check["Research Leads"].max_row == 12
    assert check["Evidence"].max_row == 163
    check.close()

    print(f"OK: {len(candidates)} candidates")
    print(OUT_XLSX)
    print(OUT_CSV)


if __name__ == "__main__":
    main()
