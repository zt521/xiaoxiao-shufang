# 数据结构与添加书籍

## 1. 唯一事实源

`data/books.json` 是书库唯一事实源。不要手工修改 `data/books.js`，它由构建脚本生成。

修改后执行：

```powershell
python scripts/build_data.py
```

脚本会检查必填字段、类型、精确六段年龄、重复 ID、重复书名+作者、重复 ISBN、ISBN-13 校验位、approved 来源与正文长度。ISBN 校验通过只证明号码合法，不证明它属于该书；版本错配仍需人工核验。未通过的记录不会生成到浏览器数据包。

## 2. 顶层结构

```json
{
  "schema_version": 1,
  "updated_at": "2026-12-03",
  "books": []
}
```

## 3. 单本书字段

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `id` | string | 是 | 全站唯一，建议 kebab-case 英文 |
| `title` | string | 是 | 中文书名 |
| `original_title` | string | 否 | 原作名 |
| `author` | string | 是 | 作者，未知时写“待核对” |
| `illustrator` | string | 否 | 绘者；版权页未单列时留空，不按作者惯例猜填 |
| `translator` | string | 否 | 译者；品牌名不冒充个人译者，未确认留空 |
| `age_min` | integer | 是 | 最小适读月龄对应的周岁下界，0–6 |
| `age_max` | integer | 是 | 最大适读年龄，0–6，且不小于最小值 |
| `categories` | string[] | 是 | 主题，建议 1–2 个 |
| `tags` | string[] | 是 | 装帧、互动方式、场景等 |
| `summary` | string | 是 | 70–110 字内容概括 |
| `why_read` | string | 是 | 50–80 字推荐理由 |
| `reading_tip` | string | 是 | 一个具体共读动作 |
| `minutes` | integer | 是 | 单次参考分钟数 |
| `difficulty` | string | 是 | 陪读 / 共读 / 自主翻看 |
| `cover_url` | string | 是 | 封面 URL，未知时可为空 |
| `isbn` | string | 是 | 13 位 ISBN，未知时为空字符串 |
| `publisher` | string | 否 | 出版社 |
| `published_year` | integer | 是 | 出版年，未知写 0 |
| `source_type` | string | 是 | `editorial_seed`、`cross_platform_review`、`a1_review`、`a2_review`、`a3_review`等已审核来源 |
| `source_urls` | string[] | 是 | 书目核对来源；approved 至少一条，或改填 `source_note` |
| `source_note` | string | 否 | 站长/维护者亲自核对的来源说明；没有可公开链接时用它替代 `source_urls` |
| `content_sources` | string[] | 否 | 内容参考链接（朗读视频、百科、书评），只用于核对情节，不参与书目核验；详情页单独显示为「内容参考」 |
| `edition` | string | 否 | 版次、装帧、丛书或套装册数；未核实的版次序号不写入，只在文字里注明来源 |
| `volumes` | string[] | 否 | 仅套书使用，按阅读顺序列出分册 |
| `aliases` | string[] | 否 | 检索别名，例如候选平台写的“农场里面谁在吵”；同时进入搜索关键词 |
| `evidence_scope` | string | 否 | 该书实际核到的范围（书目层/作品层/是否逐页），用于区分编目核验与内容来源 |
| `unresolved_fields` | string[] | 否 | 仍未取得的字段，公开页面不展示，供后续补证 |
| `notes` | string | 否 | 版本冲突、来源边界与未确认项 |
| `review_status` | string | 是 | 仅 `approved` 会公开 |
| `featured` | boolean | 是 | 是否重点推荐 |
| `added_at` | string | 是 | ISO 日期 |

## 4. 示例

```json
{
  "id": "example-book",
  "title": "示例书名",
  "original_title": "",
  "author": "作者名",
  "illustrator": "绘者名",
  "age_min": 2,
  "age_max": 3,
  "categories": ["认知", "语言"],
  "tags": ["纸板书", "指认"],
  "summary": "用清楚的画面和简短重复的文字，陪孩子认识生活中的常见事物。文字不堆叠，适合停下来指认、模仿和接话。",
  "why_read": "把日常认知变成可以反复玩的共读游戏，家长容易接，孩子也容易从熟悉的画面里获得回应。",
  "reading_tip": "读第一遍只指图不提问；第二遍每翻一页，等孩子先说出他看到的东西。",
  "minutes": 5,
  "difficulty": "陪读",
  "cover_url": "",
  "isbn": "",
  "publisher": "",
  "published_year": 0,
  "source_type": "editorial_seed",
  "source_urls": [],
  "review_status": "pending",
  "featured": false,
  "added_at": "2026-12-03"
}
```

## 5. 年龄规则

- 0–1：高对比、黑白或简单彩色、厚纸板、可触摸
- 1–2：拟声词、熟悉事物、简单动作与因果
- 2–3：生活常规、情绪命名、短句重复
- 3–4：完整小故事、想象游戏、基础情绪与社交
- 4–5：情节推进、幽默、提问与观察
- 5–6：更长叙事、主题讨论、桥梁书过渡

年龄按六个明确区间精确匹配：`0-1`、`1-2`、`2-3`、`3-4`、`4-5`、`5-6`。同一本书如需覆盖更宽年龄，可在推荐理由中说明，但筛选区间保持唯一，避免结果重复。跨平台 6 条已按此规则落值：抱抱 0–1、我爸爸/我妈妈 2–3、橡树林 1–2；猜猜我有多爱你与好饿的毛毛虫沿用 2–3。

## 6. 家长推荐如何进入书库

1. 家长在本地保存并导出 JSON
2. 维护者核对来源与书目
3. 按本规范创建书记录，`review_status` 先写 `pending`
4. 完成内容审核后改为 `approved`
5. 执行 `build_data.py`
6. 提交 Git 并部署

不要把家长原文直接粘进公开推荐理由。

## 7. 校验与回滚

最终台账联动复核可运行 `python scripts/audit_final_library.py`；它以 v10 工作簿为当前快照、v9 为上一版对照，校验162条决策关联及公开数据，不代替外部书目核查。工作簿脚本需要 `openpyxl`（`python -m pip install openpyxl`）。

```powershell
python scripts/build_data.py
python -m unittest discover -s scripts -p 'test_*.py' -v
python -m json.tool data/books.json > $null
```

如果生成失败，脚本会指出数组索引和字段。修复后重跑。Git 提交是回滚点；不要直接在生产 hosts 上改文件。
