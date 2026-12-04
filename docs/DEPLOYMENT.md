# 免费部署指南

> 2026-12-04 实测结论：
> **Cloudflare Workers（静态资源）在本账号上不可用** —— `wrangler deploy` 上传成功，
> 但所有请求返回 `500 / error code: 1101`，本地 `wrangler dev` 完全正常。
> 同时 Workers Builds 被账号级封禁。
> **Pages Direct Upload 可用**，当前站点就跑在这条路径上。

## 当前线上

| 项 | 值 |
|---|---|
| 自定义域名（对外） | `https://ztcx.kdns.fr` |
| 默认地址（调试） | `https://xiaoxiao-shufang.pages.dev` |
| 部署方式 | 本机 `wrangler pages deploy`（Direct Upload，不经云端构建） |
| 访问控制 | 公开访问，未启用 Access；靠 `noindex` 阻止搜索引擎收录 |
| 构建产物 | `./dist`，本地生成，已进 `.gitignore` |

> 域名 `ztcx.kdns.fr` 是 kdns.fr（DNS 托管在 nebus.fr）下的免费子域，通过 CNAME 拉平指向 Pages。
> 根域所有权不在我们手上，服务方关停则域名失效。长期使用建议换自有域名。

---

## 1. 本机准备（只需做一次）

```powershell
# npm 走国内镜像
npm config set registry https://registry.npmmirror.com --location=user

# 安装 wrangler
npm install -g wrangler@4

# 登录（浏览器 OAuth，窗口约两分钟）
wrangler.cmd login
```

> PowerShell 执行策略会拦 `.ps1`，所以命令一律用 `.cmd` 后缀：
> `wrangler.cmd`、`npm.cmd`、`npx.cmd`。直接敲 `wrangler` 会报「无法加载文件」。

## 2. 生成 dist 并部署

```powershell
cd G:\apk\小小书架

# 1) 先确认数据同步
python scripts/build_data.py

# 2) 生成静态产物（12 个文件，约 610 KB）
if (Test-Path dist){  Remove-Item dist -Recurse -Force }
New-Item -ItemType Directory -Path dist\data -Force | Out-Null
Copy-Item index.html,admin.html,app.js,admin.js,styles.css dist\
Copy-Item assets dist\ -Recurse
Copy-Item data\books.js,data\books.json dist\data\

# 3) 部署
wrangler.cmd pages deploy
```

`wrangler.jsonc` 里的 `pages_build_output_dir = ./dist` 会让 `wrangler pages deploy`
自动读取 `dist/`，不需要再传目录参数。

成功输出形如：

```
✨ Success! Uploaded 12 files
✨ Deployment complete! Take a peek over at https://<hash>.xiaoxiao-shufang.pages.dev
```

生产地址仍是 `https://xiaoxiao-shufang.pages.dev`。

**为什么只上传 12 个文件**：`scripts/`、`docs/`、`data/review/`、`data/raw/` 一个都不发。
`data/review/` 下的证据件本来就该留在本地。

**为什么不跑 `build_data.py` 再部署**：`data/books.js` 已提交在仓库里，
`.github/workflows/validate.yml` 用 `git diff --exit-code` 挡住不同步的 push。
部署只需要现成的产物。

## 3. 配置 Cloudflare Access（可选，当前未启用）

> 当前站点是**公开**的，链接发给朋友直接用，不经过登录页。
> 靠 `index.html` 的 `<meta name="robots">` 和 `_headers` 的 `X-Robots-Tag`
> 阻止搜索引擎收录。若日后需要限制访问，按下面步骤开锁。

Pages 项目默认**完全公开**。锁访问：

1. <https://one.dash.cloudflare.com> → **Access → Applications → Add an application → Self-hosted**
2. Application name：`小小书架`
3. Public hostname：`xiaoxiao-shufang.pages.dev`
4. Session Duration：`24 hours`
5. **Add policy**：
   - Action：`Allow`
   - Include → `Emails` → 允许访问的邮箱，一行一个
6. **Login methods**：确认 `One-time PIN` 已启用（默认开，不需要配 IdP）
7. 保存

再建第二条应用覆盖预览域名 `*.xiaoxiao-shufang.pages.dev`，策略同上。
**漏了这条，每次部署生成的 `<hash>.xiaoxiao-shufang.pages.dev` 就是公开后门。**

验证：无痕窗口打开站点，应该先跳 Cloudflare Access 登录页。

## 4. 验证清单

| 检查 | 期望 |
|---|---|
| 无痕打开生产地址 | 先要邮箱验证码 |
| 输码后首页 | 书架出现，标题「小小书架 · 0–6 岁孩子的选书桌」 |
| `/data/books.js` | 200，`window.LITTLE_SHELF_BOOKS = [` |
| `/admin.html` | 308 → `/admin`，200 |
| 浏览器控制台 | 无 404 |

## 5. 日常更新

```powershell
cd G:\apk\小小书架
python scripts/build_data.py
python -m unittest discover -s scripts -p 'test_*.py'
git add data/books.json data/books.js
git commit -m "update books"
git push

# 重新生成 dist 并部署（第 2 节的第 2、3 步）
```

回滚：Pages 项目 → **Deployments** → 选上一版 → `⋯` → **Rollback**。

## 6. 自定义域名（可选）

Pages 项目 → **Custom domains** → 加域名 → 按提示加 CNAME → 等证书。

Pages 支持域名 NS 不在 Cloudflare 的情况（纯 CNAME 即可）。
**加完记得回 Access 把新域名也加进应用。**

---

## 方案 B：GitHub Pages（备用）

仓库目前是 public，可以立刻用。缺点是站点完全公开，且仓库转 private 后失效（需 GitHub Pro）。

仓库 **Settings → Pages** → Deploy from a branch → `main` / `/ (root)`。

## 方案 C：本地预览

```powershell
cd G:\apk\小小书架
python -m http.server 8080 --bind 127.0.0.1
```

打开 <http://127.0.0.1:8080>。也可以直接双击 `index.html`。

---

## 已知问题

### Workers 路线为什么放弃

| 现象 | 证据 |
|---|---|
| `wrangler deploy` 上传成功 | `Success! Uploaded 12 files` |
| 所有路径 500 | `/`、`/app.js`、`/data/books.js`、甚至不存在的路径全部 500 |
| 响应体 | `error code: 1101`（Worker threw exception） |
| 本地 `wrangler dev` | `/`、`/app.js`、`/data/books.js` 全 200 |
| `wrangler tail` | `Cannot tail a Worker which only has assets` |

配置本身是对的（本地全绿），失败在平台侧，与本账号 Workers Builds 被封是同一状态。
那个 Worker 已删除，不要再往这条路走。

### 部署成功但首页 404

`dist/` 没生成或为空。检查第 2 节的 `Copy-Item` 是否报错。

### 账号级限制：Workers Builds 被封

2026-12-04 首次创建 Workers 项目时，控制台返回：

```
Your account is blocked from using Workers Builds.
Contact abusereply@cloudflare.com.
```

这是**账号级**限制，不是项目配置问题。`wrangler pages deploy` 不受影响，
所以当前部署路径照常可用。

申诉已发至 `abusereply@cloudflare.com`（Trust & Safety），
**工单号 `#24053518`**（2026-12-04 建立）。
对方回的是 Zendesk 自动分诊回执，要求在线上方补「工单号 + 详细说明」。
跟进要点：同一线程回复、不改主题、说明这是**自己账号被限制的申诉**
而不是第三方滥用举报。

**不要为此注册第二个账号** —— 会被判成规避封禁，原账号更难恢复。

### `wrangler` 命令报「无法加载文件」

PowerShell 执行策略拦 `.ps1`。改用 `wrangler.cmd`。

### 封面不显示

Open Library 没有对应 ISBN 封面时返回默认图或失败，页面显示标题色块。

### 收藏在不同设备上不同

收藏只存本浏览器，零后端设计。

### 家长推荐没有出现在维护台

推荐与维护台必须在同一浏览器、同一域名下打开。
