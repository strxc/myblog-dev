def test_logged_in_user_can_comment(client, login, fetch_one):
    login(client, "author", "author123456")
    article = fetch_one(
        "SELECT id FROM articles WHERE title = ?", ("欢迎来到 myblog",)
    )
    article_id = article["id"]

    response = client.post(
        f"/article/{article_id}/comment",
        data={"content": "写得很清楚！"},
        follow_redirects=True,
    )
    text = response.get_data(as_text=True)
    assert "评论发表成功" in text
    assert "写得很清楚！" in text

    count = fetch_one(
        "SELECT COUNT(*) AS n FROM comments WHERE article_id = ? AND content = ?",
        (article_id, "写得很清楚！"),
    )["n"]
    assert count == 1


def test_anonymous_cannot_comment(client, fetch_one):
    article = fetch_one(
        "SELECT id FROM articles WHERE title = ?", ("欢迎来到 myblog",)
    )
    response = client.post(
        f"/article/{article['id']}/comment",
        data={"content": "匿名评论"},
        follow_redirects=True,
    )
    assert "请先登录" in response.get_data(as_text=True)
    count = fetch_one(
        "SELECT COUNT(*) AS n FROM comments WHERE content = ?", ("匿名评论",)
    )["n"]
    assert count == 0


def test_empty_comment_is_rejected(client, login, fetch_one):
    login(client, "author", "author123456")
    article = fetch_one(
        "SELECT id FROM articles WHERE title = ?", ("欢迎来到 myblog",)
    )
    response = client.post(
        f"/article/{article['id']}/comment",
        data={"content": "   "},
        follow_redirects=True,
    )
    assert "评论内容不能为空" in response.get_data(as_text=True)


def test_cannot_comment_on_unpublished_article(client, login, fetch_one):
    login(client, "author", "author123456")
    article = fetch_one(
        "SELECT id FROM articles WHERE title = ?",
        ("待审核示例：文章发布与审核流程",),
    )
    response = client.post(
        f"/article/{article['id']}/comment", data={"content": "未发布也评论"}
    )
    assert response.status_code == 404
