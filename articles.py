# 2024214408 郝寿辰
import re

from flask import (
    Blueprint,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    url_for,
)

from auth import login_required
from db import get_db, now_str

articles_bp = Blueprint("articles", __name__)

MAX_TAGS = 10


def parse_tags(text):
    names = re.split(r"[,，\s]+", text or "")
    result = []
    for name in names:
        name = name.strip()
        if not name or len(name) > 20 or name in result:
            continue
        result.append(name)
        if len(result) >= MAX_TAGS:
            break
    return result


def set_tags(db, article_id, names):
    db.execute("DELETE FROM article_tags WHERE article_id = ?", (article_id,))
    for name in names:
        db.execute("INSERT OR IGNORE INTO tags (name) VALUES (?)", (name,))
        tag_id = db.execute(
            "SELECT id FROM tags WHERE name = ?", (name,)
        ).fetchone()["id"]
        db.execute(
            "INSERT OR IGNORE INTO article_tags (article_id, tag_id) VALUES (?, ?)",
            (article_id, tag_id),
        )


def tags_for_article(db, article_id):
    rows = db.execute(
        """SELECT t.name
           FROM article_tags at
           JOIN tags t ON t.id = at.tag_id
           WHERE at.article_id = ?
           ORDER BY t.name""",
        (article_id,),
    ).fetchall()
    return [row["name"] for row in rows]


def tags_map(db, article_ids):
    if not article_ids:
        return {}
    placeholders = ",".join("?" for _ in article_ids)
    rows = db.execute(
        f"""SELECT at.article_id, t.name
            FROM article_tags at
            JOIN tags t ON t.id = at.tag_id
            WHERE at.article_id IN ({placeholders})
            ORDER BY t.name""",
        list(article_ids),
    ).fetchall()
    result = {}
    for row in rows:
        result.setdefault(row["article_id"], []).append(row["name"])
    return result


def _get_article(db, article_id):
    return db.execute(
        """SELECT a.*, u.username, c.name AS category_name
           FROM articles a
           JOIN users u ON u.id = a.author_id
           LEFT JOIN categories c ON c.id = a.category_id
           WHERE a.id = ?""",
        (article_id,),
    ).fetchone()


def _form_values():
    return {
        "title": request.form.get("title", "").strip(),
        "content": request.form.get("content", "").strip(),
        "category_id": request.form.get("category_id", ""),
        "tags": request.form.get("tags", "").strip(),
    }


def _validate_article(db, form):
    errors = []
    category_id = None

    if not form["title"]:
        errors.append("标题不能为空。")
    elif len(form["title"]) > 120:
        errors.append("标题不能超过 120 个字符。")

    if not form["content"]:
        errors.append("正文不能为空。")
    elif len(form["content"]) > 50000:
        errors.append("正文不能超过 50000 个字符。")

    if form["category_id"]:
        try:
            category_id = int(form["category_id"])
        except (TypeError, ValueError):
            category_id = None
            errors.append("分类无效。")
        else:
            exists = db.execute(
                "SELECT 1 FROM categories WHERE id = ?", (category_id,)
            ).fetchone()
            if exists is None:
                category_id = None
                errors.append("所选分类不存在。")

    return errors, category_id


def _categories(db):
    return db.execute("SELECT id, name FROM categories ORDER BY name").fetchall()


@articles_bp.route("/")
def index():
    db = get_db()
    q = request.args.get("q", "").strip()
    category_id = request.args.get("category", type=int)

    sql = """SELECT a.*, u.username, c.name AS category_name
             FROM articles a
             JOIN users u ON u.id = a.author_id
             LEFT JOIN categories c ON c.id = a.category_id
             WHERE a.status = 'published'"""
    params = []
    if q:
        sql += " AND (a.title LIKE ? OR a.content LIKE ?)"
        params.extend([f"%{q}%", f"%{q}%"])
    if category_id:
        sql += " AND a.category_id = ?"
        params.append(category_id)
    sql += " ORDER BY COALESCE(a.published_at, a.created_at) DESC, a.id DESC"

    articles = db.execute(sql, params).fetchall()
    categories = _categories(db)
    return render_template(
        "index.html",
        articles=articles,
        categories=categories,
        q=q,
        category_id=category_id,
        tags_map=tags_map(db, [article["id"] for article in articles]),
    )


@articles_bp.route("/article/<int:article_id>")
def article_detail(article_id):
    db = get_db()
    article = _get_article(db, article_id)
    if article is None:
        abort(404)

    if article["status"] != "published":
        if g.user is None:
            abort(404)
        if g.user["role"] != "admin" and g.user["id"] != article["author_id"]:
            abort(404)

    comments = db.execute(
        """SELECT c.*, u.username
           FROM comments c
           JOIN users u ON u.id = c.user_id
           WHERE c.article_id = ?
           ORDER BY c.created_at ASC, c.id ASC""",
        (article_id,),
    ).fetchall()

    audits = []
    if g.user is not None and (
        g.user["role"] == "admin" or g.user["id"] == article["author_id"]
    ):
        audits = db.execute(
            """SELECT ar.*, u.username AS reviewer
               FROM audit_records ar
               JOIN users u ON u.id = ar.reviewer_id
               WHERE ar.article_id = ?
               ORDER BY ar.created_at DESC, ar.id DESC""",
            (article_id,),
        ).fetchall()

    return render_template(
        "article_detail.html",
        article=article,
        tags=tags_for_article(db, article_id),
        comments=comments,
        audits=audits,
    )


@articles_bp.route("/my/articles")
@login_required
def my_articles():
    db = get_db()
    articles = db.execute(
        """SELECT a.*, c.name AS category_name
           FROM articles a
           LEFT JOIN categories c ON c.id = a.category_id
           WHERE a.author_id = ?
           ORDER BY a.updated_at DESC, a.id DESC""",
        (g.user["id"],),
    ).fetchall()
    return render_template("my_articles.html", articles=articles)


@articles_bp.route("/article/new", methods=["GET", "POST"])
@login_required
def article_new():
    db = get_db()
    categories = _categories(db)

    if request.method == "POST":
        form = _form_values()
        errors, category_id = _validate_article(db, form)
        if errors:
            for message in errors:
                flash(message, "error")
            return render_template(
                "article_form.html", article=None, form=form, categories=categories
            )

        status = "pending" if request.form.get("action") == "submit" else "draft"
        now = now_str()
        cursor = db.execute(
            """INSERT INTO articles
               (title, content, status, author_id, category_id, created_at, updated_at, published_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, NULL)""",
            (
                form["title"],
                form["content"],
                status,
                g.user["id"],
                category_id,
                now,
                now,
            ),
        )
        article_id = cursor.lastrowid
        set_tags(db, article_id, parse_tags(form["tags"]))
        db.commit()
        flash(
            "文章已保存为草稿。"
            if status == "draft"
            else "文章已提交审核。",
            "success",
        )
        return redirect(url_for("articles.my_articles"))

    return render_template(
        "article_form.html",
        article=None,
        form={"title": "", "content": "", "category_id": "", "tags": ""},
        categories=categories,
    )


@articles_bp.route("/article/<int:article_id>/edit", methods=["GET", "POST"])
@login_required
def article_edit(article_id):
    db = get_db()
    article = _get_article(db, article_id)
    if article is None:
        abort(404)
    if article["author_id"] != g.user["id"]:
        abort(403)
    if article["status"] not in ("draft", "rejected", "offline"):
        flash("待审核或已发布的文章不能直接编辑。", "error")
        return redirect(url_for("articles.my_articles"))

    categories = _categories(db)

    if request.method == "POST":
        form = _form_values()
        errors, category_id = _validate_article(db, form)
        if errors:
            for message in errors:
                flash(message, "error")
            return render_template(
                "article_form.html", article=article, form=form, categories=categories
            )

        status = "pending" if request.form.get("action") == "submit" else "draft"
        db.execute(
            """UPDATE articles
               SET title = ?, content = ?, status = ?, category_id = ?,
                   updated_at = ?, published_at = NULL
               WHERE id = ?""",
            (
                form["title"],
                form["content"],
                status,
                category_id,
                now_str(),
                article_id,
            ),
        )
        set_tags(db, article_id, parse_tags(form["tags"]))
        db.commit()
        flash(
            "文章已保存为草稿。"
            if status == "draft"
            else "文章已提交审核。",
            "success",
        )
        return redirect(url_for("articles.my_articles"))

    form = {
        "title": article["title"],
        "content": article["content"],
        "category_id": article["category_id"] or "",
        "tags": ", ".join(tags_for_article(db, article_id)),
    }
    return render_template(
        "article_form.html", article=article, form=form, categories=categories
    )


@articles_bp.route("/article/<int:article_id>/submit", methods=["POST"])
@login_required
def article_submit(article_id):
    db = get_db()
    article = _get_article(db, article_id)
    if article is None:
        abort(404)
    if article["author_id"] != g.user["id"]:
        abort(403)

    if article["status"] != "draft":
        flash("只有草稿状态的文章可以直接提交审核。", "error")
    else:
        db.execute(
            "UPDATE articles SET status = 'pending', updated_at = ? WHERE id = ?",
            (now_str(), article_id),
        )
        db.commit()
        flash("文章已提交审核。", "success")

    return redirect(url_for("articles.my_articles"))


@articles_bp.route("/article/<int:article_id>/delete", methods=["POST"])
@login_required
def article_delete(article_id):
    db = get_db()
    article = _get_article(db, article_id)
    if article is None:
        abort(404)
    if article["author_id"] != g.user["id"]:
        abort(403)

    if article["status"] not in ("draft", "rejected", "offline"):
        flash("只有草稿、已驳回或已下线的文章可以删除。", "error")
    else:
        db.execute("DELETE FROM articles WHERE id = ?", (article_id,))
        db.commit()
        flash("文章已删除。", "success")

    return redirect(url_for("articles.my_articles"))
