# myblog 个人博客系统

- 作者：郝寿辰（学号：2024214408）
- 仓库：https://github.com/strxc/myblog-dev
- 课程：软件过程与项目管理实践 · 实验3&4

## 项目简介

一个基于 Flask + SQLite 的轻量个人博客系统：访客可浏览、搜索已发布文章并注册登录；注册用户可发布/编辑文章、提交审核与评论；管理员可审核、驳回与下线文章。

## 技术栈

- 后端：Python 3.13、Flask 3.1
- 数据库：SQLite（文件持久化）
- 前端：Jinja2 服务端模板 + 原生 HTML/CSS，无前端构建步骤
- UML：PlantUML（源码与导出 PNG 均在 `docs/uml/`）
- 版本控制 / 项目管理：Git、GitHub（Issues、Projects、Wiki）

## 功能范围

- 访客：浏览/搜索已发布文章、查看文章详情与评论、注册、登录
- 注册用户：登录、发布/编辑文章、提交审核、查看“我的文章”、评论
- 管理员：审核通过/驳回、下线文章、管理分类与标签

文章状态流转：草稿 → 待审核 → 已发布 / 已驳回；已发布可被管理员下线，已驳回/已下线可重新编辑为草稿；评论仅对已发布文章开放；文章、审核与评论功能均已实现。

## UML 设计图

- 用例图：`docs/uml/usecase.png`
- 类图：`docs/uml/class.png`
- 状态图：`docs/uml/state.png`

PlantUML 源码位于 `docs/uml/*.puml`。

## 目录结构（规划）

```text
myblog-dev/
├─ app.py                  # Flask 应用入口（后续实现）
├─ requirements.txt        # 运行依赖（后续实现）
├─ templates/              # Jinja2 页面模板（后续实现）
├─ static/                 # 原生 CSS（后续实现）
├─ data/                   # SQLite 数据文件（不入库）
├─ docs/uml/               # UML 源码与 PNG
└─ tests/                  # 测试（后续实现）
```

## 本地运行（实现后补充）

```bash
pip install -r requirements.txt
python app.py
```

## 部署

- 公网地址：部署完成后填写（PythonAnywhere）
- 测试账号：部署完成后填写
