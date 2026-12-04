# 小小书架 · 0–6 岁儿童选书网站

一个零后端、零构建的网页版选书产品。家长按年龄、主题和陪读时间找书，收藏喜欢的书，并提交真实推荐。A0–A3 审核后公开 92 本，另有 4 本具体版本待核；多平台内容采集器只收集公开页面元数据，进入人工审核队列，不自动发布。

## 已实现

- 0–6 岁六个年龄段筛选，年龄区间有重叠时可匹配
- 主题筛选、全文搜索、随机选书
- 书籍详情：推荐理由、内容简介、共读动作、书目来源
- 浏览器本地收藏，刷新后保留
- 家长推荐本地暂存、导出 JSON、维护台查看
- 响应式手机布局、键盘焦点、弹窗语义、减少动态效果支持
- 抖音 / 小红书 / 贴吧公开检索页采集脚本，遵守 robots.txt，不绕过登录或验证码
- 书库 JSON 校验（含 ISBN-13 校验位、精确年龄、去重）与浏览器数据包自动生成
- A0–A3 全部 162 条候选形成决策；A3 重开补证后 6 条单册入库、6 条补证归档，审核工作簿 v7 可追溯
- GitHub Pages / Cloudflare Pages 免费部署配置

## 技术栈

| 层 | 选择 | 原因 |
|---|---|---|
| 前端 | 原生 HTML / CSS / JavaScript | 无依赖、无构建、易交接 |
| 数据 | `data/books.json` | 人类可读、可版本控制 |
| 浏览器数据 | `data/books.js` | 由脚本生成，支持直接双击打开 |
| 图片 | 本地书封 + 标题占位 | 避免外链失效，来源见素材记录 |
| 采集 | Python 3.11 标准库 | 免费、无需安装第三方包 |
| 部署 | Cloudflare Pages 或 GitHub Pages | 免费静态托管 |
| 域名 | FL 已有域名 | 绑定到免费托管即可 |

## 快速开始

```powershell
cd G:\apk\小小书架
python scripts/build_data.py
python -m http.server 8080 --bind 127.0.0.1
```

浏览器打开 <http://127.0.0.1:8080>。

也可以直接双击 `index.html`。`data/books.js` 已生成，因此 `file://` 下核心书单可用；剪贴板 API 在部分浏览器里仍建议通过本地 HTTP 服务使用。

## 项目结构

```text
小小书架/
├── index.html              # 首页
├── styles.css              # 视觉与响应式布局
├── app.js                  # 筛选、搜索、收藏、详情、推荐
├── admin.html / admin.js   # 本地家长推荐维护台
├── assets/favicon.svg      # 站点图标
├── data/
│   ├── books.json          # 书库唯一事实源
│   ├── books.js            # 自动生成的浏览器数据包
│   ├── queries.json        # 多平台检索词
│   ├── inbox.jsonl         # 采集候选，自动追加
│   └── raw/                # 原始页面与运行报告
├── scripts/
│   ├── build_data.py       # 数据校验 + 生成 books.js
│   ├── collect.py          # 公开页面元数据采集
│   ├── process_mediacrawler.py # MediaCrawler 结果解析与候选整理
│   └── tieba_login.py         # 贴吧系统 Chrome 人工验证与登录
├── docs/                   # 架构、内容、部署、交接文档
└── .github/workflows/       # 数据校验工作流
```

## 常用命令

```powershell
# 修改书库后重新校验并生成
python scripts/build_data.py
python -m unittest discover -s scripts -p 'test_*.py' -v

# 采集公开页面（ robots 允许时才请求目标站 ）
python scripts/collect.py

# 使用人工导出的页面，完全离线整理
python scripts/collect.py --offline-dir data/manual-pages

# 检查 JSON 与 Python 语法
python -m json.tool data/books.json > $null
python -m py_compile scripts/build_data.py scripts/collect.py scripts/process_mediacrawler.py

# 整理 MediaCrawler 原始结果
python scripts/process_mediacrawler.py
```

## 最终审核状态

书库 96 条：94 approved、1 pending、1 rejected（后两类不公开）；候选 162 条：78通过、7合并、22排除、55补证归档。全库本地一致性、内容安全和数据包复核已完成；外部书目复验第1–4组共91条已按建议修正（含2本转approved、5条冲突字段纠正、7条删去无据装帧断言、38条摘要按同ISBN页简介改写），其余书目仍按既有定版证据，不冒充全库版权页重验。

- [A3重开定版/归档](data/review/a3_reopened_finalization_2026-12-04.md)
- [外部复验第1组修正](data/review/external_audit_group1_fix_2026-12-04.md)
- [外部复验第2组修正](data/review/external_audit_group2_fix_2026-12-04.md)
- [A3 五本平台内容复核](data/review/a3_platform_content.md)
- [外部复验第4组修正](data/review/external_audit_group4_fix_2026-12-04.md)
- [外部复验第4组报告](data/review/external_audit_group4.md)
- [外部复验第3组修正](data/review/external_audit_group3_fix_2026-12-04.md)
- [外部复验第3组报告](data/review/external_audit_group3.md)
- [外部复验第2组报告](data/review/external_audit_group2.md)
- [A3逐条定版/归档（首轮）](data/review/a3_finalization_2026-12-04.md)
- [全库最终复核](data/review/final_library_audit_2026-12-04.md)
- 当前公开台账：`data/review/manual_review_2026-12-03_v11_public.xlsx`

## 待定事项

1. **来源与参考是否对公众显示。** 详情页目前显示「书目来源」和「内容参考」两行。后期考虑隐藏这两行，只留在 `books.json` 里供维护与复核。隐藏前要确认：家长仍能判断版本（ISBN/出版社/版次在正文里保留），且不影响「可追溯」这个初衷。

## 文档入口

1. [产品与信息架构](docs/PRODUCT.md)
2. [内容采集与审核规范](docs/CONTENT_OPS.md)
3. [数据结构与添加书籍](docs/DATA_SCHEMA.md)
4. [技术架构与后续 App](docs/ARCHITECTURE.md)
5. [免费部署指南](docs/DEPLOYMENT.md)
6. [维护与交接清单](docs/HANDOFF.md)
7. [首轮平台调研洞察](docs/RESEARCH_INSIGHTS.md)
8. [四平台采集总结](docs/PLATFORM_SUMMARY.md)

## 当前边界

- 没有账号系统、云数据库、推荐算法或服务器
- 家长推荐保存在提交者浏览器，不会自动汇入公共书单
- 采集器不执行 JavaScript、不登录、不破解验证码；平台拒绝自动访问时使用人工导出流程
- 绝版书、不同译本和版本需要人工核对
- 后续做小程序与 App 时，需要重新评估平台资质、隐私政策和应用商店费用；详见架构文档

## 内容与素材说明

A0 定版后全部使用标题占位；原 4 张英文封面已撤下并暂存档。后续书封须对应中文版本书目，并记录授权或使用条件；Open Library / ISBN 记录只证明书目，不证明封面可用。网站文案、代码与文档由本项目维护。
