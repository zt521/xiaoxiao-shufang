# 下一会话交接（外部复验第 3、4 组）

> 生成于 2026-12-04。给接手的人或新会话用；读完这一页就能开工，不必先翻完全部历史。

## 1. 当前状态

| 项 | 值 |
|---|---|
| 书库 | 96 条：92 approved / 4 pending |
| 候选 | 162 条：78通过 / 7合并 / 22排除 / 55补证归档 |
| 台账 | `manual_review_2026-12-03_v8.xlsx`（v1–v7 保留） |
| `books.json` SHA256 | `0e3c35d1eb758125cf576de9009e9b073f0027e56c49ef7d2676822b0ff445c4` |
| 外部复验覆盖 | 46/96（第1组 23 + 第2组 23） |
| 最近提交 | `7a10f3d Apply external audit group 2 and refresh v8 ledger` |
| 未做外部复验 | 50 条 = group3 23 + group4 22 + A3 新书 5 |

## 2. 先读这四份

1. `docs/HANDOFF.md` —— 项目全貌、日常更新流程
2. `docs/DATA_SCHEMA.md` —— 字段定义、校验规则
3. `data/review/external_audit_group2_fix_2026-12-04.md` —— 最近一次完整流程（研究 → 处置 → 回填 → 验证）
4. `scripts/build_external_audit_group2.py` + `scripts/apply_external_audit_group2.py` —— 直接当模板改

## 3. 五条硬规则

1. **只改 `data/books.json`**。`data/books.js` 由 `build_data.py` 生成，不手改。
2. **证据分级**：实物/版权页 > 出版社官网 > 馆藏编目（NDL/CiNii/OL MARC）> 三民等大书店 > 豆瓣。搜索摘要不作事实。
3. **可见字段证据不足就删断言**。`edition`、`summary`、`publisher` 会显示在详情页；不确定时删掉那一段，不要写「待核」「两说」给用户看。
4. **`notes` 不进页面**，不确定性写这里。
5. **身份字段单源不改**：`author`/`illustrator`/`publisher`/`isbn` 只有出版社页或馆藏编目能改；`published_year` 只允许从 0 补成具体年份，不许改已有值。

## 4. 命令

```powershell
cd G:\apk\小小书架
python scripts/build_data.py                 # 校验 + 生成 books.js
python scripts/build_review_workbook.py      # 生成 vN 工作簿（改版本号后再跑）
python scripts/make_public_workbook.py       # 去掉 Evidence 的公开版
python scripts/audit_final_library.py        # 台账联动复核
python scripts/test_build_data.py            # 回归测试
python scripts/smoke_final_http.py           # 6 个路径 HTTP 冒烟
```

工作簿/审计需要 `openpyxl`。

## 5. 第 3、4 组在哪

```
data/review/final_evidence/reopened/
├── library_group3.json          # 23 条输入清单
├── library_group4.json          # 22 条输入清单
├── group3/                      # 346 个抓取件 + access_manifest.json
└── group4/                      # 184 个抓取件 + fetch_manifest.json
```

已完成的对照组：`library_group1.json` / `group1/`、`library_group2.json` / `group2/`，以及 `external_audit_group1.json`、`external_audit_group2.json`。

**证据质量警告**：group3 的 manifest 里每条都有 `isbn_in_body` 标记。为 `false` 的页面是搜索点进去的**错书**（例如 ISBN 9787121225352 的第 0、1 页是 Bluey 套书）。开工第一步是按 `isbn_in_body == true` 过滤，只信命中的那页；没有命中的条目要重新抓。

## 6. 剩下的尾巴

- 出版社冲突 2 条：`a2-36242679`、`a2-36242680`（三民记外国文学出版社，库内记人民文学/天天）
- 装帧待实物 2 条：`a2-6785991`、`a2-36242680`（已删断言）
- `folded-ear-rabbit` 缺作者/译者/日期
- pending 4 条：`baby-touch-peekaboo`、`pat-the-bunny`、`where-is-baby-bear`、`frog-and-toad`
- A3 五本（`a3-*`）没有进任何 group，需要单列或并入 group4 一起做

## 7. 不进仓库的本地文件

`.gitignore` 已排除，换机器要单独拷贝：

```
data/review/final_evidence/      # 全部抓取件
data/review/audit_evidence/      # 回填基线
data/review/external_audit_group*.json   # 含来源全文
data/review/manual_review_*_v8.xlsx      # 本地证据版工作簿
```

公开版 `*_v8_public.xlsx` 与 `*_v8.csv` 是提交的。

## 8. 粘给新会话的启动语

```text
项目在 G:\apk\小小书架，一个 0–6 岁选书静态站。先读 docs/HANDOFF.md、
docs/DATA_SCHEMA.md、data/review/external_audit_group2_fix_2026-12-04.md，
再读 scripts/build_external_audit_group2.py 和 apply_external_audit_group2.py。

当前状态：96 条书目（92 approved / 4 pending），台账 v8，
外部书目复验已完成第 1、2 组共 46 条，剩 group3（23）+ group4（22）+ A3 新书 5 条。

任务：做第 3 组外部复验。输入清单在
data/review/final_evidence/reopened/library_group3.json，抓取件在同目录 group3/，
manifest 里的 isbn_in_body=false 是错书页，只信 true 的那页，缺的重抓。

规则：只改 data/books.json；证据分级 版权页>出版社官网>馆藏编目>三民>豆瓣；
可见字段（edition/summary/publisher）证据不足就删断言，不写"待核"；
notes 不进页面可以写不确定；author/illustrator/publisher/isbn 单源不改，
published_year 只能从 0 补成具体年份。

产出：external_audit_group3.json + .md（研究），确认后写 apply_external_audit_group3.py
回填、生成 v9 台账、更新 docs、提交。先别动 books.json，等我确认处置口径。
```
