# 下一会话交接（A3 五本书目补证 + 4 条 pending）

> 更新于 2026-12-04 晚。给接手的人或新会话用；读完这一页就能开工，不必先翻完全部历史。

## 1. 当前状态

| 项 | 值 |
|---|---|
| 书库 | 96 条：92 approved / 4 pending |
| 候选 | 162 条：78通过 / 7合并 / 22排除 / 55补证归档 |
| 台账 | `manual_review_2026-12-03_v10.xlsx`（v1–v9 保留） |
| `books.json` SHA256 | `c9a2be8afa60bcc81b4e64be26d5efe2ee570521b514fa68ce09473f1c064dab` |
| 外部书目复验 | 91/96（第1–4组） |
| 内容层复核 | A3 五本已按平台讲解重写摘要（`a3_platform_content.json`） |
| 仍缺的 | A3 五本的书目版权页；4 条 pending 的正式简体单册；55 条归档候选的补证 |

## 2. 先读这四份

1. `docs/HANDOFF.md` —— 项目全貌、日常更新流程
2. `docs/DATA_SCHEMA.md` —— 字段定义、校验规则
3. `data/review/a3_platform_content.md` —— 最近一次流程（平台抓取 → 互证 → 重写摘要 → 回填）
4. `data/review/external_audit_group4_fix_2026-12-04.md` —— 上一轮书目复验的口径

## 3. 五条硬规则

1. **只改 `data/books.json`**。`data/books.js` 由 `build_data.py` 生成，不手改。
2. **证据分级**：实物/版权页 > 出版社官网 > 馆藏编目（NDL/CiNii/OL MARC/馆配书目）> 三民等大书店 > 豆瓣。搜索摘要不作事实。
3. **可见字段证据不足就删断言**。`edition`、`summary`、`why_read`、`reading_tip` 会显示在详情页；不确定时删掉那一段，不要写「待核」「两说」给用户看。
4. **`notes` 不进页面**，不确定性写这里。
5. **身份字段单源不改**：`author`/`illustrator`/`publisher`/`isbn` 只有出版社页或馆藏编目能改；`published_year` 只允许从 0 补成具体年份，不许改已有值。

**新增一条（2026-12-04）**：平台内容（抖音/小红书/B站）只能用来写内容（summary / why_read），**不能当书目证据**。一个情节至少两条独立帖子一致才写；只有一条支持的细节（人名、完整名单）不写。原文只留短摘录 + 链接，全文不进仓库。

## 4. 命令

```powershell
cd G:\apk\小小书架
python scripts/build_data.py                 # 校验 + 生成 books.js
python scripts/build_review_workbook.py      # 生成 vN 工作簿（改版本号后再跑）
python scripts/make_public_workbook.py       # 去掉 Evidence 的公开版
python scripts/audit_final_library.py        # 台账联动复核
python -m unittest discover -s scripts -p 'test_*.py' -v
python scripts/smoke_final_http.py           # 6 个路径 HTTP 冒烟
```

工作簿/审计需要 `openpyxl`。

## 5. A3 五本现在什么状态

书目身份：书店页 + 馆藏编目（无版权页）。内容：2026-12-04 已按平台讲解重写。

| 记录 | 书目证据 | 内容证据 | 尾巴 |
|---|---|---|---|
| `a3-farm-sounds` 农场里边谁在吵 | 接力社商品页 | 抖音整本朗读 + 小红书两条逐页讲解 | 按钮数量、电池型号未核 |
| `a3-i-like-myself` 我就是喜欢我 | 三民 + 红泥巴 | 小红书两条 + 抖音一条 | 译者「杨玲玲 彭懿」只有一条抖音页标注，未写入字段 |
| `a3-i-am-a-cat` 我是一只猫 | 三家书店 + 经纪机构访谈 | 小红书两条 | 结局（西蒙如何说服大猫）两条都没写，摘要不补 |
| `a3-my-lucky-day` 我的幸运一天 | 新华 + 采风 + 原作社 | 小红书两条 + 抖音一条 | 版次（新华「出次2」）无版权页 |
| `a3-where-is-my-tooth` 我的牙去哪了 | 全民阅读网 + 馆配 + 书讯 | 抖音两条 + 小红书两条 | 「斑马医生」单源，摘要写作「准备去种一颗牙」 |

**下一步**：给这五本找版权页（或出版社官网单册页），把 `edition` 的「版次/印次未核」落掉；`我是一只猫` 的结局可以在拿到内页或出版社简介后补。

## 6. 另外三条尾巴

- 4 条 pending：`baby-touch-peekaboo`、`pat-the-bunny`、`where-is-baby-bear`、`frog-and-toad`——都缺正式简体单册，`isbn` 或版本无法确认。
- 55 条归档候选：`decision=补充资料`，需要按 `data/review/audit_risks.md` 的口径逐条补证，不要整批重启。
- 第 3、4 组遗留：`快乐的光脚丫先生` 同 ISBN 是单册还是四辑套装；`a2-36242679`、`a2-36242680` 出版社冲突；`folded-ear-rabbit` 缺作者/译者/日期；`a2-26933643` 爱哭公主页数 52/35 两说。

## 7. 平台抓取怎么跑（复现用）

MediaCrawler 在 `D:\tools\MediaCrawler`，登录态存在 `browser_data/*_user_data_dir`（2026-12-04 仍有效）。

```powershell
cd D:\tools\MediaCrawler
$code="import os,runpy,sys; os.environ['NO_PROXY']='127.0.0.1,localhost'; os.environ['no_proxy']='127.0.0.1,localhost'; sys.argv=['main.py']+sys.argv[1:]; runpy.run_path('main.py',run_name='__main__')"
& 'D:\tools\MediaCrawler\.venv\Scripts\python.exe' -c $code --platform xhs --type search --keywords "书名1,书名2" --crawler_max_notes_count 6
```

`--platform` 可换 `dy` / `bili`。输出在 `D:\tools\MediaCrawler\data\{xhs,douyin,bili}\jsonl\`，按 `.gitignore` 不进仓库。
抖音/小红书的 `desc` 字段常带整本朗读稿，是写摘要最好用的材料；B 站多数只有标题。

## 8. 粘给新会话的启动语

```text
项目在 G:\apk\小小书架，一个 0–6 岁选书静态站。先读 docs/HANDOFF.md、
docs/DATA_SCHEMA.md、data/review/a3_platform_content.md，
再读 scripts/build_a3_platform_content.py 和 apply_a3_platform_content.py。

当前状态：96 条书目（92 approved / 4 pending），台账 v10，
外部书目复验 91/96，A3 五本的内容已按抖音/小红书讲解重写，但书目身份仍只有书店页与编目。

任务：给 A3 五本补书目证据（版权页优先，其次出版社官网单册页），
目标是落掉 edition 里的「版次/印次未核」，并把「我是一只猫」的结局坐实。
输入：data/review/a3_platform_content.json、data/review/a3_group1_evidence/（本地）。

规则：只改 data/books.json；证据分级 版权页>出版社官网>馆藏编目>三民>豆瓣；
可见字段（edition/summary/why_read/reading_tip）证据不足就删断言，不写"待核"；
notes 不进页面可以写不确定；author/illustrator/publisher/isbn 单源不改，
published_year 只能从 0 补成具体年份；平台内容只能写摘要，不能当书目证据。

产出：external_audit_a3_books.json + .md（研究），确认后写 apply 脚本回填、
生成 v11 台账、更新 docs、提交。先别动 books.json，等我确认处置口径。
```
