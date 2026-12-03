#!/usr/bin/env python3
"""Query Douban's subject-suggest index for every A2 title."""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

TITLES = [
    "小红小黑", "晚安月亮", "小王子", "世界从哪里来", "100层的房子", "it's raining today",
    "我从哪里来", "大卫不可以", "太阳公公笑哈哈", "小宝宝", "打开伞", "小王子 纯美珍藏绘本",
    "糟糕身上长条纹了", "See Touch Feel", "世界有多大", "爱吃零食的小猪", "嘟嘟嘟嘟坐巴士",
    "嘿有一个洞", "地球之外有什么", "如果动物有钱了", "孩子读得懂的财商启蒙", "小兔子学花钱",
    "小狮子很害羞", "小鸡鸡的故事", "我不跟你走", "我们的太空", "我们的身体", "我有一个想法",
    "我爱幼儿园", "独一无二的你", "世界上最棒的礼物", "按时睡觉的小鸭子", "谁咬了我的大饼",
    "100层的巴士", "七彩下雨天", "你为什么不开花", "出门之前", "勇敢小火车卡尔的特别任务",
    "千变万化的手", "古纳什小兔", "团圆", "大脚丫游巴黎", "如果我是一只香蕉", "妈妈发火了",
    "小仙女艾丽斯", "小火车头做到了", "帕拉帕拉山的妖怪", "带着月亮去散步", "形状游戏",
    "彩虹色的花", "快乐的光脚丫先生", "我变成一只喷火龙了", "我爱洗澡", "我的奶奶住在古里古怪镇",
    "我的情绪小怪兽", "我的神奇马桶", "把坏脾气收起来", "早起的一天", "月亮你好吗", "月亮的味道",
    "永远永远在一起", "爱哭公主", "爱打嗝的斑马", "爷爷是个笨小孩", "牙齿大街的新鲜事",
    "狮子爸爸的茶会", "生气王子", "皮肤国的大麻烦", "神奇糖果店", "第一次上街买东西",
    "艾玛找回泰迪熊", "西兰花先生的理发店", "阿秋和阿狐", "鸭子农夫", "鸭子开车记",
]

OUT = Path(__file__).resolve().parents[1] / "data" / "review" / "a2_douban_suggest.json"


def main() -> None:
    result = {}
    for title in TITLES:
        query = urllib.parse.quote(title)
        request = urllib.request.Request(
            "https://book.douban.com/j/subject_suggest?q=" + query,
            headers={"User-Agent": "Mozilla/5.0"},
        )
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                result[title] = json.loads(response.read().decode("utf-8"))
        except Exception as exc:  # keep the audit moving; record the failure
            result[title] = {"error": str(exc)}
        time.sleep(0.25)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK:{ len(result)} titles ->{ OUT}")


if __name__ == "__main__":
    main()
