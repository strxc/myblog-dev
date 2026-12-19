# P4 部署操作步骤（PythonAnywhere）

- 完成人：2024214408 郝寿辰
- PythonAnywhere 用户名：`strxc`
- 目标公网地址：<https://strxc.pythonanywhere.com>
- 代码仓库：<https://github.com/strxc/myblog-dev>
- 当前 `main` 已包含完整可运行代码（`54c9b6b` 或更新），并已通过 GitHub Actions CI。

> 这些步骤需要你本人登录 PythonAnywhere 网页/控制台操作。完成后回复“P4 完成”，我再做公网验收并更新 README/Wiki。

## 0. 登录并确认

1. 打开 <https://www.pythonanywhere.com/>，登录账号 `strxc`（免费 Beginner 账号即可）。
2. 确认邮箱已验证；进入 Dashboard。

## 1. 创建 Web 应用

1. Dashboard → **Web** → **Add a new web app**。
2. 选择 **Manual configuration**（不要选 Flask 模板，避免覆盖我们自己的项目结构）。
3. Python 版本选择**可用的最高版本 3.10 及以上**（优先 3.13，其次 3.12/3.11/3.10）。本项目依赖 Flask 3.1，Python 3.10+ 均可。
4. 点击 **Next** → **Finish**。

## 2. 在 Bash 控制台拉取代码并安装依赖

1. Dashboard → **Consoles** → **Bash** → 新建一个控制台。
2. 依次执行（复制整段）：

```bash
cd ~
git clone https://github.com/strxc/myblog-dev.git
cd myblog-dev
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
ls -l data/ 2>/dev/null || echo "data 目录将在首次启动时自动创建"
```

说明：
- 仓库是公开的，HTTPS clone 不需要 GitHub token。
- 如果以后需要更新代码：

```bash
cd ~/myblog-dev
git pull
```

- 需要重新安装依赖时：`source venv/bin/activate && pip install -r requirements.txt`。

3. 截图（服务器拉取代码与安装依赖）：建议命名 `p4-01-bash-clone.png`。

## 3. 配置 Web 应用

回到 Dashboard → **Web** 页面，逐项填写：

| 项目 | 值 |
| --- | --- |
| Source code | `/home/strxc/myblog-dev` |
| Working directory | `/home/strxc/myblog-dev` |
| Virtualenv | `/home/strxc/myblog-dev/venv` |
| Static files：URL | `/static/` |
| Static files：Directory | `/home/strxc/myblog-dev/static` |

静态文件如未显示，点击 **Static files** 下的 **Enter path** 或 **Add** 添加。

### 编辑 WSGI 文件

1. 在 Web 页面点击 **WSGI configuration file** 链接（路径类似 `/var/www/strxc_pythonanywhere_com_wsgi.py`）。
2. **清空原文件全部内容**，粘贴以下内容并保存：

```python
import os
import sys

path = "/home/strxc/myblog-dev"
if path not in sys.path:
    sys.path.append(path)

# 演示用固定密钥；如希望更安全，请替换为随机字符串
os.environ.setdefault("SECRET_KEY", "myblog-2024214408-demo-secret")

from app import app as application
```

3. 截图：Web 配置页与 WSGI 内容，建议命名 `p4-02-web-config.png`。

## 4. 重新加载并访问公网地址

1. 回到 Web 页面，点击绿色 **Reload** 按钮（`strxc.pythonanywhere.com`）。
2. 等待页面提示成功；如报错，打开 Web 页面下方 **Error log** 查看最后几行。
3. 浏览器访问：<https://strxc.pythonanywhere.com>。
4. 首页应显示种子文章（如“欢迎来到 myblog”“Flask + SQLite 开发笔记”）。
5. 截图：浏览器地址栏可见公网 URL 的首页，命名 `p4-03-public-home.png`。

## 5. 公网功能验收与截图

按下面流程操作并截图（每张都尽量包含浏览器地址栏，证明是公网访问）：

1. **访客浏览**：首页搜索“Flask”、切换分类“技术”。
2. **作者发布**：点击“登录” → `author / author123456` → “写文章” → 填写标题/分类/标签/正文 → 点击“保存并提交审核”。截图提交后“我的文章”页显示“待审核”。
3. **管理员审核**：退出 → 登录 `admin / admin123456` → “审核” → 找到刚提交的文章 → 点击“审核通过”。截图审核列表/通过结果。
4. **公开展示**：访问首页，确认新文章出现；打开文章详情。
5. **评论**：登录任意账号（如 author），在已发布文章下发表评论并截图。
6. **可选**：管理员“分类/标签”页添加或删除一个分类/标签并截图。

建议文件名：
- `p4-04-submit-article.png`
- `p4-05-admin-review.png`
- `p4-06-article-public.png`
- `p4-07-comment.png`

## 6. 数据持久化验证

1. 在 Bash 控制台执行：

```bash
ls -l ~/myblog-dev/data/blog.db
```

2. 回到 Web 页面点击 **Reload**。
3. 刷新首页，确认刚才发布的文章、注册的账号或评论仍然存在（SQLite 文件在持久磁盘上，`git pull` 不会覆盖 `data/`）。
4. 截图：Bash 中 `ls -l data/blog.db` 与重新加载后的页面，建议命名 `p4-08-persistence.png`。

## 7. CI 截图（已有）

- 打开 <https://github.com/strxc/myblog-dev/actions>，选择 `main` 最新一次 **CI** 运行，截取绿色成功页面，建议命名 `p2-08-actions.png`。

## 8. 常见问题

| 现象 | 处理 |
| --- | --- |
| 502 / Error log 显示无法导入 app | 检查 Source code、Working directory、WSGI 中的 `/home/strxc/myblog-dev` 路径；确认已执行 `pip install -r requirements.txt` |
| 页面没有样式 | 检查 Static files 是否添加 `/static/` → `/home/strxc/myblog-dev/static` |
| 启动时 500 | 查看 Error log；多数是虚拟环境未选中或目录权限问题 |
| 数据未出现 | 首次请求会自动创建 `data/blog.db` 并写入种子数据；确认应用有写权限，查看 Error log |
| 需要更新代码 | Bash 控制台：`cd ~/myblog-dev && git pull`，然后 Web 页 Reload |
| 免费账号限制 | 无需 MySQL、定时任务或出站 API；若长时间不访问，Web 应用可能过期，按平台提示续期/访问即可 |

## 9. 完成后回复

请回复：

- “P4 完成”
- 公网 URL 是否可以访问
- 如遇错误，附上 Error log 最后几行或截图

收到后我会：
1. 用外部请求验证公网 URL；
2. 把公网地址和测试账号写入 README 与 Wiki；
3. 整理 P2/P4 截图清单与报告素材。
