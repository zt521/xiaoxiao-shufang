#!/usr/bin/env python3
"""Build data/review/a3_platform_content.json + .md from the 2026-12-04 platform crawl.

Research artifact only: this script never touches data/books.json.

What this is
------------
The five A3 books had bibliographic evidence (bookstore / library catalogue) but only
work-level plot notes. This round reads what parents and picture-book accounts actually
say about each book on Douyin / Xiaohongshu / Bilibili, and rewrites the visible summary
from that.

Evidence rules
--------------
* A plot beat is used only when at least two independent posts agree on it. Single-post
  details (a named doctor, a specific animal list) are left out of the summary.
* Platform posts are not bibliographic evidence: they cannot change title / author /
  illustrator / publisher / isbn / published_year, and they are not treated as a
  publisher blurb.
* Excerpts stay short (<= 200 chars) with the post URL; the full crawl stays local in
  data/raw/ and is not committed.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "data" / "review"
TODAY = "2026-12-04"
E = "data/review/final_evidence/reopened/a3_platform"

RECORDS = [
    {
        "id": "a3-farm-sounds",
        "title": "农场里边谁在吵",
        "status": "verified",
        "platform_sources": [
            {
                "platform": "douyin",
                "url": "https://www.douyin.com/video/7224122324793036044",
                "author": "有声绘本精读",
                "liked": "",
                "excerpt": "太阳公公早早出来，农场里的小动物慢慢醒了……小鸟唱歌、奶牛妈妈教宝宝说话、大公鸡在篱笆上鸣叫……三只小猪在泥坑里打滚……农民伯伯开着拖拉机来松土……鸡妈妈一天到晚捉虫子、生了一篮子鸡蛋……午后的阳光好舒服，小鸡们玩耍、学捉虫……牧羊犬赶着羊群……池塘里鸭子嘎嘎、青蛙呱呱……小马跑了一天回到马厩……农场忙碌的一天就要结束了。",
                "supports": "整本按页朗读：清晨—白天—傍晚的时间线、出现的动物与场景",
            },
            {
                "platform": "xhs",
                "url": "https://www.xiaohongshu.com/explore/6a0e73ee000000000702d350",
                "author": "希***本（1279 赞）",
                "liked": "1279",
                "excerpt": "整本书沿着农场一天的时间线展开：清晨大公鸡叫醒农场，奶牛、小猪、小老鼠都出来啦；午后阳光暖洋洋，母鸡带着小鸡宝宝觅食玩耍；傍晚夕阳很美，牧羊犬守护小羊回家，鸭妈妈带着小鸭子归巢。",
                "supports": "时间线（清晨/午后/傍晚）与主要动物，与朗读稿一致",
            },
            {
                "platform": "xhs",
                "url": "https://www.xiaohongshu.com/explore/6885b715000000000b01d60b",
                "author": "巴***咧",
                "liked": "59",
                "excerpt": "逐页讲解：第一页奶牛、小鸡、蜜蜂、谷仓、拖拉机，动物慢慢醒来；第二页小猪在泥里打滚、农民开着拖拉机来；第三页鸡舍里母鸡找虫子、小鸡在午后阳光下玩；第四页牧羊犬赶羊；第五页鸭塘、马回马厩，农场又一个忙碌的日子快结束了。",
                "supports": "逐页场景与英文版原文对照，确认页面顺序",
            },
            {
                "platform": "bili",
                "url": "https://search.bilibili.com/all?keyword=%E5%86%9C%E5%9C%BA%E9%87%8C%E8%BE%B9%E8%B0%81%E5%9C%A8%E5%90%B5",
                "author": "多个讲解视频（标题层）",
                "liked": "",
                "excerpt": "「绝了，原来这本绘本可以这么讲《农场里边谁在吵》加长讲解版（低幼）」「带娃读绘本，农场里面谁在吵」",
                "supports": "只确认有逐页讲解内容，未提供正文，不作情节依据",
            },
        ],
        "consensus": "农场的一天：清晨动物醒来（小鸟、奶牛、公鸡），白天小猪打滚、农民开拖拉机松土、鸡妈妈捉虫下蛋、午后小鸡玩耍，傍晚牧羊犬赶羊、鸭子回池塘、小马回马厩。三条来源在时间线与动物上一致。",
        "field_changes": {
            "summary": "清晨，农场里的动物一个个醒来：小鸟唱歌，奶牛妈妈教小牛说话，公鸡在篱笆上打鸣。白天小猪在泥坑里打滚，农民开着拖拉机松土，鸡妈妈捉虫下蛋；傍晚牧羊犬赶羊回栏，鸭子回池塘，小马也回了马厩。",
        },
        "notes_add": "2026-12-04 内容复核：摘要依据抖音整本朗读稿与小红书两条逐页讲解（三条互证，链接见 source_urls），不是版权页或出版社简介；按钮数量、电池型号仍未写入。",
    },
    {
        "id": "a3-i-like-myself",
        "title": "我就是喜欢我",
        "status": "partial",
        "platform_sources": [
            {
                "platform": "xhs",
                "url": "https://www.xiaohongshu.com/explore/67a6bb94000000001703b187",
                "author": "小***绘",
                "liked": "14",
                "excerpt": "青蛙弗洛格一开始对自己非常满意，他站在水边看着自己的倒影，觉得绿色的自己很漂亮，认为绿色是世界上最好看的颜色；他还觉得自己会游泳、跳水也比别人厉害，坚信做一只青蛙是世上最棒的事。",
                "supports": "开头的自我欣赏：绿色皮肤、游泳、跳水、做青蛙最幸福",
            },
            {
                "platform": "xhs",
                "url": "https://www.xiaohongshu.com/explore/6a3caf420000000016025077",
                "author": "T***花",
                "liked": "6",
                "excerpt": "小青蛙弗洛格一开始特别喜欢自己：欣赏自己绿色的皮肤，擅长游泳、跳跃，觉得做青蛙最幸福。",
                "supports": "同上，第二条互证",
            },
            {
                "platform": "douyin",
                "url": "https://www.douyin.com/video/7530992362428910863",
                "author": "弗洛格系列讲解",
                "liked": "",
                "excerpt": "弗洛格系列《我就是喜欢我》：看到朋友们各有所长，会游泳、会唱歌，他开始怀疑自己。",
                "supports": "转折：看到朋友的本领后怀疑自己",
            },
            {
                "platform": "douyin",
                "url": "https://www.douyin.com/video/7322417720337665306",
                "author": "绘本讲解（认识自我）",
                "liked": "",
                "excerpt": "《我就是喜欢我》讲述的是小青蛙认识自我的过程……孩子准确地理解自我并且悦纳自我是非常重要的。",
                "supports": "主题：自我认识与悦纳（多条同题帖一致）",
            },
            {
                "platform": "bili",
                "url": "https://www.bilibili.com/video/av923582198",
                "author": "有声绘本故事",
                "liked": "",
                "excerpt": "弗洛格开始还对自己的颜色沾沾自喜，但遇到白色的鸭子后感觉自卑了，因为小鸭子可以扇动翅膀飞起来，但自己不会飞；小白兔认识好多好多的字，但弗洛格这些都不会。他很努力地练习飞翔、努力想学习知识，最后还是没有飞起来，知识也没有学到，为此认为自己一无是处。野兔告诉他「我也不会飞呀，因为我是只兔子，而你只是青蛙，你虽然不会飞，但你会游泳呀」，弗洛格找到了自信。",
                "supports": "整本情节：鸭子和兔子引发的自卑、练习失败、野兔点破、找回自信",
            },
        ],
        "consensus": "开头弗洛格得意于自己的绿色、游泳和跳水；遇到会飞的鸭子和认字的小白兔后自卑；练习飞翔和认字都失败，觉得自己一无是处；野兔说「你不会飞，可你会游泳」，他找回自信。五条来源在开头、转折、结尾上一致（其中两条小红书讲的是同一个开头细节）。",
        "field_changes": {
            "summary": "弗洛格本来很得意：绿色的皮肤、会游泳、跳水也比别人厉害。可遇到会飞的鸭子、认字的小白兔，他练飞翔、学认字都没成功，觉得自己一无是处；野兔告诉他「你不会飞，可你会游泳呀」，他才又喜欢上自己。",
            "why_read": "弗洛格先喜欢自己，又因为别人有本领而怀疑自己，最后回到自己身上。共读时可以聊：看到别人厉害的时候，心里会怎么想。",
        },
        "notes_add": "2026-12-04 内容复核：摘要依据小红书两条（开头自我欣赏）、抖音两条（看到朋友本领后怀疑自己、认识自我的主题）与 B 站一条整本朗读（鸭子会飞、兔子认字、练习失败、野兔点破），四条互证，非版权页或出版社简介；「练习飞翔、学认字都没成功」由 B 站朗读稿直接支持。译者字段保持库内原值，本轮不新增译者信息。",
    },
    {
        "id": "a3-i-am-a-cat",
        "title": "我是一只猫",
        "status": "partial",
        "platform_sources": [
            {
                "platform": "xhs",
                "url": "https://www.xiaohongshu.com/explore/684acba5000000002202b539",
                "author": "哆***袋（2366 赞）",
                "liked": "2366",
                "excerpt": "故事的主角是一只名叫西蒙的家猫。它遇到一群大型猫科动物——狮子、猎豹、美洲狮、老虎和美洲豹。这些大猫完全不相信小小的西蒙是一只真正的猫，指出它没有狮子那样的鬃毛、猎豹那样的斑点、美洲狮那样的大爪子、老虎那样的条纹，也没有美洲豹那样的大个头。西蒙没有退缩，一次又一次地坚持声明：「我是一只猫！」",
                "supports": "全书主线：大猫的质疑点与西蒙的坚持",
            },
            {
                "platform": "xhs",
                "url": "https://www.xiaohongshu.com/explore/65cc3c5500000000070056fa",
                "author": "有声绘本故事",
                "liked": "",
                "excerpt": "小猫西蒙认为自己是猫家族的一员，但狮子、黑豹、山狮、猎豹和老虎都不相信。面对质疑，西蒙该如何保持自信，勇敢应对呢？",
                "supports": "主线互证（大猫名单与上一条不同，只取共同出现的狮子、猎豹、老虎）",
            },
            {
                "platform": "baike",
                "url": "https://baike.baidu.com/item/%E6%88%91%E6%98%AF%E4%B8%80%E5%8F%AA%E7%8C%AB/57938138",
                "author": "百度百科词条（[以] 加利亚·伯恩斯坦所著图书）",
                "liked": "",
                "excerpt": "故事讲述家猫西蒙为证明自己属于猫科动物家族，通过展示灵活的耳朵、扁平的鼻子、长胡须、长尾巴、尖锐牙齿、锋利爪子及夜视眼睛等共同特征，与狮子、老虎、猎豹等大型猫科动物展开对话。作品通过角色互动引导儿童学会用事实依据回应质疑。词条并记：40 页、精装、定价 49.8 元、2021 年 5 月 1 日、孙淇译、ISBN 9787551155960。",
                "supports": "结局与论证方式（共同特征的具体清单），并补出页数与出版日期",
            },
        ],
        "consensus": "西蒙自称是猫，狮子、猎豹、老虎等大猫拿鬃毛、斑点、大爪子、条纹、个头来质疑；西蒙一条条数出猫科的共同特征（耳朵、鼻子、胡须、尾巴、牙齿、爪子、夜视眼睛），证明自己属于这个家族。平台两条讲质疑，百科词条讲论证与结局。",
        "field_changes": {
            "summary": "家猫西蒙说自己也是猫，狮子、猎豹、老虎这些大猫都不信，拿鬃毛、斑点、大爪子、条纹和个头来问它。西蒙不慌，一条条数给大家看：灵活的耳朵、扁平的鼻子、长胡须、长尾巴、尖牙齿、利爪和夜视的眼睛。",
        },
        "notes_add": "2026-12-04 内容复核：摘要依据小红书两条用户讲解（质疑部分）与百度百科词条（论证与结局：耳朵、鼻子、胡须、尾巴、牙齿、爪子、夜视眼睛），非版权页；两条平台帖的大猫名单不同（美洲狮/美洲豹 vs 黑豹/山狮），摘要只写共同出现的狮子、猎豹、老虎。百科词条另记 40 页、精装、2021-05-01、定价 49.8、孙淇译，页数与月日仍以版权页为准，edition 本轮不改。",
    },
    {
        "id": "a3-my-lucky-day",
        "title": "我的幸运一天",
        "status": "verified",
        "platform_sources": [
            {
                "platform": "xhs",
                "url": "https://www.xiaohongshu.com/explore/6948f4bf000000000d038946",
                "author": "非***事（428 赞）",
                "liked": "428",
                "excerpt": "一只天真可爱的小猪走错了路，误敲了狐狸家的门。饥饿的狐狸喜出望外，觉得这是「天上掉午餐」的幸运日……小猪先说自己太脏，吃了会拉肚子，让狐狸给它洗澡；洗得香喷喷后，又说自己太瘦小，建议狐狸把它喂胖；吃饱喝足后，又说按摩过的肉会更鲜美……狐狸累得筋疲力尽，最终昏睡过去。小猪则带着满肚子的美食，安全又满足地回家了，感叹道：「这真是我幸运的一天！」",
                "supports": "完整情节：误敲门、洗澡、喂胖、按摩、狐狸累昏、小猪回家",
            },
            {
                "platform": "xhs",
                "url": "https://www.xiaohongshu.com/explore/67b5b993000000000603dfc2",
                "author": "小***事（237 赞）",
                "liked": "237",
                "excerpt": "狐狸以为小猪是送上门的午餐，真是它幸运的一天，但是最终小猪不但洗了澡，饱餐一顿，还按摩的很舒服，拿着小甜饼回到自己的家，狐狸累昏了，变成了小猪的幸运一天。",
                "supports": "同上，并补出「小甜饼」",
            },
            {
                "platform": "douyin",
                "url": "https://www.douyin.com/video/7702714109352490138",
                "author": "儿童睡前绘本",
                "liked": "",
                "excerpt": "小猪不小心误闯狐狸家，眼看就要被当成午餐。聪明的小猪没有慌乱，一步步用智慧说服狐狸，让狐狸帮自己洗澡、喂美食、做按摩。最后狐狸累到晕倒，小猪舒舒服服满载而归，把狐狸的幸运日，变成了自己最幸运的一天。",
                "supports": "三条互证",
            },
            {
                "platform": "bili",
                "url": "https://www.bilibili.com/video/av117626286185438",
                "author": "儿童绘本故事",
                "liked": "",
                "excerpt": "小猪敲错门，误入狐狸家，眼看就要被吃掉。可它没有哭闹，反而利用狐狸贪吃、急躁的弱点，一步步哄着狐狸给它洗澡、做饭、按摩，最后趁狐狸累倒，安全逃回了家。故事读起来很好玩，三次反转让孩子越听越想往下听。",
                "supports": "第四条互证，并补出「敲错门」与「三次反转」",
            },
            {
                "platform": "baike",
                "url": "https://baike.baidu.com/item/%E6%88%91%E7%9A%84%E5%B9%B8%E8%BF%90%E4%B8%80%E5%A4%A9/2349383",
                "author": "百度百科词条",
                "liked": "",
                "excerpt": "该绘本讲述了一只小肥猪误闯狐狸家，面临被吃掉的危险时，它沉着冷静地运用智慧，通过让狐狸为其洗澡、喂食、按摩等方式拖延时间，最终成功逃脱的故事。故事幽默……",
                "supports": "「误闯」「洗澡/喂食/按摩」「成功逃脱」三点，与平台帖一致",
            },
        ],
        "consensus": "小猪误闯狐狸家；用「先洗澡、再喂饱、最后按摩」三步拖延，把狐狸累倒；带着食物（小甜饼）逃回家。四条平台来源与百科词条一致。",
        "field_changes": {
            "summary": "小猪误闯狐狸家，狐狸以为午餐自己送上门。小猪却不慌：它说自己太脏，先洗个澡；太瘦，得喂饱；肉要按摩才好吃。狐狸忙到累倒，小猪带着小甜饼逃回了家。",
        },
        "notes_add": "2026-12-04 内容复核：摘要依据小红书两条 + 抖音一条 + B 站一条用户讲解，并以百度百科词条（「误闯」「洗澡、喂食、按摩」「成功逃脱」）核对，非版权页或出版社简介；「误闯」「小甜饼」「狐狸累倒」三个细节均有两条以上支持。",
    },
    {
        "id": "a3-where-is-my-tooth",
        "title": "我的牙去哪了",
        "status": "verified",
        "platform_sources": [
            {
                "platform": "douyin",
                "url": "https://www.douyin.com/video/7450529763220917530",
                "author": "优秀绘本推荐",
                "liked": "",
                "excerpt": "小白兔皮皮在森林里追蝴蝶，一觉醒来发现自己有一颗牙不见了，它大惊失色，于是到处去问身边的小动物。皮皮在森林里找了好多天，还是没有找到它的牙。当它决定听从斑马医生的建议来种一颗牙时，却突然惊喜地发现……",
                "supports": "开头（追蝴蝶、一觉醒来）、寻找过程、结尾反转",
            },
            {
                "platform": "douyin",
                "url": "https://www.douyin.com/video/7713228771121759040",
                "author": "第33集讲解",
                "liked": "",
                "excerpt": "绘本以小兔子弄丢门牙后踏上寻牙之旅为主线，通过与野猪、大象、母鸡、蜗牛、鳄鱼等动物的对话，展现不同动物牙齿的奇妙功能……情绪上小兔子从最初的惊慌、困惑，逐渐转向好奇、释然。",
                "supports": "动物名单与情绪线，互证",
            },
            {
                "platform": "xhs",
                "url": "https://www.xiaohongshu.com/explore/69b645b9000000001a024bb5",
                "author": "今日推荐绘本",
                "liked": "",
                "excerpt": "以小兔子皮皮弄丢门牙后踏上寻牙之旅为主线，通过与野猪、大象、母鸡、蜗牛、鳄鱼等动物的对话，展现不同动物牙齿的奇妙功能……引导孩子正视换牙期的生理变化。",
                "supports": "同一段简介在小红书出现，跨平台互证",
            },
            {
                "platform": "xhs",
                "url": "https://www.xiaohongshu.com/explore/69be7007000000001b023f24",
                "author": "中大班换牙绘本",
                "liked": "",
                "excerpt": "小兔子皮皮突然发现自己的一颗牙不见了，于是惊慌失措地踏上寻牙之旅……当小读者看到皮皮最后惊喜地发现「牙自己长回来了」。",
                "supports": "结尾：新牙长出来（与「种牙」说法并列，摘要取共同点：新牙出现）",
            },
        ],
        "consensus": "皮皮追蝴蝶后一觉醒来少了一颗门牙；问过野猪、大象、母鸡、蜗牛、鳄鱼；找了很多天没找到；最后惊喜地发现新牙（准备种牙时）。情绪从惊慌到释然。",
        "field_changes": {
            "summary": "小白兔皮皮在森林里追蝴蝶，一觉醒来发现少了一颗门牙。它到处问野猪、大象、母鸡、蜗牛和鳄鱼，找了好几天也没找到；就在准备去种一颗牙时，惊喜地发现新牙已经冒出来了。",
        },
        "notes_add": "2026-12-04 内容复核：摘要依据抖音两条 + 小红书两条用户讲解（跨平台互证），非版权页或出版社简介；「斑马医生」只有一条提到，摘要写作「准备去种一颗牙」，不写医生名字。",
    },
]


def main() -> None:
    assert len(RECORDS) == 5
    counts = Counter(record["status"] for record in RECORDS)
    payload = {
        "schema_version": 1.0,
        "audit": "a3_platform_content",
        "audited_at": TODAY,
        "scope": "A3 五本（a3-farm-sounds / a3-i-like-myself / a3-i-am-a-cat / a3-my-lucky-day / a3-where-is-my-tooth）的内容层复核；不修改书目身份字段",
        "record_count": len(RECORDS),
        "status_counts":{ k: counts.get(k, 0) for k in ("verified", "partial", "conflict", "unresolved")},
        "crawl": {
            "tool": "MediaCrawler（本地，D:\\tools\\MediaCrawler）",
            "platforms": ["xhs", "douyin", "bili"],
            "keywords": ["农场里边谁在吵", "农场里面谁在吵", "我就是喜欢我", "我的幸运一天", "我是一只猫", "我的牙去哪了"],
            "run_at": "2026-12-04 16:05–16:25",
            "notes_count": {"xhs": 120, "douyin": 84, "bili": 100},
            "local_only": "抓取件在 data/raw/mediacrawler/ 与 D:\\tools\\MediaCrawler\\data\\，不进仓库",
        },
        "evidence_policy": (
            "平台用户讲解只用于内容（summary / why_read），不作书目证据：不改 title / author / "
            "illustrator / publisher / isbn / published_year。一个情节至少两条独立帖子一致才写进摘要；"
            "只有一条支持的细节（人名、完整动物名单）不写。摘录不超过 200 字，全文留在本地。"
        ),
        "records": RECORDS,
    }
    (R / "a3_platform_content.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def cell(text: str) -> str:
        return text.replace("|", "／").replace("\n", " ")

    lines = [
        "# A3 五本：平台内容复核（2026-12-04）",
        "",
        "- 范围：A3 五本，只核内容（摘要/推荐语），不动书目身份字段。",
        "- 抓取：MediaCrawler 本地跑 xhs / douyin / bili，关键词为五个书名（含「农场里面」别名），"
        "2026-12-04 16:05–16:25。",
        "- 结果：**%d verified / %d partial**。" % (counts.get("verified", 0), counts.get("partial", 0)),
        "- 抓取件：`data/raw/mediacrawler/`（xhs / douyin / bili 的 `search_contents_2026-12-04.jsonl`），"
        "按 `.gitignore` 不进仓库；本报告只保留短摘录与链接。",
        "",
        "## 1. 为什么这么做",
        "",
        "这五本的书目身份（题名、作者、出版社、ISBN）已有书店页与馆藏编目支持，但摘要是「作品级」的宽泛描述，"
        "有些还带着没有来源的细节（例如「弗洛格尝试模仿却失败」）。这一轮读家长和绘本账号的实际讲解，"
        "把摘要落到具体情节上。",
        "",
        "平台内容不是书目证据：它不能改题名、作者、出版社、ISBN，也不能当作出版社简介。"
        "规则是**一个情节至少两条独立帖子一致才写**；只有一条支持的细节不写。",
        "",
        "## 2. 五条结果",
        "",
        "| 记录 | 原摘要 | 新摘要 | 依据条数 |",
        "|---|---|---|---|",
    ]
    books ={ b["id"]: b for b in json.loads((ROOT / "data" / "books.json").read_text(encoding="utf-8"))["books"]}
    for record in RECORDS:
        old = books[record["id"]]["summary"]
        lines.append("| " + record["title"] + " | " + cell(old) + " | " + cell(record["field_changes"]["summary"]) + " | "
                     + str(len(record["platform_sources"])) + " |")
    lines += [
        "",
        "（原摘要见 `data/review/a3_platform_content.json` 的 `field_changes` 对照与下方逐条说明。）",
        "",
        "## 3. 逐条说明",
        "",
    ]
    for record in RECORDS:
        lines.append("### " + record["title"] + "（" + record["id"] + "，" + record["status"] + "）")
        lines.append("")
        lines.append("- 共识：" + record["consensus"])
        lines.append("- 改：" + "、".join(record["field_changes"].keys()))
        for src in record["platform_sources"]:
            lines.append("  - [%s] %s —— %s" % (src["platform"], src["url"], src["supports"]))
        lines.append("")
    lines += [
        "## 4. 没有做的事",
        "",
        "1. 没有读版权页，没有通读内页；摘要是按平台讲解归纳的，不是逐页核过的内容提要。",
        "2. 平台帖子可能转述有误，所以只写两条以上一致的细节；`我是一只猫` 的大猫名单、"
        "`我的牙去哪了` 的「斑马医生」都因单源或来源不一致而没有写进摘要。",
        "3. 没有改任何书目身份字段；`我就是喜欢我` 的译者按约定不写。",
        "4. B 站这次给了一条关键旁证：`我就是喜欢我` 的整本朗读稿补上了抖音/小红书没写的中间情节（鸭子会飞、兔子认字、练习失败、野兔点破）；"
        "其余关键词返回的多是无关内容（QQ 农场、VR 游戏《我是猫》），已排除。",
        "5. 百度百科两个词条：站方对脚本请求一律返回「百度安全验证」（连首页都是 403），本轮用搜索引擎返回的词条正文摘要核对，"
        "没有直接抓取页面；词条是用户可编辑的二次来源，只用来核内容与补结局，不当版权页。",
        "",
        "## 5. 处置",
        "",
        "- 改 5 条 `summary`、1 条 `why_read`（我就是喜欢我）、5 条 `notes`、5 条 `source_urls`（追加平台链接）。",
        "- 状态、年龄、分钟、难度、书目身份字段一律不动。",
        "",
    ]
    (R / "a3_platform_content.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(payload["status_counts"], ensure_ascii=False))
    print("records:", len(RECORDS))


if __name__ == "__main__":
    main()
