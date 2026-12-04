# 下一会话交接（2026-12-04 收尾版）

> 读完这一页就能开工。历史过程在 `docs/HANDOFF.md`，这里只写现状、规则和下一步。

## 1. 当前状态

| 项 | 值 |
|---|---|
| 书库 | 96 条：**95 approved / 0 pending / 1 rejected** |
| 候选 | 162 条：78通过 / 7合并 / 22排除 / 55补证归档 |
| 台账 | `manual_review_2026-12-03_v15.xlsx`（v1–v14 保留） |
| `books.json` SHA256 | `0e8f51f863729b210be6d68479e5ad3ea37d89229e4a0fcd316596e7b276a7c7` |
| 仓库 | `https://github.com/zt521/xiaoxiao-shufang`，main 已推送 |
| 可见性 | 目前 public；FL 说全部改完后改成 private |
| 本地预览 | `python -m http.server 8080 --bind 127.0.0.1` |

## 2. 已经做完的

- **A3 重开补证**：5 本入库（农场/喜欢我/我是一只猫/幸运一天/牙去哪了），6 条归档。
- **外部书目复验 1–4 组**：91 条逐条核过并回填（第1组 2 本转 approved；第2–4组只改字段）。
- **A3 平台内容复核**：5 本摘要按抖音/小红书/B站讲解重写，3 verified / 2 partial，两条 partial 已标「按现状定稿」。
- **收尾清单 1–7**：
  - 出版社冲突按「人民文学/天天」定版
  - 折耳兔奇奇：作者 G·V·西纳顿，译者不设，出版年 2019
  - 空译者保持空，不虚构
  - 装帧：太阳公公、地球之外恢复「精装」；一起玩按两源改「平装」
  - 农场补原文题名 `Usborne Sound Books Farm Sounds`
  - 我是一只猫补 2021-06 / 40 页
  - 小熊宝宝：藏猫猫 → rejected（两辑目录均无此册）
  - 猜猜我是谁洞洞游戏书：尼娜·兰登著绘 / 张芳译 / 中信 2022-03 / 9787534463839
  - 4 条可见的「待核对」附注已挪进 notes

## 3. 还没做的

**发布（下一步）**

1. 静态托管：Cloudflare Pages（build `python scripts/build_data.py`，output `.`）或 GitHub Pages（main / root）
2. 域名与 DNS
3. 隐私政策 + 联系方式页（站上有家长推荐表单，公开前必须有）
4. 书封：95 条全是标题占位，可先上线；真封面需授权
5. 手机真机过一遍（目前只做过 HTTP/静态检查）
6. 四平台登录态（只影响采集，不影响上线）

**可选**

- 《猜猜我是谁洞洞游戏书》的 `original_title` 大概率是 `Peek-a-Who?`，未填
- README「待定事项」第 1 条：来源/参考两行是否对公众隐藏
- 6 条 A3 归档候选仍缺正式单册页
- `where-is-baby-bear` 若要恢复，需正式单册证据

## 4. 数据模型（改数据前必读）

| 字段 | 含义 |
|---|---|
| `source_urls` | **书目证据**（出版社页、馆藏、书讯），详情页显示为「书目来源」 |
| `content_sources` | **内容参考**（抖音/小红书/B站/百科），详情页显示为「内容参考」，不作书目依据 |
| `source_note` | 无公开链接时的来源说明（如「站长亲自查找」）；approved 记录有它可免 `source_urls` |
| `aliases` | 检索别名，只进搜索，不显示 |
| `evidence_scope` / `unresolved_fields` | A3 五本的核验范围与未解字段，不显示 |

## 5. 五条硬规则

1. **只改 `data/books.json`**；`data/books.js` 由 `build_data.py` 生成。
2. **证据分级**：实物/版权页 > 出版社官网 > 馆藏编目（NDL/CiNii/OL MARC）> 三民等大书店 > 豆瓣。搜索摘要不作事实。
3. **可见字段不写内部话术**：`edition`/`summary`/`why_read` 会显示在页面上，不确定就删断言，不写「待核」「两说」；线索放 `notes`。
4. **身份字段单源不改**：`author`/`illustrator`/`publisher`/`isbn` 只有出版社页或馆藏编目能改；`published_year` 只能从 0 补成具体年份。
5. **不虚构来源**：没有页面就写 `source_note`，不要编 URL。

## 6. 命令

```powershell
cd G:\apk\小小书架
python scripts/build_data.py                 # 校验 + 生成 books.js
python scripts/build_review_workbook.py      # 生成 vN 工作簿（先改版本号）
python scripts/make_public_workbook.py       # 去掉 Evidence 的公开版
python scripts/audit_final_library.py        # 台账联动复核
python scripts/test_build_data.py            # 回归测试
python scripts/smoke_final_http.py           # 6 个路径 HTTP 冒烟
```

需要 `openpyxl`（已装在系统 Python 3.11）。CI 在 `.github/workflows/validate.yml`，push 时跑 build_data + books.js 差异检查 + 测试。

## 7. 不进仓库的本地文件

```
data/review/final_evidence/              # 全部抓取件（约 700 个文件）
data/review/audit_evidence/              # 回填基线
data/review/external_audit_group*.json   # 含来源全文
data/review/manual_review_*_v15.xlsx     # 本地证据版工作簿
1.txt                                     # FL 手写的系列目录，未提交
```

公开版 `*_v15_public.xlsx` 与 `*_v15.csv` 在仓库里。

## 8. 粘给新会话的启动语

```text
项目在 G:\apk\小小书架，0–6 岁选书静态站。先读 docs/NEXT_SESSION.md、
docs/HANDOFF.md、docs/DATA_SCHEMA.md，再读 data/review/final_library_audit_2026-12-04.md。

当前：96 条书目（95 approved / 0 pending / 1 rejected），台账 v15，
外部书目复验 1–4 组已完成并回填，A3 五本内容已定稿，仓库已推到
https://github.com/zt521/xiaoxiao-shufang（main 同步）。

接下来做发布：静态托管、域名、隐私政策页、手机真机复验。
改数据前先看 NEXT_SESSION 的「数据模型」和「五条硬规则」：
source_urls 只放书目证据，content_sources 放内容参考，source_note 用于无链接来源；
可见字段不写「待核」；身份字段单源不改；不虚构来源。

每改一轮数据要：build_data → test → 生成新版本工作簿 → audit → 提交并 push。
```
