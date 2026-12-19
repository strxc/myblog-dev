# 证据截图索引

- 完成人：郝寿辰（学号：2024214408）
- 截图时间：2026-12-19
- 截图目录：`docs/screenshots/`
- 说明：`p2-07`、`p2-08`、`p2-09` 与 `p2-06-wiki-devlog.png` 为用本机 Chrome 无头模式对公开 GitHub 页面补拍；其余为本人浏览器/终端截图。文件名已统一整理（原 `.png.png`、带括号的文件名已重命名）。

## 任务二 / 任务三（P2）

| 文件 | 内容 | 对应要求 |
| --- | --- | --- |
| `p2-01-project.png` | GitHub Project `myblog 个人博客系统`（Team planning 模板视图） | 项目创建，Scrum/看板模板 |
| `p2-02-iteration.png` | `Sprint` 字段设置：`Sprint 1`，1 week，Dec 19 – Dec 25 | 迭代及起止日期 |
| `p2-03-tasks.png` | 7 个 Issue 全部 Assignee=`strxc`，Sprint=`Sprint 1` | ≥3 任务、指派自己、纳入迭代 |
| `p2-04-status.png` | 按 Status 分组：Todo 5、In progress 1（#2）、Done 1（#1） | 状态更新证据 |
| `p2-05-wiki-design.png` | Wiki《系统设计说明》（最终版，含作者、学号与公网地址） | Wiki 文档 1 |
| `p2-06-wiki-devlog.png` | Wiki《开发记录》全文（问题表 + 部署与验收记录，补拍） | Wiki 文档 2 |
| `p2-06-wiki-devlog-header.png` | 原《开发记录》页头截图（保留备查） | 备选 |
| `p2-07-repo-commits.png` | GitHub 仓库提交历史（main，补拍） | 代码托管、提交历史 |
| `p2-08-actions.png` | GitHub Actions CI 运行成功（run 50470209665，补拍） | CI/CD（任务四扩展） |
| `p2-09-conflict-merge.png` | 提交 `0fb84b7`：README 冲突解决后的合并提交，2 parents（补拍） | 合并冲突解决 |

## 任务四（P4）

| 文件 | 内容 | 对应要求 |
| --- | --- | --- |
| `p4-01-bash-clone.png` | PythonAnywhere Bash：git clone、创建 venv、pip install | 服务器拉取代码/安装依赖 |
| `p4-02a-web-config-code.png` | Web 配置：Source/Working directory、Python 3.13、Virtualenv | 部署配置 |
| `p4-02b-web-config-static.png` | Static files：`/static/` → `/home/strxc/myblog-dev/static` | 静态文件映射 |
| `p4-02c-web-config-wsgi.png` | WSGI 文件内容（编辑器对 `application` 显示 unused 警告，属静态检查提示） | WSGI 配置 |
| `p4-03-public-home.png` | 浏览器访问 `https://strxc.pythonanywhere.com` 首页，地址栏可见 | 公网 URL 可访问 |
| `p4-04-search-category.png` | 首页搜索 `Flask` + 分类“技术”筛选 | 浏览/搜索交互 |
| `p4-05-submit-pending.png` | 作者提交文章后“我的文章”页，状态“待审核”，提示“文章已提交审核” | 作者提交审核 |
| `p4-06-admin-approve.png` | 管理员审核页，提示“文章审核通过，已发布” | 管理员审核 |
| `p4-07-article-comment.png` | 已发布文章详情页与评论（`article/6`） | 文章公开展示 + 评论 |
| `p4-08-persistence-db.png` | Bash：`ls -l ~/myblog-dev/data/blog.db`（65536 字节） | SQLite 持久化文件 |
| `p4-09-persistence-home.png` | Reload 后首页仍显示新发布文章“写文章功能演示” | 数据持久化验证 |

## 备注

- 原 `p4-04-submit-article`、`p4-05-admin-review`、`p4-06-article-public` 的内容与命名不一致，已按实际内容重命名为上表名称。
- 任务二“冲突现场”的文本快照另见 `docs/evidence/readme-conflict-snapshot.md`；公网验收结果见 `docs/evidence/p4-verification.md`。
