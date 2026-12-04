# 下一会话交接（A3 五本外部复验）

> 生成于 2026-12-04。给接手的人或新会话用；读完这一页就能开工，不必先翻完全部历史。

## 1. 当前状态

| 项 | 值 |
|---|---|
| 书库 | 96 条：92 approved / 4 pending |
| 候选 | 162 条：78通过 / 7合并 / 22排除 / 55补证归档 |
| 台账 | `manual_review_2026-12-03_v10.xlsx`（v1–v9 保留） |
| `books.json` SHA256 | `4145eb50d943afd36bd12f985e9fcbe411c22e93fa13bcb67628faf0c07ba07b` |
| 外部复验覆盖 | 91/96（第1组 23 + 第2组 23 + 第3组 23 + 第4组 22） |
| 未做外部复验 | 5 条 = A3 新书五本 |

## 2. 先读这四份

1. `docs/HANDOFF.md` —— 项目全貌、日常更新流程
2. `docs/DATA_SCHEMA.md` —— 字段定义、校验规则
3. `data/review/external_audit_group4_fix_2026-12-04.md` —— 最近一次完整流程（研究 → 处置 → 回填 → 验证）
4. `scripts/build_external_audit_group4.py` + `apply_external_audit_group4.py` —— 直接当模板改

## 3. 五条硬规则

1. **只改 `data/books.json`**。`data/books.js` 由 `build_data.py` 生成，不手改。
2. **证据分级**：实物/版权页 > 出版社官网 > 馆藏编目（NDL/CiNii/OL MARC/馆配书目）> 三民等大书店 > 豆瓣。搜索摘要不作事实。
3. **可见字段证据不足就删断言**。`edition`、`summary`、`why_read`、`reading_tip` 会显示在详情页；不确定时删掉那一段，不要写「待核」「两说」给用户看。
4. **`notes` 不进页面**，不确定性写这里。
5. **身份字段单源不改**：`author`/`illustrator`/`publisher`/`isbn` 只有出版社页或馆藏编目能改；`published_year` 只允许从 0 补成具体年份，不许改已有值。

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

## 5. A3 五本在哪

**不在任何 group 里，需单列**：`a3-farm-sounds`、`a3-i-like-myself`、`a3-i-am-a-cat`、`a3-my-lucky-day`、`a3-where-is-my-tooth`——都是 2026-12-04 重开补证新增的五本。

它们的证据在 `data/review/a3_group1_evidence/`、`data/review/a3_reopened_*.json`（本地，git ignore），来源是 Open Library MARC 编目 + 少量书店页；没有版权页。

**证据质量警告**：三民按 ISBN 检索时，搜索结果里会混进两页与本书无关的畅销书（`015588991` Bluey 五十本盒书、`015937064` 不想上班的圣诞老人）。第 4 组 22 条里每条的抓取件都带着这两页，`isbn_in_body=false`，一律不用。第 4 组另有 4 条没有可用页（`a2-2340081`、`a2-1959287`、`a2-2193721`、`a3-ol27120705m`），重抓后 3 条补齐、1 条只有 OL。

## 6. 第 4 组留下的尾巴

- `a2-26933643` 爱哭公主：同 ISBN 页简介是系列级（并列三本目次），页数三民 52 / OL 35 两说，本轮不写页数。
- `a2-1959287` 月亮的味道：三民没有该 ISBN 的商品页，只有 OL 编目 + 同作品 2013/2017 页补情节。
- `a2-2340081` 月亮，你好吗：三民与 OL 都没有该 ISBN，用同 ISBN 馆配书目页（页码 26、版次 1、16K）。
- `a2-2193721` 鸭子农夫：2007 初版（平装）与 2018-11 新版（精装 48 页、蒲公英童书馆）共用同一 ISBN，新版字段由维护者提供，版权页未取得。
- `a2-35726015` 爷爷是个笨小孩：主题是爷爷记忆衰退，库内年龄 4–5 为编辑判断，适龄建议内容侧再确认。
- 第 3 组遗留：`快乐的光脚丫先生` 同 ISBN 是单册还是四辑套装仍未裁定；`a2-36242679`、`a2-36242680` 出版社冲突；`folded-ear-rabbit` 缺作者/译者/日期。
- pending 4 条：`baby-touch-peekaboo`、`pat-the-bunny`、`where-is-baby-bear`、`frog-and-toad`。

## 7. 不进仓库的本地文件

`.gitignore` 已排除，换机器要单独拷贝：

```
data/review/final_evidence/      # 全部抓取件
data/review/audit_evidence/      # 回填基线
data/review/external_audit_group1.json   # 含来源全文
data/review/manual_review_*_v10.xlsx     # 本地证据版工作簿
```

公开版 `*_v10_public.xlsx` 与 `*_v10.csv` 是提交的；`external_audit_group2.json`、`external_audit_group3.json`、`external_audit_group4.json` 已入库（`audit_final_library.py` 靠它们算复验覆盖数）。

## 8. 粘给新会话的启动语

```text
项目在 G:\apk\小小书架，一个 0–6 岁选书静态站。先读 docs/HANDOFF.md、
docs/DATA_SCHEMA.md、data/review/external_audit_group4_fix_2026-12-04.md，
再读 scripts/build_external_audit_group4.py 和 apply_external_audit_group4.py。

当前状态：96 条书目（92 approved / 4 pending），台账 v10，
外部书目复验已完成第 1–4 组共 91 条，只剩 A3 新书五本
（a3-farm-sounds、a3-i-like-myself、a3-i-am-a-cat、a3-my-lucky-day、a3-where-is-my-tooth）。

任务：做 A3 五本的外部复验。证据在 data/review/a3_group1_evidence/ 与
data/review/a3_reopened_*.json；三民按 ISBN 检索会混进 Bluey 套书与圣诞绘本两页，
isbn_in_body=false 的是错书，只信 true 的那页，缺的重抓。

规则：只改 data/books.json；证据分级 版权页>出版社官网>馆藏编目>三民>豆瓣；
可见字段（edition/summary/why_read/reading_tip）证据不足就删断言，不写"待核"；
notes 不进页面可以写不确定；author/illustrator/publisher/isbn 单源不改，
published_year 只能从 0 补成具体年份。

产出：external_audit_a3_books.json + .md（研究），确认后写 apply 脚本回填、
生成 v11 台账、更新 docs、提交。先别动 books.json，等我确认处置口径。
```
