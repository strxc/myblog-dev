# P4 公网验收记录

- 公网地址：<https://strxc.pythonanywhere.com>
- 验证日期：2026-12-19
- 平台：PythonAnywhere，用户名 `strxc`，Python 3.13，WSGI 部署

## 1. 匿名访问（外部请求）

| 请求 | 结果 |
| --- | --- |
| `GET /` | 200，首页标题 myblog，包含种子文章“欢迎来到 myblog”“Flask + SQLite 开发笔记”，包含学号 `2024214408` |
| `GET /static/style.css` | 200，`text/css`，7916 字节 |
| `GET /login` | 200 |
| `GET /register` | 200 |
| `GET /article/1` | 200（已发布文章详情） |
| `GET /?q=Flask` | 200，命中“Flask + SQLite 开发笔记” |

## 2. 作者账号验证（只读）

使用演示账号 `author / author123456` 登录成功后：

| 请求 | 结果 |
| --- | --- |
| `POST /login` | 登录成功并跳转首页 |
| `GET /my/articles` | 200，包含“写文章功能演示”，状态“已发布” |
| `GET /article/new` | 200，写文章页面可打开 |
| `GET /article/6` | 200，包含“评论功能演示”及文章内容 |

## 3. 管理员账号验证（只读）

使用演示账号 `admin / admin123456` 登录成功后：

| 请求 | 结果 |
| --- | --- |
| `POST /login` | 登录成功，页面显示“管理员（管理员）” |
| `GET /admin/review` | 200，待审核列表可访问，包含“待审核示例：文章发布与审核流程” |
| `GET /admin/manage` | 200，分类与标签管理页可访问 |

## 4. 数据持久化

- Bash 截图：`~/myblog-dev/data/blog.db` 存在，65536 字节（`p4-08-persistence-db.png`）。
- Web 页面 Reload 后，首页仍显示演示中发布的文章“写文章功能演示”（`p4-09-persistence-home.png`）。
- 文章详情页仍显示评论“评论功能演示”，说明 SQLite 数据未因重新加载丢失。

## 5. 结论

公网 URL 可访问；静态资源、登录会话、作者页面、管理员页面、搜索与文章详情均正常；演示中提交、审核、评论的数据在 Reload 后保留，P4 验收通过。
