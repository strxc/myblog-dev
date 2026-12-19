# README 合并冲突现场快照

- 日期：2026-12-19
- 操作：在 `main` 与 `feature/comment` 上分别修改 `README.md` 第 25 行，然后执行合并
- 合并输出：

```text
Auto-merging README.md
CONFLICT (content): Merge conflict in README.md
Automatic merge failed; fix conflicts and then commit the result.
```

- `README.md` 冲突现场：

```markdown
<<<<<<< HEAD
文章状态流转：草稿 → 待审核 → 已发布 / 已驳回；已发布可被管理员下线，已驳回/已下线可重新编辑为草稿；文章、审核与评论功能均已实现。
=======
文章状态流转：草稿 → 待审核 → 已发布 / 已驳回；已发布可被管理员下线，已驳回/已下线可重新编辑为草稿；评论仅对已发布文章开放。
>>>>>>> feature/comment
```

- 手动解决：删除冲突标记，合并双方内容为：

```text
文章状态流转：草稿 → 待审核 → 已发布 / 已驳回；已发布可被管理员下线，已驳回/已下线可重新编辑为草稿；评论仅对已发布文章开放；文章、审核与评论功能均已实现。
```

- 解决后提交：`0fb84b7 fix(merge): 解决 README 功能说明冲突`
- 视觉证据：`docs/screenshots/p2-09-conflict-merge.png`（GitHub 合并提交页，显示 2 parents：`78b97d6` 与 `5f7934a`）
