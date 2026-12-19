# 2024214408 郝寿辰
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

from auth import admin_required
from db import get_db, now_str

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/review")
@admin_required
def review_list():
    db = get_db()
    articles = db.execute(
        """SELECT a.*, u.username, c.name AS category_name
           FROM articles a
           JOIN users u ON u.id = a.author_id
           LEFT JOIN categories c ON c.id = a.category_id
           WHERE a.status = 'pending'
           ORDER BY a.updated_at ASC, a.id ASC"""
    ).fetchall()
    return render_template("admin_review.html", articles=articles)


@admin_bp.route("/article/<int:article_id>/review", methods=["POST"])
@admin_required
def review_action(article_id):
    db = get_db()
    article = db.execute(
        "SELECT * FROM articles WHERE id = ?", (article_id,)
    ).fetchone()
    if article is None:
        abort(404)

    if article["status"] != "pending":
        flash("该文章不在待审核状态。", "error")
        return redirect(url_for("admin.review_list"))

    action = request.form.get("action")
    reason = request.form.get("reason", "").strip()
    now = now_str()

    if action == "approve":
        db.execute(
            "UPDATE articles SET status = 'published', published_at = ?, updated_at = ? WHERE id = ?",
            (now, now, article_id),
        )
        db.execute(
            """INSERT INTO audit_records (article_id, reviewer_id, action, reason, created_at)
               VALUES (?, ?, 'approve', ?, ?)""",
            (article_id, g.user["id"], reason or None, now),
        )
        db.commit()
        flash("文章审核通过，已发布。", "success")
    elif action == "reject":
        if not reason:
            flash("驳回时必须填写原因。", "error")
            return redirect(url_for("admin.review_list"))
        db.execute(
            "UPDATE articles SET status = 'rejected', published_at = NULL, updated_at = ? WHERE id = ?",
            (now, article_id),
        )
        db.execute(
            """INSERT INTO audit_records (article_id, reviewer_id, action, reason, created_at)
               VALUES (?, ?, 'reject', ?, ?)""",
            (article_id, g.user["id"], reason, now),
        )
        db.commit()
        flash("文章已驳回。", "success")
    else:
        abort(400)

    return redirect(url_for("admin.review_list"))


@admin_bp.route("/article/<int:article_id>/offline", methods=["POST"])
@admin_required
def offline(article_id):
    db = get_db()
    article = db.execute(
        "SELECT * FROM articles WHERE id = ?", (article_id,)
    ).fetchone()
    if article is None:
        abort(404)

    if article["status"] != "published":
        flash("只有已发布的文章可以下线。", "error")
    else:
        now = now_str()
        db.execute(
            "UPDATE articles SET status = 'offline', updated_at = ? WHERE id = ?",
            (now, article_id),
        )
        db.execute(
            """INSERT INTO audit_records (article_id, reviewer_id, action, reason, created_at)
               VALUES (?, ?, 'offline', ?, ?)""",
            (article_id, g.user["id"], None, now),
        )
        db.commit()
        flash("文章已下线。", "success")

    return redirect(url_for("articles.article_detail", article_id=article_id))


@admin_bp.route("/manage", methods=["GET", "POST"])
@admin_required
def manage():
    db = get_db()

    if request.method == "POST":
        action = request.form.get("action", "add")
        kind = request.form.get("kind")

        if action == "add":
            name = request.form.get("name", "").strip()
            if not name or len(name) > 30:
                flash("名称不能为空且不超过 30 个字符。", "error")
            elif kind == "category":
                db.execute(
                    "INSERT OR IGNORE INTO categories (name) VALUES (?)", (name,)
                )
                db.commit()
                flash("分类已添加。", "success")
            elif kind == "tag":
                db.execute("INSERT OR IGNORE INTO tags (name) VALUES (?)", (name,))
                db.commit()
                flash("标签已添加。", "success")
            else:
                abort(400)
        elif action == "delete":
            item_id = request.form.get("id", type=int)
            if not item_id:
                abort(400)
            if kind == "category":
                db.execute("DELETE FROM categories WHERE id = ?", (item_id,))
                db.commit()
                flash("分类已删除，相关文章已变为未分类。", "success")
            elif kind == "tag":
                db.execute("DELETE FROM tags WHERE id = ?", (item_id,))
                db.commit()
                flash("标签已删除。", "success")
            else:
                abort(400)
        else:
            abort(400)

        return redirect(url_for("admin.manage"))

    categories = db.execute(
        """SELECT c.id, c.name,
                  (SELECT COUNT(*) FROM articles a WHERE a.category_id = c.id) AS article_count
           FROM categories c
           ORDER BY c.name"""
    ).fetchall()
    tags = db.execute(
        """SELECT t.id, t.name,
                  (SELECT COUNT(*) FROM article_tags at WHERE at.tag_id = t.id) AS article_count
           FROM tags t
           ORDER BY t.name"""
    ).fetchall()
    return render_template("admin_manage.html", categories=categories, tags=tags)
