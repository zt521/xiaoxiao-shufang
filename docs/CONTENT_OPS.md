# 内容采集与审核规范

## 1. 原则

平台讨论是**选题线索**，不是自动发布的推荐内容。每条公开书单必须经过书目核对、年龄判断和家长视角改写。

严禁把以下内容直接复制进书库：

- 无法核对书名、作者、译本或版本的帖子
- “全网疯抢”“闭眼入”“提升智商”等营销话术
- 医疗、发育、治疗承诺
- 侵犯原文表达的长段摘录
- 来源不明、只有截图没有出处的书单

## 2. 来源分层

| 层级 | 来源 | 用途 |
|---|---|---|
| A | 出版社、图书馆目录、ISBN、Open Library | 核对书名、作者、版本、出版信息 |
| B | 抖音、小红书、贴吧等公开讨论 | 发现家长真实关注点、复读理由、共读场景 |
| C | 编辑判断 | 年龄建议、共读动作、推荐理由 |

公开书库的 `source_urls` 优先保存 A 层书目来源。B 层链接保存在采集候选与审核记录中，不把平台帖子当作书目权威。

## 3. 标准流程

```text
检索词 → 公开页面元数据 → 候选队列 → 去重 → 书目核对 → 年龄与内容审核 → 改写 → 二审 → 发布
```

### 3.1 采集前

在 `data/queries.json` 增加检索词。每条包含：

- `platform`：`douyin` / `xiaohongshu` / `tieba`
- `keyword`：具体书名、年龄段或共读场景
- `scene`：这批内容服务什么选题

### 3.2 自动采集

```powershell
python scripts/collect.py
```

脚本会：

1. 读取 `robots.txt`
2. robots 不允许或无法读取时跳过
3. 请求公开搜索页，保存原始 HTML 到 `data/raw/`
4. 提取同站候选链接与标题到 `data/inbox.jsonl`
5. 输出运行报告

脚本不登录、不执行 JavaScript、不处理验证码、不突破访问控制。平台拒绝自动访问是正常结果，不代表采集失败。

### 3.3 人工导出

当平台必须登录、强制 JavaScript 或出现验证码时：

1. 用正常浏览器人工打开公开搜索页
2. 将页面另存为 HTML
3. 按 `平台__关键词.html` 命名，例如 `douyin__2到3岁绘本.html`
4. 放入 `data/manual-pages/`
5. 执行：

```powershell
python scripts/collect.py --offline-dir data/manual-pages
```

这样保留可复核的原始材料，同时不尝试绕过平台机制。

## 4. 候选队列格式

`data/inbox.jsonl` 每行一个 JSON：

```json
{
  "platform": "xiaohongshu",
  "keyword": "孩子反复读的绘本",
  "title": "候选帖子标题",
  "url": "https://…",
  "captured_at": "2026-12-03T10:00:00+00:00",
  "source_type": "public_search_page",
  "review_status": "needs_review",
  "notes": "需要人工核对书名、版本、年龄和上下文"
}
```

## 5. 审核清单

### 书目

- [ ] 书名、作者、绘者准确
- [ ] 译本与出版社明确
- [ ] ISBN-13 校验位通过，且该书号实际对应本书、本译本、本版次；未知留空
- [ ] 不同版本没有误合并
- [ ] 封面链接能打开，或允许使用标题占位
- [ ] 已绝版 / 仅二手可得的书有明确说明

### 年龄与内容

- [ ] 年龄建议来自内容复杂度，不只看平台标签
- [ ] 页数、文字量、互动方式与年龄段匹配
- [ ] 无恐惧、性别刻板、歧视或危险模仿情节
- [ ] 不承诺智力提升、治疗或发育结果

### 推荐质量

- [ ] `why_read` 回答“为什么值得读”
- [ ] `reading_tip` 是一个可执行的共读动作
- [ ] `summary` 是编辑概括，不是原文搬运
- [ ] 简介、理由、共读动作三者不重复
- [ ] 来源链接可复核

### 发布

- [ ] 具体版本未确认或作者/ISBN冲突的记录保持 `pending`，不进入公开数据包
- [ ] `review_status` 改为 `approved`
- [ ] 运行 `python scripts/build_data.py`
- [ ] 本地页面检查年龄、搜索与详情
- [ ] 更新 `updated_at`
- [ ] Git 提交信息写明新增 / 修正内容

## 6. 去重规则

按顺序判断：

1. ISBN 相同：优先合并，保留最完整记录
2. 书名 + 作者相同，ISBN 不明：人工确认是否同版
3. 同书名不同作者：保留为不同书
4. 同书不同译本：按实际版本分开，不混用封面

## 7. 更新频率

- 新候选：每周集中审核一次
- 失效封面与链接：每月检查
- 年龄错误与用户反馈：收到后 7 天内处理
- 绝版 / 版本变化：每季度复查

## 8. 版权与隐私

- 只保存必要元数据，不整站镜像
- 不发布儿童照片、姓名、学校或账号信息
- 家长推荐导出前提醒提交者删除个人信息
- 书封版权归权利人；商业上线前核对使用条件，必要时改为自有插画或官方授权素材

## 9. MediaCrawler 工作流

### 9.1 安装与配置

本项目使用 `D:\tools\MediaCrawler`，Python 环境为 `.venv`。默认 JSONL 存储，无需数据库。

建议首批参数：

- 每个平台 2–3 个关键词
- 每个关键词 5–8 条内容
- 每条正文 3–5 条一级评论
- 不下载图片和视频
- 并发保持 1
- 使用可见浏览器完成扫码登录

### 9.2 Windows 代理变量修复

本机 `NO_PROXY` 含 `[::1]`，httpx 会误报 `Invalid port: ':1]'`。不要改系统全局变量，使用包装进程：

```powershell
$code="import os,runpy,sys; os.environ['NO_PROXY']='127.0.0.1,localhost'; os.environ['no_proxy']='127.0.0.1,localhost'; sys.argv=['main.py']+sys.argv[1:]; runpy.run_path('main.py',run_name='__main__')"
& 'D:\tools\MediaCrawler\.venv\Scripts\python.exe' -c $code @args
```

### 9.3 原始数据目录

```text
data/raw/mediacrawler/
├── xhs/xhs/jsonl/search_contents_YYYY-MM-DD.jsonl
├── xhs/xhs/jsonl/search_comments_YYYY-MM-DD.jsonl
├── bili/...
└── tieba/...
```

`data/raw/` 默认不提交 Git，避免保存登录态、临时链接和大段平台原文。

### 9.4 解析候选

```powershell
python scripts/process_mediacrawler.py
```

输出：

- `data/review/mediacrawler_candidates.json`：去重候选、年龄线索、信号、来源
- `data/review/mediacrawler_report.md`：人工审核用表格报告

解析器只采用《书名号》明确标题，合并标点别名，过滤无正文且仅出现一次的评论碎片。所有候选都是 `needs_review`。

贴吧额外过滤：绘画教程、考试资料、网盘下载、加盟广告、明星吧刊和明显超龄讨论。原始与过滤后数量会同时写入报告。

贴吧登录必须使用与 MediaCrawler 相同的系统 Chrome（`channel="chrome"`）。Playwright 自带 Chromium 保存的登录态可能无法被识别。百度安全验证需要人工完成，不做自动绕过。

### 9.5 登录状态

- 小红书：2026-12-03 已扫码登录并完成首轮采集
- 抖音：2026-12-03 已扫码登录并完成首轮采集
- B 站：2026-12-03 已扫码登录并完成首轮采集
- 贴吧：2026-12-03 已通过系统 Chrome 完成百度验证、扫码登录和首轮采集
- 抖音：尚未配置登录态，待补采

登录失效时不要反复重启。先由 FL 完成扫码，再运行任务。

