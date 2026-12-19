def test_index_shows_seed_published_articles(client):
    response = client.get("/")
    assert response.status_code == 200
    text = response.get_data(as_text=True)
    assert "欢迎来到 myblog" in text
    assert "待审核示例" not in text
    assert "草稿示例" not in text


def test_register_login_logout(client, login):
    response = client.post(
        "/register",
        data={
            "username": "tester",
            "password": "tester123",
            "confirm": "tester123",
        },
        follow_redirects=True,
    )
    assert "注册成功" in response.get_data(as_text=True)

    response = login(client, "tester", "tester123")
    assert "tester" in response.get_data(as_text=True)

    response = client.post("/logout", follow_redirects=True)
    assert "已退出登录" in response.get_data(as_text=True)


def test_register_duplicate_username(client):
    response = client.post(
        "/register",
        data={"username": "author", "password": "abcdef", "confirm": "abcdef"},
        follow_redirects=True,
    )
    assert "已被占用" in response.get_data(as_text=True)


def test_login_required_redirect(client):
    response = client.get("/article/new")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_non_admin_cannot_review(client, login):
    login(client, "author", "author123456")
    response = client.get("/admin/review")
    assert response.status_code == 403
