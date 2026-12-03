# 免费部署指南

## 方案 A：Cloudflare Pages（推荐）

适合已有域名、希望绑定自定义域名的情况。

### 1. 准备 Git 仓库

```powershell
cd G:\apk\小小书架
git init
git add .
git commit -m "initial little shelf website"
```

把仓库推到 GitHub、GitLab 或 Cloudflare 代码空间支持的仓库。

### 2. 创建 Pages 项目

1. 登录 Cloudflare
2. 进入 **Workers & Pages → Create application → Pages**
3. 连接 Git 仓库
4. 构建配置：

| 配置 | 值 |
|---|---|
| Framework preset | None |
| Build command | `python scripts/build_data.py` |
| Build output directory | `.` |
| Root directory | 项目根目录 |

如果平台没有 Python，也可不配置构建命令，直接提交生成后的 `data/books.js`。

### 3. 绑定已有域名

1. 进入 Pages 项目的 **Custom domains**
2. 添加 FL 已有域名或子域名，例如 `books.example.com`
3. 按 Cloudflare 提示修改 DNS CNAME
4. 等待证书生效

如果域名不在 Cloudflare，只需按提示添加 CNAME 记录。

### 4. 验证

- 首页可打开
- 六个年龄按钮可用
- 搜索、收藏、详情正常
- 手机宽度无横向滚动
- `data/books.js` 返回 200
- 浏览器控制台无报错

## 方案 B：GitHub Pages

适合仓库公开、想快速得到一个免费网址的情况。

1. 把项目推到 GitHub
2. 仓库 **Settings → Pages**
3. Source 选择 **Deploy from a branch**
4. 分支选择 `main`，目录选择 `/ (root)`
5. 保存后等待发布
6. 访问 `https://用户名.github.io/仓库名/`

已有域名可在 Pages 设置中填写 Custom domain，并按提示配置 DNS。

## 方案 C：本地 / 内网预览

```powershell
python scripts/build_data.py
python -m http.server 8080 --bind 127.0.0.1
```

打开 <http://127.0.0.1:8080>。

## 自定义域名前的检查

- [ ] `books.js` 已生成并与 `books.json` 同步
- [ ] 所有书目来源可访问
- [ ] 书封失效时有标题占位
- [ ] 手机端测试通过
- [ ] 隐私政策与联系方式已补充
- [ ] 如果启用统计，已避免采集儿童个人信息
- [ ] 书签图标、页面标题、描述已填写
- [ ] 备份已推到 Git 仓库

## 常见问题

### 页面打开了但书单空白

打开浏览器控制台。通常是 `data/books.js` 不存在或语法错误。执行：

```powershell
python scripts/build_data.py
```

### GitHub Pages 样式丢失

检查所有引用是否使用相对路径。本项目已使用 `styles.css`、`app.js`、`assets/...`，可直接部署到子路径。

### 封面不显示

Open Library 没有对应 ISBN 封面时会返回默认图或失败。页面会显示标题色块。可换成本地授权封面或补有效 ISBN。

### 收藏在不同设备上不同

当前收藏只存本浏览器，这是零后端设计。跨设备同步需要后续账号系统。

### 家长推荐没有出现在维护台

推荐与维护台必须在同一浏览器、同一域名/端口下打开。换浏览器或清理站点数据后不会自动同步。
