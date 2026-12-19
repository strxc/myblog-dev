# 2024214408 郝寿辰
from flask import (
    Blueprint,
    abort,
    flash,
    g,
    redirect,
    request,
    url_for,
)

from auth import login_required
from db import get_db, now_str

comments_bp = Blueprint("comments", __name__)


@comments_bp.route("/article/<int:article_id>/comment", methods=["POST"])
@login_required
def add_comment(article_id):
    db = get_db()
    article = db.execute(
        "SELECT id, status FROM articles WHERE id = ?", (article_id,)
    ).fetchone()
    if article is None:
        abort(404)
    if article["status"] != "published":
        abort(404)

    content = request.form.get("content", "").strip()
    if not content:
        flash("评论内容不能为空。", "error")
    elif len(content) > 2000:
        flash("评论内容不能超过 2000 个字符。", "error")
    else:
        db.execute(
            "INSERT INTO comments (article_id, user_id, content, created_at) VALUES (?, ?, ?, ?)",
            (article_id, g.user["id"], content, now_str()),
        )
        db.commit()
        flash("评论发表成功。", "success")

    return redirect(
        url_for("articles.article_detail", article_id=article_id) + "#comments"
    )
