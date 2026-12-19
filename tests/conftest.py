import os
import sys
import tempfile

import pytest

os.environ.setdefault(
    "BLOG_DATABASE",
    os.path.join(tempfile.gettempdir(), "myblog-import-test.db"),
)
os.environ.setdefault("SECRET_KEY", "test-import-secret")

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app  # noqa: E402


@pytest.fixture
def app():
    handle, path = tempfile.mkstemp(prefix="myblog-test-", suffix=".db")
    os.close(handle)
    application = create_app(
        {"TESTING": True, "DATABASE": path, "SECRET_KEY": "test-secret-key"}
    )
    yield application
    if os.path.exists(path):
        os.remove(path)


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def login():
    def _login(client, username, password):
        return client.post(
            "/login",
            data={"username": username, "password": password},
            follow_redirects=True,
        )

    return _login


@pytest.fixture
def fetch_one(app):
    def _fetch(sql, params=()):
        with app.app_context():
            from db import get_db

            return get_db().execute(sql, params).fetchone()

    return _fetch
