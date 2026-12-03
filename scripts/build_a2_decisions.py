#!/usr/bin/env python3
"""Build the complete 75-row A2 decision map for the review workbook."""
from __future__ import annotations

import json
from pathlib import Path
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
BOOKS = json.loads((ROOT / "data" / "books.json").read_text(encoding="utf-8"))["books"]
BY_ID ={ book["id"]: book for book in BOOKS}
WORKBOOK = ROOT / "data" / "review" / "manual_review_2026-12-03_v3.xlsx"
OUT = ROOT / "data" / "review" / "a2_decisions.json"

ADD = {
    "mc-世界从哪里来": "a2-36242679", "mc-100层的房子": "a2-4753975",
    "mc-大卫不可以": "a2-2117871", "mc-太阳公公笑哈哈": "a2-6785991",
    "mc-打开伞": "a2-26277553", "mc-糟糕身上长条纹了": "a2-6042356",
    "mc-嘟嘟嘟嘟坐巴士": "a2-36522004", "mc-嘿有一个洞": "a2-36610257",
    "mc-地球之外有什么": "a2-36242680", "mc-小兔子学花钱": "a2-34970850",
    "mc-小鸡鸡的故事": "a2-10546116", "mc-我们的太空": "a2-27017234",
    "mc-我们的身体": "a2-10831090", "mc-我有一个想法": "a2-30445412",
    "mc-我爱幼儿园": "a2-10809718", "mc-独一无二的你": "a2-21318865",
    "mc-世界上最棒的礼物": "a2-34782065", "mc-谁咬了我的大饼": "a2-35611276",
    "mc-100层的巴士": "a2-25767901", "mc-七彩下雨天": "a2-4874114",
    "mc-你为什么不开花": "a2-30258477", "mc-出门之前": "a2-24847432",
    "mc-勇敢小火车卡尔的特别任务": "a2-27157143", "mc-千变万化的手": "a2-26816453",
    "mc-古纳什小兔": "a2-5257488", "mc-团圆": "a2-3040952",
    "mc-大脚丫游巴黎": "a2-10527092", "mc-如果我是一只香蕉": "a2-27160908",
    "mc-妈妈发火了": "a2-14267763", "mc-小仙女艾丽斯": "a2-5346688",
    "mc-小火车头做到了": "a2-25882862", "mc-帕拉帕拉山的妖怪": "a2-30437115",
    "mc-带着月亮去散步": "a2-26438446", "mc-形状游戏": "a2-4265920",
    "mc-彩虹色的花": "a2-1436584", "mc-快乐的光脚丫先生": "a2-34494132",
    "mc-我变成一只喷火龙了": "a2-27000118", "mc-我爱洗澡": "a2-3210727",
    "mc-我的奶奶住在古里古怪镇": "a2-35599609", "mc-我的情绪小怪兽": "a2-30156169",
    "mc-我的神奇马桶": "a2-26678937", "mc-把坏脾气收起来": "a2-30206661",
    "mc-月亮你好吗": "a2-2340081", "mc-月亮的味道": "a2-1959287",
    "mc-永远永远在一起": "a2-34840225", "mc-爱哭公主": "a2-26933643",
    "mc-爱打嗝的斑马": "a2-21340176", "mc-爷爷是个笨小孩": "a2-35726015",
    "mc-牙齿大街的新鲜事": "a2-6127333", "mc-狮子爸爸的茶会": "a2-26666261",
    "mc-生气王子": "a2-26933649", "mc-皮肤国的大麻烦": "a2-36328334",
    "mc-神奇糖果店": "a2-25962540", "mc-第一次上街买东西": "a2-25835053",
    "mc-西兰花先生的理发店": "a2-35283087", "mc-阿秋和阿狐": "a2-3211056",
    "mc-鸭子农夫": "a2-2193721", "mc-鸭子开车记": "a2-27125527",
}

MERGE = {"mc-晚安月亮": "goodnight-moon"}

EXCLUDE = {
    "mc-小王子": "文字版长篇童话，超0–6岁，不是低幼绘本。",
    "mc-小王子-纯美珍藏绘本": "虽为绘本形态，文本仍是《小王子》全书，超0–6岁。",
}

DEFER = {
    "mc-小红小黑": "豆瓣无记录；近似书《小红和小黑》与来源0–1岁语境不符，题名/版本未锁定。",
    "mc-it-srainingtoday": "只有英文题名，未证明存在简体中文版。",
    "mc-我从哪里来": "同名两书，性教育绘本具体版本/ISBN未核，暂不定版。",
    "mc-小宝宝": "题名过于通用，豆瓣无唯一绘本版本。",
    "mc-SeeTouchFeel": "只有英文原版，无简体中文版ISBN/出版社。",
    "mc-世界有多大": "豆瓣无同名绘本，疑为自媒体原创，未确认正式出版。",
    "mc-爱吃零食的小猪": "豆瓣无条目，无出版社/ISBN，疑为自制或未出版内容。",
    "mc-如果动物有钱了": "核实为8册套装，不能按单册结构直接入库。",
    "mc-孩子读得懂的财商启蒙": "ISBN对应8册套装，分册与版权页年份未齐。",
    "mc-小狮子很害羞": "双语单册与品格养成套装两版并存，ISBN未锁定。",
    "mc-我不跟你走": "德版2册套装与王落单册两版并存，未定版。",
    "mc-按时睡觉的小鸭子": "豆瓣/电商均无同名书，只有短视频故事，缺版权页。",
    "mc-早起的一天": "豆瓣条目可定位但正文403，ISBN未取得，按补证归档。",
    "mc-艾玛找回泰迪熊": "条目指向双语+贴纸活动版，需确认是否存在纯绘本版。",
}


def main() -> None:
    workbook = load_workbook(WORKBOOK, read_only=True, data_only=False)
    rows = list(workbook["Review Queue"].iter_rows(values_only=True))
    a2_ids ={ row[3] for row in rows[1:] if row[1] == "A2"}
    workbook.close()
    all_ids = set(ADD) | set(MERGE) | set(EXCLUDE) | set(DEFER)
    if all_ids != a2_ids:
        raise SystemExit("A2 map mismatch; missing=" + str(sorted(a2_ids - all_ids)) + " extra=" + str(sorted(all_ids - a2_ids)))
    result = {}
    for candidate, book_id in ADD.items():
        book = BY_ID[book_id]
        age = f"编辑建议{book['age_min']}–{book['age_max']}岁"
        result[candidate] = ["已核对", "通过", book_id, book["edition"], book["isbn"],
                             book.get("translator", ""), age, "B：豆瓣", "可占位", book["notes"]]
    for candidate, book_id in MERGE.items():
        book = BY_ID[book_id]
        result[candidate] = ["已核对", "合并", book_id, book["edition"], book["isbn"],
                             book.get("translator", ""), f"编辑建议{book['age_min']}–{book['age_max']}岁",
                             "B：豆瓣+OL", "可占位", "与现有记录同书同版，合并，不新增。"]
    for candidate, note in EXCLUDE.items():
        result[candidate] = ["已归档", "排除", "", "", "", "", "", "不纳入0–6岁公共书库", "未核对", note]
    for candidate, note in DEFER.items():
        result[candidate] = ["已归档", "补充资料", "", "", "", "", "", "需补A层书目与具体版本", "未核对", note]
    if len(result) != 75:
        raise SystemExit("Expected 75 decisions, got " + str(len(result)))
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("OK: " + str(len(result)) + " A2 decisions; add=" + str(len(ADD)) + " merge=" + str(len(MERGE)) + " exclude=" + str(len(EXCLUDE)) + " defer=" + str(len(DEFER)))


if __name__ == "__main__":
    main()
