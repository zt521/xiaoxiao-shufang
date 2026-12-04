# 免费部署指南

> 2026-12 更新：Cloudflare 已把新项目的入口从 Pages 换到 **Workers（静态资源）**。
> 本文档以 Workers 为主路径，Pages 老流程保留在后面备查。

## 方案 A：Cloudflare Workers + 静态资源（当前主路径）

适合：内部使用、需要 Cloudflare Access 锁访问、仓库可以保持私有。

### 0. 仓库侧已经准备好的东西

| 文件 | 作用 |
|---|---|
| `wrangler.jsonc` | 告诉 wrangler 发哪个目录（`assets.directory = ./dist`） |
| `dist/` | 构建时生成的静态资源暂存目录，已进 `.gitignore`，不进仓库 |

站点本身没有 Worker 脚本，只发静态文件，所以 `wrangler.jsonc` 里不需要 `main`，也不需要 `ASSETS` binding。

### 1. 创建项目

1. <https://dash.cloudflare.com> → **Workers & Pages** → **Create application**
2. 选 **Connect to Git** → 授权 GitHub → 选 `zt521/xiaoxiao-shufang`
3. 按下面这张表填，其余保持默认：

| 字段 | 值 |
|---|---|
| Project name | `xiaoxiao-shufang`（必须与 `wrangler.jsonc` 的 `name` 一致） |
| Build command | 见下方「构建命令」 |
| Deploy command | `npx wrangler deploy`（默认值，不用改） |
| Preview command | `npx wrangler preview`（默认值，不用改） |
| Enable Preview builds | **关闭** |
| Protect with Cloudflare Access | **开启** |

**构建命令**（一行，把站点文件复制进 `dist/`）：

```bash
rm -rf dist && mkdir -p dist/data && cp index.html admin.html app.js admin.js styles.css dist/ && cp -r assets dist/ && cp data/books.js data/books.json dist/data/
```

只复制运行时要用的 12 个文件（约 610 KB）。`scripts/`、`docs/`、`data/review/`、`data/raw/` 都不上传。

**为什么构建命令里不跑 `build_data.py`**：`data/books.js` 已提交在仓库里，`.github/workflows/validate.yml` 会用 `git diff --exit-code` 挡住不同步的 push。部署环境不需要 Python。

### 2. 两个开关的含义

- **Enable Preview builds 关**：每个分支会生成一个 `<hash>.xiaoxiao-shufang.workers.dev` 预览域名，默认公开。内部站不需要，关掉直接消除这个后门。
- **Protect with Cloudflare Access 开**：部署后访问会先要求邮箱验证码，只有被允许的邮箱能进。

### 3. 部署后配置 Access 策略

1. <https://one.dash.cloudflare.com> → **Access → Applications**
2. 找到自动创建的应用（名字同项目），点进去
3. **Policies → Add a policy**：
   - Action：`Allow`
   - Include → `Emails` → 填允许访问的邮箱，一行一个
   - 或 `Emails ending in` → `@你的域名`
4. **Authentication**：确认 `One-time PIN` 已启用（默认开），不需要配 Google/GitHub IdP
5. Session Duration 建议 `24 hours`

### 4. 验证

| 检查 | 期望 |
|---|---|
| 无痕窗口打开站点 | 先跳 Cloudflare Access 登录页，不是书架 |
| 输验证码后 | 书架出现，95 本书 |
| `/data/books.js` | 200，首行 `window.LITTLE_SHELF_BOOKS = [` |
| `/admin.html` | 200 |
| 浏览器控制台 | 无 404 |

### 5. 日常更新

```powershell
cd G:\apk\小小书架
python scripts/build_data.py
python -m unittest discover -s scripts -p 'test_*.py'
git add data/books.json data/books.js
git commit -m "update books"
git push
```

push 到 `main` 后自动重新构建部署，约 20–60 秒。

回滚：Workers 项目 → **Deployments** → 选上一个成功版本 → **Rollback**。

### 6. 绑定自定义域名（可选）

Workers → 项目 → **Settings → Domains & Routes → Add → Custom domain**。

注意：Workers 的自定义域名要求该域名的 NS 托管在 Cloudflare。加完新域名要回 Access 把它也加进应用，否则新域名绕过访问锁。

---

## 方案 B：Cloudflare Pages（老流程，仅老项目适用）

Pages 仍可用，但新功能不再落在它上面。只有两种情况走这条：已经存在的 Pages 项目，或不想用 wrangler。

配置：Framework preset `None`，Build command 留空，**Build output directory** `.`（被拒就填 `/`）。不需要 `wrangler.jsonc`。

---

## 方案 C：GitHub Pages

免费版只支持 **public 仓库**。仓库转 private 后会失效，需要 GitHub Pro。

1. 推到 GitHub → 仓库 **Settings → Pages**
2. Source 选 **Deploy from a branch** → `main` → `/ (root)`
3. 访问 `https://用户名.github.io/仓库名/`

---

## 方案 D：本地 / 内网预览

```powershell
cd G:\apk\小小书架
python scripts/build_data.py
python -m http.server 8080 --bind 127.0.0.1
```

打开 <http://127.0.0.1:8080>。也可以直接双击 `index.html`（`data/books.js` 已生成，`file://` 下核心书单可用）。

---

## 上线前检查

- [ ] `books.js` 已生成并与 `books.json` 同步（`git diff --exit-code -- data/books.js`）
- [ ] 所有书目来源可访问
- [ ] 书封失效时有标题占位
- [ ] 手机端测试通过
- [ ] 访问控制已开启（内部站）
- [ ] 预览构建已关闭，或预览域名同样加了访问锁
- [ ] 书签图标、页面标题、描述已填写
- [ ] 备份已推到 Git 仓库

## 常见问题

### 部署报 `Missing entry-point to Worker script or to assets directory`

仓库根目录没有 `wrangler.jsonc`，或里面的 `assets.directory` 指向的目录不存在。检查构建命令是否真的生成了 `dist/`。

### 页面打开了但书单空白

打开浏览器控制台。通常是 `data/books.js` 不存在或语法错误。执行：

```powershell
python scripts/build_data.py
```

### 部署成功但首页 404

`assets.directory` 与构建产物目录不一致。看构建日志里 `dist/` 是否生成了 `index.html`。

### GitHub Pages 样式丢失

检查所有引用是否使用相对路径。本项目已使用 `styles.css`、`app.js`、`assets/...`，可直接部署到子路径。

### 封面不显示

Open Library 没有对应 ISBN 封面时会返回默认图或失败。页面会显示标题色块。可换成本地授权封面或补有效 ISBN。

### 收藏在不同设备上不同

当前收藏只存本浏览器，这是零后端设计。跨设备同步需要后续账号系统。

### 家长推荐没有出现在维护台

推荐与维护台必须在同一浏览器、同一域名/端口下打开。换浏览器或清理站点数据后不会自动同步。
