# P2 项目管理平台（GitHub）操作步骤

> 适用于 `strxc/myblog-dev`，完成人：2024214408 郝寿辰。
> 目标：在 GitHub 上完成实验任务三的项目、迭代、任务、状态、Wiki 配置，并留存截图。
> 说明：Project / Issue / Wiki 页面是 Web 界面操作，需要你本人登录 GitHub 完成；SSH 只能推送代码。

## 0. 开始前确认

1. 浏览器已登录 GitHub 账号 `strxc`。
2. 打开仓库：<https://github.com/strxc/myblog-dev>。
3. 确认仓库为 Public（当前已是 Public）。
4. 建议现在就新建一个截图文件夹：`D:\软件过程与项目管理实践\myblog-dev\docs\screenshots\`，按本页末尾的命名保存截图。

---

## 1. 创建 Project（Scrum 看板模板）

1. 进入个人 Projects 页面：<https://github.com/strxc?tab=projects>（或仓库顶部 **Projects** → **New project**）。
2. 点击 **New project**。
3. 模板选择 **Team planning**（团队计划，自带 Status 与 Iteration 字段）。
   - 若列表中找不到 Team planning：选择 **Table** / 空白模板创建，再按第 2 步手动添加 `Status` 与 `Sprint` 字段。
4. Project 名称填写：`myblog 个人博客系统`
5. 点击 **Create project**。
6. 截图：项目看板/表格页面，能看到项目名称与模板。建议命名 `p2-01-project.png`。

---

## 2. 创建 Sprint 迭代并设置起止日期

1. 在 Project 页面右上角点击 `⋯` → **Settings**。
2. 找到 **Iteration** 字段（若没有，点击表格右侧 `+` → **New field** → 类型 **Iteration** → 名称填 `Sprint` → 保存）。
3. 点击该字段进入设置，把字段名改为 `Sprint`（如果模板已叫 Iteration，可改名）。
4. 编辑第一个迭代：
   - 名称：`Sprint 1`
   - 开始日期：`2026-12-19`
   - 时长：`7 days`（结束日期会自动显示为 `2026-12-25`，如未自动，选择日期区间 `12/19 - 12/25`）
5. 点击 **Save changes**。
6. 回到 Project 表格视图，确认能看到 `Sprint` 列与 `Sprint 1`，并显示起止日期。
7. 截图：迭代设置页/日期区间，命名 `p2-02-iteration.png`。

> 若表中已无 `Status` 字段：点击 `+` → **New field** → **Single select**，名称 `Status`，选项依次为 `Todo`、`In Progress`、`Done`。

---

## 3. 在仓库创建 7 个 Issue

入口：<https://github.com/strxc/myblog-dev/issues/new>。逐个填写标题与正文，右侧 **Assignees** 选择 `strxc`（你自己），然后 **Submit new issue**。标签可不加。

### Issue 1
**标题**：`需求分析与 UML 建模`

**正文**（复制到 Description）：
```markdown
负责人：2024214408 郝寿辰
目标：完成 myblog 个人博客系统的需求分析，并绘制用例图、类图、状态图。
验收标准：
- 用例图：≥3 个 Actor、≥6 个用例，包含 <<include>> 与 <<extend>> 关系；
- 类图：≥5 个实体类，体现 1:N、M:N、继承或依赖关系；
- 状态图：文章 5 个状态，状态转换标注触发事件；
- 图源文件与 PNG 已提交到 docs/uml/。
当前状态：已完成（提交 c468c8a）。
```

### Issue 2
**标题**：`数据库设计与初始化`

**正文**：
```markdown
负责人：2024214408 郝寿辰
目标：设计并初始化 SQLite 数据库：users、categories、tags、articles、article_tags、comments、audit_records。
验收标准：
- 应用首次启动自动建表；
- 外键、唯一约束与状态 CHECK 约束生效；
- 提供管理员/作者/分类/标签/示例文章种子数据；
- 数据库文件 data/*.db 不提交到仓库。
```

### Issue 3
**标题**：`用户注册与登录`

**正文**：
```markdown
负责人：2024214408 郝寿辰
目标：实现注册、登录、登出；密码哈希存储；会话保持；登录与管理员权限校验。
验收标准：
- 注册时校验用户名格式与密码长度；
- 登录后导航栏显示当前用户名；
- 未登录访问受限页面时跳转到登录页；
- 管理员角色可访问审核页面，普通作者访问审核页返回 403。
```

### Issue 4
**标题**：`文章发布与状态流转`

**正文**：
```markdown
负责人：2024214408 郝寿辰
目标：实现作者发布/编辑文章，支持草稿、提交审核，以及分类与标签（多对多）。
验收标准：
- 作者可创建草稿并提交审核；
- 状态流转与状态图一致：草稿→待审核→已发布/已驳回，已驳回/已下线可重新编辑为草稿；
- 仅作者本人可编辑自己的文章；
- 标签通过 article_tags 表关联，支持多标签。
```

### Issue 5
**标题**：`文章浏览、搜索与评论`

**正文**：
```markdown
负责人：2024214408 郝寿辰
目标：实现首页浏览、搜索、分类筛选、文章详情与评论。
验收标准：
- 首页仅展示已发布文章；
- 支持按标题/内容关键字搜索与按分类筛选；
- 登录用户可在已发布文章下发表评论并展示；
- 未登录用户不能评论，但可浏览已发布文章与评论。
```

### Issue 6
**标题**：`管理员审核与文章下线`

**正文**：
```markdown
负责人：2024214408 郝寿辰
目标：实现管理员审核（通过/驳回并记录原因）、下线文章、分类与标签管理。
验收标准：
- 提供待审核文章列表；
- 通过→已发布，驳回→已驳回并记录原因；
- 仅已发布文章可被下线；
- 审核/下线写入 audit_records；
- 非管理员无法访问相关路由。
```

### Issue 7
**标题**：`部署配置与公网验收`

**正文**：
```markdown
负责人：2024214408 郝寿辰
目标：完成测试、GitHub Actions CI、PythonAnywhere 部署与公网验收。
验收标准：
- 本地 pytest 全部通过；
- GitHub Actions 工作流执行成功；
- 公网 URL 可访问并可使用核心功能；
- 重启/重新加载后 SQLite 数据仍保留；
- README 填写公网地址与测试账号。
```

---

## 4. 把 Issue 加入 Project 并设置 Iteration / Status

1. 打开 Project `myblog 个人博客系统`。
2. 点击 **Add item**，逐个搜索上面的 Issue 标题，全部加入（7 个）。
3. 在表格视图中为每一行设置：
   - `Sprint` 列：`Sprint 1`
   - `Assignee`：`strxc`
   - `Status` 列：
     - Issue 1「需求分析与 UML 建模」→ `Done`（已完成）
     - Issue 2「数据库设计与初始化」→ `In Progress`（P3 正在开始）
     - 其余 5 个 → `Todo`
4. 后续随开发推进再更新：例如 Issue 2 完成后从 In Progress 改为 Done，Issue 3/4 再改为 In Progress → Done。
5. 截图：
   - 7 个任务都在 Project 中的表格（能看到 Assignee 与 Sprint）→ `p2-03-tasks.png`
   - 状态更新后的视图（至少有一个 In Progress、一个 Done）→ `p2-04-status.png`
   - 迭代日期设置 → `p2-02-iteration.png`

> 提示：GitHub Project 的视图可以用 `Group by` 按 Status 分组，截图更清晰。

---

## 5. 创建 Wiki 两篇文档

入口：<https://github.com/strxc/myblog-dev/wiki>。

1. 点击 **Create the first page**（或 **New page**）。
2. 页面标题：`系统设计说明`
3. 正文复制 `docs/wiki/系统设计说明.md` 的内容（见仓库文件；此处直接打开该文件复制全文）。
4. 点击 **Save Page**。
5. 再点击 **New Page**，标题：`开发记录`，正文复制 `docs/wiki/开发记录.md` 的内容，点击 **Save Page**。
6. 确认 Wiki 首页能看到两篇页面。
7. 截图：`系统设计说明` 页面（能看到标题、学号姓名）→ `p2-05-wiki-design.png`；`开发记录` 页面 → `p2-06-wiki-devlog.png`。

> 如果希望我后续通过 SSH 更新 Wiki：只需先创建第一页 `系统设计说明` 即可；`myblog-dev.wiki.git` 初始化后我可以 clone 并推送其余页面。当前建议你直接建好两页，减少往返。

---

## 6. P2 截图清单（对照任务三）

| 文件建议名 | 截图内容 | 必含要素 |
| --- | --- | --- |
| `p2-01-project.png` | Project 页面/模板 | 项目名 `myblog 个人博客系统`、模板 |
| `p2-02-iteration.png` | Sprint 设置/日期 | `Sprint 1`、开始/结束日期 |
| `p2-03-tasks.png` | 7 个 Issue 列表 | 任务标题、Assignee `strxc`、Sprint |
| `p2-04-status.png` | 状态更新后视图 | In Progress/Done、更新时间 |
| `p2-05-wiki-design.png` | Wiki《系统设计说明》 | 标题、学号姓名 |
| `p2-06-wiki-devlog.png` | Wiki《开发记录》 | 标题、学号姓名 |
| `p2-07-repo.png` | 仓库首页/代码托管 | 仓库名、提交历史、`strxc` |
| `p2-08-actions.png` | Actions 成功运行（后续） | 工作流绿色对勾、提交号 |

完成后回复“P2 完成”即可；若某一步界面与说明不同，请把截图或提示发我，我再调整。
