def test_create_draft_and_submit(client, login, fetch_one):
    login(client, "author", "author123456")
    response = client.post(
        "/article/new",
        data={
            "title": "测试文章A",
            "content": "这是测试正文。",
            "category_id": "1",
            "tags": "测试, Flask",
            "action": "draft",
        },
        follow_redirects=True,
    )
    assert "已保存为草稿" in response.get_data(as_text=True)

    article = fetch_one(
        "SELECT id, status FROM articles WHERE title = ?", ("测试文章A",)
    )
    assert article["status"] == "draft"

    response = client.post(
        f"/article/{article['id']}/submit", follow_redirects=True
    )
    assert "已提交审核" in response.get_data(as_text=True)

    article = fetch_one(
        "SELECT status FROM articles WHERE id = ?", (article["id"],)
    )
    assert article["status"] == "pending"


def test_create_and_submit_in_one_step(client, login, fetch_one):
    login(client, "author", "author123456")
    client.post(
        "/article/new",
        data={
            "title": "直接提交的文章",
            "content": "正文内容",
            "category_id": "",
            "tags": "",
            "action": "submit",
        },
        follow_redirects=True,
    )
    article = fetch_one(
        "SELECT status FROM articles WHERE title = ?", ("直接提交的文章",)
    )
    assert article["status"] == "pending"


def test_admin_approve_publishes(client, login, fetch_one):
    article = fetch_one(
        "SELECT id FROM articles WHERE title = ?",
        ("待审核示例：文章发布与审核流程",),
    )
    article_id = article["id"]

    login(client, "admin", "admin123456")
    response = client.post(
        f"/admin/article/{article_id}/review",
        data={"action": "approve"},
        follow_redirects=True,
    )
    assert "审核通过" in response.get_data(as_text=True)

    article = fetch_one(
        "SELECT status FROM articles WHERE id = ?", (article_id,)
    )
    assert article["status"] == "published"

    response = client.get("/")
    assert "待审核示例：文章发布与审核流程" in response.get_data(as_text=True)


def test_reject_requires_reason_then_author_can_edit(client, login, fetch_one):
    article = fetch_one(
        "SELECT id FROM articles WHERE title = ?",
        ("待审核示例：文章发布与审核流程",),
    )
    article_id = article["id"]

    login(client, "admin", "admin123456")
    response = client.post(
        f"/admin/article/{article_id}/review",
        data={"action": "reject", "reason": ""},
        follow_redirects=True,
    )
    assert "必须填写原因" in response.get_data(as_text=True)
    assert fetch_one(
        "SELECT status FROM articles WHERE id = ?", (article_id,)
    )["status"] == "pending"

    response = client.post(
        f"/admin/article/{article_id}/review",
        data={"action": "reject", "reason": "需要补充内容"},
        follow_redirects=True,
    )
    assert "已驳回" in response.get_data(as_text=True)
    assert fetch_one(
        "SELECT status FROM articles WHERE id = ?", (article_id,)
    )["status"] == "rejected"
    audit = fetch_one(
        "SELECT action, reason FROM audit_records WHERE article_id = ? ORDER BY id DESC",
        (article_id,),
    )
    assert audit["action"] == "reject"
    assert audit["reason"] == "需要补充内容"

    client.post("/logout", follow_redirects=True)
    login(client, "author", "author123456")
    response = client.post(
        f"/article/{article_id}/edit",
        data={
            "title": "修改后的待审核文章",
            "content": "已经补充了内容。",
            "category_id": "1",
            "tags": "Flask",
            "action": "draft",
        },
        follow_redirects=True,
    )
    assert "已保存为草稿" in response.get_data(as_text=True)
    assert fetch_one(
        "SELECT status FROM articles WHERE id = ?", (article_id,)
    )["status"] == "draft"

    client.post(f"/article/{article_id}/submit", follow_redirects=True)
    assert fetch_one(
        "SELECT status FROM articles WHERE id = ?", (article_id,)
    )["status"] == "pending"


def test_admin_offline(client, login, fetch_one):
    article = fetch_one(
        "SELECT id FROM articles WHERE title = ?", ("欢迎来到 myblog",)
    )
    article_id = article["id"]

    login(client, "admin", "admin123456")
    response = client.post(
        f"/admin/article/{article_id}/offline", follow_redirects=True
    )
    assert "已下线" in response.get_data(as_text=True)
    assert fetch_one(
        "SELECT status FROM articles WHERE id = ?", (article_id,)
    )["status"] == "offline"

    response = client.get("/")
    assert "欢迎来到 myblog" not in response.get_data(as_text=True)


def test_author_cannot_edit_others_article(client, login, fetch_one):
    article = fetch_one(
        "SELECT id FROM articles WHERE title = ?",
        ("待审核示例：文章发布与审核流程",),
    )
    client.post(
        "/register",
        data={"username": "other", "password": "other123", "confirm": "other123"},
    )
    login(client, "other", "other123")
    response = client.post(
        f"/article/{article['id']}/edit",
        data={"title": "越权", "content": "越权", "action": "draft"},
    )
    assert response.status_code == 403


def test_unpublished_article_hidden_from_anonymous(client, fetch_one):
    article = fetch_one(
        "SELECT id FROM articles WHERE title = ?", ("草稿示例：系统设计说明",)
    )
    response = client.get(f"/article/{article['id']}")
    assert response.status_code == 404


def test_search_and_category_filter(client, fetch_one):
    category = fetch_one("SELECT id FROM categories WHERE name = ?", ("技术",))
    response = client.get("/?q=Flask")
    assert "Flask + SQLite 开发笔记" in response.get_data(as_text=True)

    response = client.get(f"/?category={category['id']}")
    text = response.get_data(as_text=True)
    assert "Flask + SQLite 开发笔记" in text
    assert "欢迎来到 myblog" not in text


def test_admin_manage_categories_tags(client, login, fetch_one):
    login(client, "admin", "admin123456")

    response = client.post(
        "/admin/manage",
        data={"action": "add", "kind": "category", "name": "测试分类"},
        follow_redirects=True,
    )
    assert "分类已添加" in response.get_data(as_text=True)
    category = fetch_one("SELECT id FROM categories WHERE name = ?", ("测试分类",))
    assert category is not None

    client.post(
        "/admin/manage",
        data={"action": "delete", "kind": "category", "id": category["id"]},
        follow_redirects=True,
    )
    assert fetch_one("SELECT id FROM categories WHERE name = ?", ("测试分类",)) is None

    response = client.post(
        "/admin/manage",
        data={"action": "add", "kind": "tag", "name": "测试标签"},
        follow_redirects=True,
    )
    assert "标签已添加" in response.get_data(as_text=True)
    tag = fetch_one("SELECT id FROM tags WHERE name = ?", ("测试标签",))
    assert tag is not None
