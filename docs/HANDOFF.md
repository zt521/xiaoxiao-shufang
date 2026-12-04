# 小小书架 · 项目交接文档

> 交接日期：2026-12-04
> 项目阶段：网页版首版完成，A0–A3全部候选形成决策；A3重开补证后6本入库；外部书目复验第1–4组共91条已按建议修正；A3五本完成平台内容复核（摘要按抖音/小红书讲解重写，书目身份仍为书店页与编目）；全库本地最终复核完成；归档项与1条排除记录待补具体版证据
> 文档目标：让新的维护者不依赖原开发者，也能启动、更新、采集、审核、部署和回滚项目

---

## 1. 项目一句话说明

“小小书架”是一个帮助 0–6 岁孩子家长选书的静态网站。核心功能是按年龄、主题和陪读时间找书，查看推荐理由与共读方法，收藏书籍，并提交家长推荐。

项目当前没有服务器、没有云数据库、没有账号系统。网页、书库和采集结果都保存在本地 Git 仓库中，可部署到免费静态托管平台。

---

## 2. 当前交付状态

| 模块 | 状态 | 说明 |
|---|---|---|
| 响应式网页版 | 已完成 | 桌面与手机布局均已验证 |
| 公共书库 | 95 本已发布（另 1 条排除） | A0–A3定版完成；A3重开补证新增5本；外部复验第1组修正后2本转approved；第2–4组只改字段；A3五本按平台讲解重写摘要；96条记录中95条approved；全库本地一致性复核通过 |
| 年龄筛选 | 已完成 | 0–1、1–2、2–3、3–4、4–5、5–6 |
| 主题筛选与搜索 | 已完成 | 支持书名、作者、简介、标签搜索 |
| 随机选书 | 已完成 | 可从当前年龄范围随机抽一本 |
| 书籍详情 | 已完成 | 推荐理由、简介、共读动作、书目来源 |
| 收藏 | 已完成 | 浏览器 localStorage，多设备不同步 |
| 家长推荐 | 已完成 | 本地暂存、导出 JSON、维护台查看 |
| 审核后台 | 本地工具 | 不是云端后台，不能汇总其他用户推荐 |
| 通用采集脚本 | 已完成 | `scripts/collect.py`，遵守 robots |
| MediaCrawler 解析 | 已完成 | 支持小红书、抖音、B 站、贴吧 |
| 四平台首轮采集 | 已完成 | 原始 192 正文 / 836 评论 |
| 过滤后数据 | 已完成 | 180 正文 / 806 评论 |
| 候选书目 | 162 个 | 原始采集状态保持历史needs_review；最终决策为78通过、7合并、22排除、55补证归档 |
| 人工审核队列 | A0–A3全部决策 | v15工作簿已回填A0 12 + A1 63 + A2 75 + A3 12（6通过/6归档）；v14保留为上一版快照；无待审核 |
| 免费部署 | 文档就绪 | Cloudflare Pages / GitHub Pages |
| 小程序 | 未开发 | 仅架构规划 |
| Android | 未开发 | 建议先 PWA / TWA |
| iOS | 未开发 | 原生上架涉及 Apple 开发者费用 |

---

## 3. 项目位置与仓库

- 项目目录：`G:\apk\小小书架`
- Git 分支：`main`
- 当前仓库：本地 Git，远程已配置为 https://github.com/zt521/xiaoxiao-shufang（2026-12-04 首次推送，main 已同步）
- 最近提交：
  - `1289575` Add Tieba crawl and four-platform review pipeline
  - `2bf22d3` Add Bilibili crawl and three-platform summary
  - `8aaafe1` Add Douyin crawl and cross-platform review batch
  - `12bba0c` Add MediaCrawler research pipeline and first review batch
  - `dff561c` Build little shelf static reading site

接手后第一件事：把仓库推到团队自己的 Git 平台，并设置备份。

---

## 4. 技术栈

| 层 | 技术 |
|---|---|
| 前端 | 原生 HTML / CSS / JavaScript |
| 数据 | JSON |
| 浏览器数据包 | 自动生成的 `data/books.js` |
| 本地预览 | Python `http.server` |
| 数据校验 | Python 3.11 |
| 内容采集 | MediaCrawler + 自写解析脚本 |
| 部署 | Cloudflare Pages / GitHub Pages |
| 版本管理 | Git |

不需要 Node 构建，不需要 npm install，不需要数据库。

---

## 5. 目录结构

```text
小小书架/
├── index.html                  # 网站首页
├── styles.css                  # 视觉与响应式布局
├── app.js                      # 筛选、搜索、收藏、详情、推荐
├── admin.html                  # 本地家长推荐维护台
├── admin.js                    # 维护台逻辑
├── assets/
│   ├── favicon.svg             # 站点图标
│   └── covers/                 # 4 张本地书封
├── data/
│   ├── books.json              # 公共书库唯一事实源
│   ├── books.js                # 自动生成，不要手工修改
│   ├── queries.json            # 通用采集检索词
│   ├── inbox.jsonl             # 通用采集候选
│   ├── raw/                    # 原始采集数据，默认不提交 Git
│   └── review/                 # 已整理的候选与报告
├── scripts/
│   ├── build_data.py           # 校验 books.json 并生成 books.js
│   ├── collect.py              # 通用公开页面元数据采集
│   ├── process_mediacrawler.py # MediaCrawler 结果解析、过滤、去重
│   └── tieba_login.py          # 贴吧系统 Chrome 人工验证与登录
├── docs/                       # 产品、内容、架构、部署、调研文档
└── .github/workflows/          # 数据与脚本校验
```

---

## 6. 接手者第一小时

### 6.1 检查环境

```powershell
python --version
git --version
node --version
```

当前环境：

- Python 3.11.9
- Git 2.56.0
- Node 24.22.0
- MediaCrawler：`D:\tools\MediaCrawler`
- MediaCrawler Python：`D:\tools\MediaCrawler\.venv\Scripts\python.exe`

### 6.2 启动网站

```powershell
cd G:\apk\小小书架
python scripts/build_data.py
python -m http.server 8080 --bind 127.0.0.1
```

打开：<http://127.0.0.1:8080>

也可以直接双击 `index.html`，但剪贴板等浏览器能力建议通过本地 HTTP 服务验证。

### 6.3 必读文档顺序

1. `README.md`
2. `docs/PRODUCT.md`
3. `docs/DATA_SCHEMA.md`
4. `docs/CONTENT_OPS.md`
5. `docs/ARCHITECTURE.md`
6. `docs/DEPLOYMENT.md`
7. `docs/PLATFORM_SUMMARY.md`
8. `docs/RESEARCH_INSIGHTS.md`

---

## 7. 日常更新书库

### 7.1 唯一事实源

只修改 `data/books.json`。不要直接修改 `data/books.js`。

### 7.2 标准流程

```powershell
cd G:\apk\小小书架
# 1. 编辑 data/books.json
# 2. 校验并生成浏览器数据包
python scripts/build_data.py
# 3. 本地预览
python -m http.server 8080 --bind 127.0.0.1
# 4. 检查新增书的年龄、搜索、详情、收藏
# 5. 提交
git add data/books.json data/books.js
git commit -m "Add reviewed book: 书名"
```

### 7.3 发布前检查

- [ ] 书名、作者、译者、绘者准确
- [ ] 年龄区间唯一且合理
- [ ] ISBN 或书目来源可核对
- [ ] 封面存在或使用标题占位
- [ ] 简介、推荐理由、共读动作不重复
- [ ] 无医疗、发育、能力提升承诺
- [ ] `review_status` 为 `approved`
- [ ] `python scripts/build_data.py` 通过
- [ ] 手机端无横向滚动
- [ ] Git 已提交

---

## 8. 家长推荐处理

当前推荐保存在提交者浏览器中，不会自动上传。

维护者流程：

1. 家长在网页提交推荐
2. 家长导出 JSON
3. 维护者保存导出文件
4. 按书目规范核对
5. 手动写入 `data/books.json`
6. 审核通过后运行构建脚本

注意：清除浏览器数据会丢失未导出的推荐。维护台只能读取当前浏览器、当前域名/端口的数据。

---

## 9. MediaCrawler 采集交接

### 9.1 安装信息

- 安装目录：`D:\tools\MediaCrawler`
- 虚拟环境：`D:\tools\MediaCrawler\.venv`
- 默认存储：JSONL
- 浏览器模式：标准 Playwright 模式
- 当前登录态：
  - 小红书：已登录
  - 抖音：已登录
  - B 站：已登录
  - 贴吧：已通过系统 Chrome 登录

登录态可能过期。过期后需要重新扫码，不要把 Cookie 写进文档或 Git。

### 9.2 Windows 代理问题

本机 `NO_PROXY` 含 `[::1]`，httpx 会报 `Invalid port: ':1]'`。

不要修改系统全局环境。运行 MediaCrawler 时使用包装进程：

```powershell
$code="import os,runpy,sys; os.environ['NO_PROXY']='127.0.0.1,localhost'; os.environ['no_proxy']='127.0.0.1,localhost'; sys.argv=['main.py']+sys.argv[1:]; runpy.run_path('main.py',run_name='__main__')"
& 'D:\tools\MediaCrawler\.venv\Scripts\python.exe' -c $code @args
```

### 9.3 推荐采集参数

- 每个平台 2–3 个关键词
- 每个关键词 5–8 条内容
- 每条 3–5 条一级评论
- 不下载图片和视频
- 并发保持 1
- 使用可见浏览器完成登录

### 9.4 贴吧专项

贴吧首页可能出现百度安全验证，且 MediaCrawler 必须使用系统 Chrome 才能识别登录态。

```powershell
cd G:\apk\小小书架
& 'D:\tools\MediaCrawler\.venv\Scripts\python.exe' scripts/tieba_login.py
```

脚本会打开系统 Chrome，等待人工完成验证和登录，检测到 `STOKEN` 或 `PTOKEN` 后自动关闭。

贴吧噪声高，解析器已过滤：

- 绘画教程、画师课程
- 考试试卷、密卷
- 网盘与电子版下载
- 加盟与招商广告
- 明星吧刊
- 明显超龄讨论

### 9.5 解析四平台结果

```powershell
cd G:\apk\小小书架
python scripts/process_mediacrawler.py
```

输出：

- `data/review/mediacrawler_candidates.json`
- `data/review/mediacrawler_report.md`
- `data/review/manual_review_2026-12-03_v15_public.xlsx`：当前公开仓库版主工作簿，已移除平台 Evidence 表
- `data/review/manual_review_2026-12-03_v15.csv`：同结构导出
- `data/review/manual_review_2026-12-03_v15.xlsx`：当前本地证据副本，含 Evidence 与 External Audit 表，已被 `.gitignore` 排除
- `data/review/manual_review_2026-12-03_v13.xlsx`、`v13.csv`、`v13_public.xlsx`：上一版快照，保留不覆盖
- `data/review/manual_review_2026-12-03_v7_public.xlsx`、`v7.xlsx`、`v7.csv`：上一版快照，保留不覆盖
- `data/review/manual_review_2026-12-03_v6_public.xlsx`、`v6.xlsx`、`v6.csv`：更早快照，保留不覆盖
- `data/review/manual_review_2026-12-03_v5_public.xlsx`、`v5.xlsx`、`v5.csv`：上一版快照，保留不覆盖
- `data/review/manual_review_2026-12-03_v3/v2/v1.xlsx`：阶段版本，仅本地保留
- `data/review/manual_review_2026-12-03.xlsx`：v1 原版，保留不覆盖
- `data/review/manual_review_2026-12-03.md`：本批次审核说明与结论
- `data/review/audit_cross_platform.md`：跨平台重复候选核查
- `data/review/audit_priority_8.md`：HANDOFF 优先 8 本核查
- `data/review/audit_existing_books.md`：现有 18 本书版本审查
- `data/review/audit_risks.md`：全量风险、系列拆册与别名冲突筛查
- `data/review/a0_finalization_2026-12-03.md`：A0 定版、修复台账与验证结果
- `data/review/a1_finalization_2026-12-04.md`：A1 63 条审核、10 本入库与证据边界
- `data/review/a1_series_picture.md`：A1 系列/套装核验
- `data/review/a1_original_ai.md`：A1 原创/AI 自制核验
- `data/review/a2_finalization_2026-12-04.md`：A2 75 条审核、58 本入库与版本边界
- `data/review/a2_batch1.md` 至 `a2_batch5.md`：A2 五批逐条核验表

解析器会：

1. 识别平台
2. 过滤贴吧噪声
3. 提取《书名号》明确标题
4. 合并标点别名
5. 汇总正文与评论提及
6. 提取年龄线索
7. 标记复读、负评、营销、原创/AI 等信号
8. 匹配现有书库
9. 全部标记为 `needs_review`

原始数据在 `data/raw/`，默认不提交 Git。

---

## 10. 当前四平台数据

| 平台 | 原始正文 | 原始评论 | 过滤后正文 | 过滤后评论 |
|---|---:|---:|---:|---:|
| 小红书 | 60 | 300 | 60 | 300 |
| 抖音 | 42 | 196 | 42 | 196 |
| B 站 | 60 | 266 | 60 | 266 |
| 贴吧 | 30 | 74 | 18 | 44 |
| 合计 | 192 | 836 | 180 | 806 |

候选书目：162 个
匹配现有书库：6 个
状态：全部待人工审核

---

## 11. 优先审核书目

### 11.1 第一批：跨平台重复 6 条

1. 《抱抱》（B站、抖音、小红书）
2. 《猜猜我有多爱你》（抖音、贴吧）
3. 《好饿的毛毛虫》（抖音、小红书）
4. 《我爸爸》（B站、抖音）
5. 《我妈妈》（B站、抖音）
6. 《橡树林的故事》（B站、抖音）

这 6 条优先核对是否同一作品、同一译本、同一版本；《橡树林的故事》为 8 本系列，不能当单册直接入库。

### 11.2 HANDOFF 优先 8 本

1. 《抱抱》
2. 《猜猜我有多爱你》
3. 《好饿的毛毛虫》
4. 《波西和皮普》
5. 《妈妈买绿豆》
6. 《爷爷一定有办法》
7. 《蚂蚁和西瓜》
8. 《田鼠阿佛》

### 11.3 现有书库匹配 6 条

《好饿的毛毛虫》《猜猜我有多爱你》《小黑鱼》《田鼠阿佛》《蚂蚁和西瓜》《爷爷一定有办法》。

这 6 条已修正或补全现有记录，没有新增重复。现有书库原来的 7 本英文混版与《棕色的熊》ISBN 错配已处理；具体中文版未确认或同名冲突的记录保持 `pending`（现已清零，1 条改为排除），不进入公开数据包。详见 `data/review/a0_finalization_2026-12-03.md`。

### 11.4 审核重点

- 作者、译者、绘者
- 出版社与版本
- ISBN
- 系列册数与季数
- 适读年龄
- 封面授权
- 是否存在明显负面体验
- 是否为原创/AI/自制内容

审核工作簿：`data/review/manual_review_2026-12-03_v15.xlsx`。`A0`–`A3` 共162条已形成决策；A3的12条中6条单册入库（5条为2026-12-04重开补证后新增）、6条补证归档。外部复验第1–4组共91条修正已回填（见 `external_audit_group1_applied.json`、`external_audit_group2_applied.json`、`external_audit_group3_applied.json`、`external_audit_group4_applied.json`），其余5条（A3五本）书目身份仍只有书店页与馆藏编目，但已于 2026-12-04 做过平台内容复核（`a3_platform_content.json`：摘要按抖音/小红书的整本朗读与讲解重写，两条以上互证才写；平台内容不作书目证据）。下一步只针对归档和pending补证；候选的 `source_urls` 是 B 层平台线索，不能直接当书目权威。

---

## 12. 部署交接

### 12.1 推荐方案

Cloudflare Pages：

- Framework：None
- Build command：`python scripts/build_data.py`
- Output directory：`.`
- 自定义域名：绑定 FL 已有域名

### 12.2 备用方案

GitHub Pages：

- 分支：`main`
- 目录：`/ (root)`

### 12.3 部署前必须提供

- [x] Git 远程仓库地址：https://github.com/zt521/xiaoxiao-shufang
- [ ] Cloudflare / GitHub 账号
- [ ] 域名注册商账号
- [ ] DNS 管理权限
- [ ] 隐私政策与联系方式
- [ ] 书封授权确认

---

## 13. 故障排查

### 13.1 页面书单为空

检查：

```powershell
python scripts/build_data.py
```

确认 `data/books.js` 存在且为数组。

### 13.2 MediaCrawler 报 Invalid port

使用本文第 9.2 节的包装进程。

### 13.3 贴吧找不到登录按钮

通常是百度安全验证或登录态失效。使用 `scripts/tieba_login.py` 人工完成验证。

### 13.4 贴吧登录态仍不被识别

确认人工登录脚本使用 `channel="chrome"`，与 MediaCrawler 一致。不要使用 Playwright 自带 Chromium 保存贴吧登录态。

### 13.5 收藏或推荐消失

检查是否更换浏览器、域名、端口，或清理了站点数据。当前数据只存本地。

### 13.6 封面不显示

使用标题占位。后续可补本地授权封面，并更新 `docs/ASSETS.md`。

---

## 14. 安全与隐私

- 不提交 Cookie、登录态、浏览器配置目录
- 不提交平台原始数据到公开仓库
- 不发布儿童姓名、照片、学校、账号
- 不把网盘、电子下载、盗版资源写入公共书库
- 不复制平台长篇原文，只保存链接、标题和人工概括
- 书封版权归权利人，商业上线前核对授权

---

## 15. 成本与后续 App

### 当前成本

- 网页托管：免费
- 域名：FL 已有
- 数据库：无
- 采集工具：本地开源
- 书封：当前使用公开书目服务与本地下载，商业使用需复核

### 后续路线

1. 小程序：复用 JSON，增加微信云开发推荐队列
2. Android：优先 PWA / TWA
3. iOS：先 PWA；原生上架涉及 Apple Developer Program 费用

不要把“全免费”理解为 iOS 原生上架也零成本。

---

## 16. 维护节奏

### 每周

- 审核新候选
- 更新书库
- 检查家长推荐导出
- 提交 Git

### 每月

- 检查封面与来源链接
- 清理重复主题
- 备份仓库
- 检查部署状态

### 每季度

- 复查年龄与绝版情况
- 更新版权说明
- 评估是否需要云端推荐队列
- 复盘采集关键词

---

## 17. 紧急回滚

如果一次更新导致页面异常：

```powershell
git log --oneline -10
git checkout <上一个正常提交>
python scripts/build_data.py
```

确认本地正常后重新部署。不要在生产环境直接改生成文件。

---

## 18. 接手检查清单

- [ ] 已阅读全部核心文档
- [ ] 已启动本地网站
- [ ] 已理解 books.json 是唯一事实源
- [ ] 已运行 build_data.py
- [ ] 已理解候选书目不会自动发布
- [x] 已打开审核工作簿并完成 `A0` 定版（v2）
- [x] 已完成 `A1` 63 条审核（v3）：10 条入库、20 条排除、33 条归档补证
- [x] 已完成 `A2` 75 条审核（历史v4）：58 条入库、1 条合并、2 条排除、14 条归档补证
- [x] 已完成 `A3` 12条审核（v14）：6条入库（含重开补证5条）、6条补证归档
- [x] 已完成外部书目复验第1组23条修正（2本转approved，5条conflict字段纠正）
- [x] 已完成外部书目复验第2组23条修正（补2个缺失年份、2条机构译者、3条删去无据装帧断言）
- [x] 已完成外部书目复验第3组23条修正（18条摘要按同ISBN页简介改写、7条推荐语/共读动作同步、3条删装帧断言、11条补页数、4条只留年份）
- [x] 已完成外部书目复验第4组22条修正（20条摘要按同ISBN页简介改写、16条推荐语/共读动作同步、3条删装帧断言、1条同ISBN新版补页数、4条只留年份）
- [x] 已完成 A3 五本平台内容复核（MediaCrawler 跑抖音/小红书/B站，5条摘要按用户朗读与讲解重写，身份字段未动）
- [x] 全库96条本地最终复核通过；92条公开数据与台账一致；外部逐本重验只覆盖 External Audit 列出的部分
- [ ] 已从 `A3` 继续剩余常规候选审核
- [ ] 已检查四个平台登录态
- [x] 已配置 Git 远程仓库（main 已推送）
- [ ] 已配置静态托管
- [ ] 已绑定域名
- [ ] 已确认书封授权
- [ ] 已备份待审核数据
- [ ] 已知晓 iOS 原生上架费用

---

## 19. 交接双方确认

交接人：________________
接手人：________________
交接日期：________________
Git 远程仓库：________________
部署地址：________________
域名：________________
后续负责人：________________
