# QCL-SUAT 超导量子计算实验室主页

深圳理工大学（SUAT）超导量子计算实验室学术网站，部署于 GitHub Pages。

🔗 **在线访问**：https://qcl-suat.github.io

## 技术栈

- **静态站点生成**：Jekyll 4.4（无外部 Jekyll 插件，SEO 元数据与双语 sitemap 由模板直接生成）
- **部署平台**：GitHub Pages（GitHub Actions 自动构建、质检、加密并部署）
- **多语言**：中文（默认）/ 英文，`_data/i18n/` 管理界面文案，`_includes/lang-context.html` 统一计算互链
- **主题**：自定义深靛蓝×琥珀金暗色主题与暖墨×金亮色主题，CSS 变量切换
- **资源加密**：StaticCrypt + 多用户密钥包装（AES-256-CBC / PBKDF2）

## 项目结构

```
├── _config.yml              # Jekyll 配置与团队分组定义（team_groups）
├── _data/
│   ├── i18n/                # 中英文界面文案（zh.yml / en.yml）
│   ├── team.yml             # 团队成员数据
│   ├── research.yml         # 研究方向数据
│   ├── publications.yml     # 发表论文与预印本列表
│   ├── funding.yml          # 资助基金列表
│   └── join.yml             # 招聘岗位与课题数据
├── _includes/
│   ├── pages/               # 6 个双语共享页面正文模板（home/research/team/news/publications/join）
│   ├── lang-context.html    # 单一语言上下文与中英互链计算
│   ├── head-seo.html        # 双语标题、描述、Open Graph、hreflang 与 JSON-LD
│   └── ...                  # nav、hero、footer 与各类卡片组件
├── _layouts/                # 页面布局模板（default / post / research-detail）
├── _posts/                  # 中文新闻动态（front matter 含 body_en 与 permalink_en）
├── _research/               # 中文研究方向详情（Jekyll Collection）
├── assets/
│   ├── css/main.css         # 样式（含暗色/亮色主题变量与响应式布局）
│   ├── js/main.js           # 主题切换与导航交互
│   └── img/                 # 图片资源（研究配图含 .webp/.jpg，team/ 存成员头像）
├── en/                      # 英文页面入口与英文新闻/研究详情镜像（.md）
├── scripts/
│   ├── check-site.py        # 全站质检门禁（构建后运行，CI 同步拦截）
│   ├── check_portability.py # 跨机可移植性门禁（扫描机器耦合路径，CI 同步拦截）
│   ├── encrypt-multi-user.js      # 多用户加密构建脚本
│   ├── encrypt-resources.sh       # 加密入口脚本
│   ├── update-credentials.sh      # 一键更新凭据并部署
│   ├── staticrypt-template.html   # 登录页模板
│   └── credentials.conf           # 用户凭据（gitignored）
├── .github/workflows/deploy.yml   # CI/CD 自动构建、质检与部署
├── index.html               # 首页入口（en/index.html 对应英文）
├── research.html            # 研究方向与资助基金
├── publications.html        # 发表论文
├── team.html                # 团队成员
├── news.html                # 新闻动态
├── join.html                # 加入我们
├── resources.html           # 组内资源（仅中文，加密，不进 sitemap）
├── sitemap.xml              # 双语站点地图（含 hreflang）
├── robots.txt               # 爬虫规则（屏蔽 /resources/）
└── 404.html                 # 404 页面
```

## 本地开发与质检

```bash
# 安装依赖（首次；确保 Ruby 3.2+ 与 Bundler 在 PATH 中，macOS Homebrew 用户可执行下面这行）
export PATH="$(brew --prefix ruby)/bin:$PATH"
bundle install
npm ci

# 启动开发服务器
bundle exec jekyll serve
# 访问 http://localhost:4000

# 构建 + 全站质检 + 可移植性门禁 + 加密资源页面（本地模拟 CI 部署）
bundle exec jekyll build
python3 scripts/check-site.py
python3 scripts/check_portability.py
./scripts/encrypt-resources.sh
python3 -m http.server 4000 --directory _site
```

## 内容维护

### 添加新闻

1. 在 `_posts/` 下创建 `YYYY-MM-DD-<slug>.md`（front matter 须含 `layout: post`、`title`、`title_en`、`date`、`tag`、`tag_en`、`permalink_en`、`excerpt_en`、`body_en`）
2. 在 `en/news/<slug>.md` 创建英文镜像页（`lang: "en"`、`permalink_zh` 指向对应中文帖，正文与 `body_en` 保持逐字一致）
3. 获批资助类新闻须在同一次改动中同步更新 `_data/funding.yml`（中英字段齐全）

### 添加团队成员

编辑 `_data/team.yml`，在对应分组下添加条目（`category` 取自 `_config.yml` 的 `team_groups`）：

```yaml
- name: "张三"
  name_en: "San Zhang"
  category: "phd"
  photo: "/assets/img/team/zhangsan.jpg"
  research: "量子纠错"
  research_en: "Quantum error correction"
  year: 2026
```

### 添加研究方向

1. 在 `_data/research.yml` 添加条目（`image` 写 `.jpg` 完整路径，并同时准备同名 `.webp`）
2. 在 `_research/<slug>.md` 创建中文详情页
3. 在 `en/research/<slug>.md` 创建英文详情页

### 中英文同步

**修改中文内容时，必须同步修改对应的英文内容。**
- 6 个栏目页共享 `_includes/pages/*.html` 模板，入口文件 `*.html` 与 `en/*.html` 仅保留 front matter
- 研究详情：`_research/*.md` ↔ `en/research/*.md`
- 新闻动态：`_posts/*.md`（含 `body_en`）↔ `en/news/*.md`
- 界面文案：`_data/i18n/zh.yml` ↔ `_data/i18n/en.yml`
- 数据文件：`_data/team.yml`、`_data/research.yml`、`_data/funding.yml`、`_data/join.yml` 中的 `_en` 字段

## 资源页面凭据管理

组内资源页面（`/resources/`）使用多用户独立账号保护。

```bash
# 编辑凭据（每行 username:password）
code scripts/credentials.conf

# 一键更新线上并部署
./scripts/update-credentials.sh
```

## 部署

推送到 `main` 分支后，GitHub Actions 自动执行：
1. Jekyll 构建站点
2. `python3 scripts/check-site.py` 全站门禁质检
3. StaticCrypt 加密资源页面
4. 部署到 GitHub Pages
