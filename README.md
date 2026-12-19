# myblog 个人博客系统

- 作者：郝寿辰（学号：2024214408）
- 仓库：https://github.com/strxc/myblog-dev
- 公网地址：<https://strxc.pythonanywhere.com>
- 课程：软件过程与项目管理实践 · 实验3&4

## 项目简介

一个基于 Flask + SQLite 的轻量个人博客系统：访客可浏览、搜索已发布文章并注册登录；注册用户可发布/编辑文章、提交审核与评论；管理员可审核、驳回与下线文章，并管理分类与标签。

## 技术栈

- 后端：Python 3.13、Flask 3.1
- 数据库：SQLite（文件持久化）
- 前端：Jinja2 服务端模板 + 原生 HTML/CSS，无前端构建步骤
- UML：PlantUML（源码与导出 PNG 均在 `docs/uml/`）
- 版本控制 / 项目管理：Git、GitHub（Issues、Projects、Wiki）
- CI：GitHub Actions（安装依赖 + pytest）
- 部署：PythonAnywhere（WSGI + SQLite 持久文件）

## 功能范围

- 访客：浏览/搜索已发布文章、查看文章详情与评论、注册、登录
- 注册用户：登录、发布/编辑文章、提交审核、查看“我的文章”、评论、删除草稿/已驳回/已下线文章
- 管理员：审核通过/驳回、下线文章、管理分类与标签

文章状态流转：草稿 → 待审核 → 已发布 / 已驳回；已发布可被管理员下线，已驳回/已下线可重新编辑为草稿。评论仅对已发布文章开放。

## 演示账号

| 角色 | 用户名 | 密码 |
| --- | --- | --- |
| 管理员 | `admin` | `admin123456` |
| 普通作者 | `author` | `author123456` |

> 以上为课程演示用初始种子账号，生产环境请修改密码并设置环境变量 `SECRET_KEY`。

## 本地运行

```bash
pip install -r requirements.txt
python app.py
```

启动后访问 <http://127.0.0.1:5000>。本机课程实践使用隔离虚拟环境 `D:\Develope Tools\myblog-tools\venv`，未修改全局 Python。

## 测试

```bash
pip install -r requirements-dev.txt
pytest -q
```

当前共 18 项测试，覆盖注册登录、权限、文章创建/提交/审核/驳回/下线、分类标签管理与评论。

## 目录结构

```text
myblog-dev/
├─ app.py                  # Flask 应用入口（create_app 工厂）
├─ db.py                   # SQLite 结构、初始化与种子数据
├─ auth.py                 # 注册、登录、登出与权限装饰器
├─ articles.py             # 文章列表、详情、发布、编辑、提交、删除
├─ admin.py                # 审核、下线、分类/标签管理
├─ comments.py             # 评论
├─ requirements.txt        # 运行依赖
├─ requirements-dev.txt    # 测试依赖
├─ pytest.ini              # pytest 配置
├─ templates/              # Jinja2 页面模板
├─ static/style.css        # 原生 CSS
├─ data/                   # SQLite 数据文件（不入库）
├─ docs/uml/               # UML 源码与 PNG
├─ docs/wiki/              # Wiki 文档源稿
├─ docs/p2-manual-steps.md # 项目管理平台操作步骤
├─ tests/                  # pytest 测试
└─ .github/workflows/ci.yml
```

## 数据库

- 数据库文件：`data/blog.db`，首次启动自动创建（目录不存在时自动创建）。
- 首次启动写入种子数据：管理员、作者、3 个分类、4 个标签、5 篇不同状态的文章和 1 条评论。
- `data/`、`*.db` 已在 `.gitignore` 中忽略，数据库不会提交到仓库。

## Git 工作流

- `feature/article`：文章、认证、审核与分类标签模块；已通过 CI 并合并到 `main`（合并提交 `f23ed7a`）。
- `feature/comment`：评论模块；与 `main` 同时修改 `README.md` 同一行，合并时产生冲突，手动解决后提交 `0fb84b7` 并合并。
- 查看提交图：

```bash
git log --graph --oneline --decorate --all
```

## CI

`.github/workflows/ci.yml` 在推送 `main` 或 `feature/**` 以及 Pull Request 时运行：安装依赖并执行 `pytest -q`。GitHub Actions 运行结果可在仓库 Actions 页查看。

## UML 设计图

- 用例图：`docs/uml/usecase.png`
- 类图：`docs/uml/class.png`
- 状态图：`docs/uml/state.png`

PlantUML 源码位于 `docs/uml/*.puml`；另见 Wiki《系统设计说明》。

## 部署

- 公网地址：**<https://strxc.pythonanywhere.com>**（已部署并可访问）
- 部署平台：PythonAnywhere，用户名 `strxc`，Python 3.13，Manual configuration（WSGI）
- 部署步骤：Bash 控制台 `git clone` → 创建 venv → `pip install -r requirements.txt` → Web 页面配置 Source/Working directory/Virtualenv/Static → WSGI 文件 `from app import app as application` → Reload。
- 数据库文件 `/home/strxc/myblog-dev/data/blog.db` 位于 PythonAnywhere 持久文件系统中，重新加载代码不会清空数据。
- 公网验收：首页、搜索/分类、作者提交审核、管理员审核通过、文章详情、评论均可正常使用；Reload 后新文章与评论仍保留。

## 已知限制

- 课程演示项目，未实现 CSRF 令牌、富文本编辑、图片上传、邮件通知与找回密码。
- 单进程 Flask 应用，SQLite 适合小规模课程演示。
