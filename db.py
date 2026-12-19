# 2024214408 郝寿辰
import os
import sqlite3
from datetime import datetime

from flask import current_app, g
from werkzeug.security import generate_password_hash

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DEFAULT_DATABASE = os.path.join(BASE_DIR, "data", "blog.db")

STATUS_LABELS = {
    "draft": "草稿",
    "pending": "待审核",
    "published": "已发布",
    "rejected": "已驳回",
    "offline": "已下线",
}
ROLE_LABELS = {"author": "作者", "admin": "管理员"}
AUDIT_LABELS = {"approve": "审核通过", "reject": "审核驳回", "offline": "下线"}

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'author' CHECK (role IN ('author', 'admin')),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS articles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'draft'
        CHECK (status IN ('draft', 'pending', 'published', 'rejected', 'offline')),
    author_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    category_id INTEGER REFERENCES categories(id) ON DELETE SET NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    published_at TEXT
);

CREATE TABLE IF NOT EXISTS article_tags (
    article_id INTEGER NOT NULL REFERENCES articles(id) ON DELETE CASCADE,
    tag_id INTEGER NOT NULL REFERENCES tags(id) ON DELETE CASCADE,
    PRIMARY KEY (article_id, tag_id)
);

CREATE TABLE IF NOT EXISTS comments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    article_id INTEGER NOT NULL REFERENCES articles(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    article_id INTEGER NOT NULL REFERENCES articles(id) ON DELETE CASCADE,
    reviewer_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    action TEXT NOT NULL CHECK (action IN ('approve', 'reject', 'offline')),
    reason TEXT,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_articles_status ON articles(status);
CREATE INDEX IF NOT EXISTS idx_articles_author ON articles(author_id);
CREATE INDEX IF NOT EXISTS idx_comments_article ON comments(article_id);
"""


def now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def connect_database(path):
    directory = os.path.dirname(os.path.abspath(path))
    if directory:
        os.makedirs(directory, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_db():
    if "db" not in g:
        g.db = connect_database(current_app.config["DATABASE"])
    return g.db


def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_database(path):
    conn = connect_database(path)
    try:
        conn.executescript(SCHEMA)
        seed_database(conn)
        conn.commit()
    finally:
        conn.close()


def seed_database(conn):
    existing = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if existing:
        return

    now = now_str()
    admin_id = conn.execute(
        "INSERT INTO users (username, password_hash, role, created_at) VALUES (?, ?, ?, ?)",
        ("admin", generate_password_hash("admin123456"), "admin", now),
    ).lastrowid
    author_id = conn.execute(
        "INSERT INTO users (username, password_hash, role, created_at) VALUES (?, ?, ?, ?)",
        ("author", generate_password_hash("author123456"), "author", now),
    ).lastrowid

    category_ids = {}
    for name in ("技术", "生活", "随笔"):
        category_ids[name] = conn.execute(
            "INSERT INTO categories (name) VALUES (?)", (name,)
        ).lastrowid

    tag_ids = {}
    for name in ("Python", "Flask", "SQLite", "课程"):
        tag_ids[name] = conn.execute(
            "INSERT INTO tags (name) VALUES (?)", (name,)
        ).lastrowid

    def add_article(title, content, status, category, tags, published=False):
        article_id = conn.execute(
            """INSERT INTO articles
               (title, content, status, author_id, category_id, created_at, updated_at, published_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                title,
                content,
                status,
                author_id,
                category_ids.get(category),
                now,
                now,
                now if published else None,
            ),
        ).lastrowid
        for tag in tags:
            conn.execute(
                "INSERT OR IGNORE INTO article_tags (article_id, tag_id) VALUES (?, ?)",
                (article_id, tag_ids[tag]),
            )
        return article_id

    welcome_id = add_article(
        "欢迎来到 myblog",
        "这是一个用于课程实践的轻量个人博客系统。访客可以浏览文章，注册用户可以发布文章并提交审核，管理员可以审核与下线文章。\n\n"
        "核心功能：\n1. 文章发布、编辑与审核流转；\n2. 文章评论；\n3. 分类与标签。\n\n"
        "作者：2024214408 郝寿辰",
        "published",
        "随笔",
        ["课程", "Flask"],
        published=True,
    )
    add_article(
        "Flask + SQLite 开发笔记",
        "本项目的实现要点：\n\n"
        "- 使用 Flask 应用工厂 create_app()，便于测试与部署；\n"
        "- 使用 sqlite3 标准库直接访问 SQLite，无额外 ORM 依赖；\n"
        "- 使用 Jinja2 服务端模板渲染页面；\n"
        "- PythonAnywhere 的 WSGI 入口为 from app import app as application。\n\n"
        "后续将继续记录开发中遇到的问题与解决方案。",
        "published",
        "技术",
        ["Python", "Flask", "SQLite"],
        published=True,
    )
    add_article(
        "待审核示例：文章发布与审核流程",
        "这篇文章用于演示“待审核”状态：作者提交后，管理员可以在审核页面选择通过或驳回，并记录审核意见。\n\n"
        "审核通过后文章进入“已发布”状态并公开展示；驳回后进入“已驳回”状态，作者可以重新编辑并再次提交。",
        "pending",
        "技术",
        ["Flask", "课程"],
    )
    add_article(
        "草稿示例：系统设计说明",
        "草稿示例：本篇文章处于草稿状态，仅作者本人可见。作者可以继续编辑，然后点击“提交审核”。\n\n草稿不会出现在首页。",
        "draft",
        "随笔",
        ["课程"],
    )
    rejected_id = add_article(
        "已驳回示例：内容待完善",
        "本文用于演示“已驳回”状态。管理员驳回后会记录原因，作者可以重新编辑为草稿后再提交审核。",
        "rejected",
        "生活",
        [],
    )
    conn.execute(
        """INSERT INTO audit_records (article_id, reviewer_id, action, reason, created_at)
           VALUES (?, ?, ?, ?, ?)""",
        (rejected_id, admin_id, "reject", "内容过于简略，请补充后再提交。", now),
    )
    conn.execute(
        "INSERT INTO comments (article_id, user_id, content, created_at) VALUES (?, ?, ?, ?)",
        (welcome_id, admin_id, "欢迎访问 myblog，欢迎留言交流。", now),
    )
