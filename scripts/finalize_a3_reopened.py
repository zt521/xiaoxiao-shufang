#!/usr/bin/env python3
"""Finalize the A3 reopening plan: record the six deferrals and align edition wording
with the independent verification report before anything is written to books.json.

Idempotent. Writes only data/review/a3_reopened_adoptions.json.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "data" / "review"
PLAN = R / "a3_reopened_adoptions.json"

DEFERRED = [
    {
        "candidate_id": "mc-我真的很棒",
        "source_urls": [
            "https://www.sanmin.com.tw/product/index/012848183",
            "http://www.tsxcfw.com/bookshow.asp?id=2634952",
            "https://www.sanmin.com.tw/product/index/000432338",
            "https://www.buybook.tw/book-0010294094.htm",
            "http://www.queshu.com/book/45148444/",
            "https://www.sanmin.com.tw/product/index/015962642",
        ],
        "reason": (
            "重开后仍无法把本地小象/小蚂蚁/苹果情节与任一正式单册串起来。"
            "实际打开的同名页均为异书：化工社《我真的很棒：发现自我价值，建立自信》"
            "（桑德斯文、里昂图、ISBN9787122434050）写分心小女孩；另有父子小象版。"
            "两者都不能替换本候选，浙江摄影苇叶版只是未排除线索。"
            "缺候选对应的文图责任者、出版社、年份、ISBN、版次及内页情节。"
        ),
    },
    {
        "candidate_id": "mc-暴躁的小火柴",
        "source_urls": ["https://www.bs178.com/s-1-51ec6dcade6ef2d2/"],
        "reason": (
            "重开只取得第三方转载的图书馆活动文（网页自标来源华阴市图书馆），"
            "叙述讲读《暴躁的小火柴》且小火柴从易怒到学会平静，不构成正式编目或商品书目；"
            "检索到的同名小说站与社媒分析页混入无关内容，不能作出版证据。"
            "缺正式出版社、ISBN、文图译者、出版时间与单册内页；不据此断言AI或作品不存在。"
        ),
    },
    {
        "candidate_id": "mc-沉迷于手机的小猴子",
        "source_urls": ["https://www.xiaohongshu.com/explore/68c661fa000000001d02c88a"],
        "reason": (
            "本轮重开未覆盖该候选，沿用A3归档结论：只有平台故事梗概，"
            "未取得正式出版页；缺作者、出版社、ISBN与授权线索，不推断AI或出版物不存在。"
            "需补版权页或正式书目后重审。"
        ),
    },
    {
        "candidate_id": "mc-献给了不起的妈妈",
        "source_urls": ["https://www.bilibili.com/video/av341403439"],
        "reason": (
            "本轮重开未覆盖该候选，沿用A3归档结论：母亲节亲子共读视频题名不能唯一识别书目；"
            "缺作者、出版社、ISBN与简体译本信息。需补正式单册页后重审。"
        ),
    },
    {
        "candidate_id": "mc-被欺负了可以打回去吗",
        "source_urls": ["https://www.xiaohongshu.com/explore/6a9425390000000020030f28"],
        "reason": (
            "本轮重开未覆盖该候选，沿用A3归档结论：平台绘本动画标题不能替代正式书目；"
            "缺作者、出版社、ISBN与原文。复审须确认安全求助边界，不依据摘要定内容。"
        ),
    },
    {
        "candidate_id": "mc-谁吃了我的苹果",
        "source_urls": ["https://www.bilibili.com/video/av402051134"],
        "reason": (
            "本轮重开未覆盖该候选，沿用A3归档结论：动物尾巴是内容线索，"
            "但未锁定作者、出版社、译者、ISBN；不能把同名书或相似科普书硬配。"
            "需补正式单册页后重审。"
        ),
    },
]

EDITION = {
    "a3-farm-sounds": "2019-01 简体中文；奇妙发声书；精装14页单册；出版社商品记录版次1/印次1，非版权页核实",
    "a3-i-like-myself": "2018-11 简体中文平装单册；青蛙弗洛格的成长故事；数字版次及印次未核",
    "a3-i-am-a-cat": "2021 简体中文；精装单册；三民书目标一版，非版权页核实；月日、页数、印次未核",
    "a3-my-lucky-day": "2016-05 简体中文商品记录；精装28页单册；数字版次及印次未规范核实",
    "a3-where-is-my-tooth": "2024-01 简体中文原创；时代原创图画书；精装单册；版次及印次未核",
}


def main() -> None:
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    assert len(plan["records"]) == 5, "expect five adopted records"
    plan["deferred"] = DEFERRED
    for record in plan["records"]:
        book = record["book"]
        book.pop("edition_number", None)
        assert book["id"] in EDITION
        book["edition"] = EDITION[book["id"]]
    assert len(plan["records"]) + len(plan["deferred"]) == 11
    ids = [r["candidate_id"] for r in plan["records"] + plan["deferred"]]
    assert len(set(ids)) == 11
    PLAN.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("OK: 5 records + 6 deferred; edition wording aligned; edition_number removed")


if __name__ == "__main__":
    main()
