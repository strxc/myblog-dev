# 2024214408 郝寿辰
import re
from functools import wraps

from flask import (
    Blueprint,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from db import get_db, now_str

auth_bp = Blueprint("auth", __name__)


def _safe_next(target):
    if target and target.startswith("/") and not target.startswith("//"):
        return target
    return url_for("articles.index")


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if g.user is None:
            flash("请先登录后再操作。", "error")
            return redirect(url_for("auth.login", next=request.full_path))
        return view(*args, **kwargs)

    return wrapped_view


def admin_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if g.user is None:
            flash("请先登录后再操作。", "error")
            return redirect(url_for("auth.login", next=request.path))
        if g.user["role"] != "admin":
            abort(403)
        return view(*args, **kwargs)

    return wrapped_view


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if g.user is not None:
        return redirect(url_for("articles.index"))

    username = ""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")
        error = None

        if not re.fullmatch(r"[A-Za-z0-9_]{3,20}", username):
            error = "用户名需为 3-20 位字母、数字或下划线。"
        elif len(password) < 6:
            error = "密码至少 6 位。"
        elif password != confirm:
            error = "两次输入的密码不一致。"
        elif (
            get_db()
            .execute("SELECT 1 FROM users WHERE username = ?", (username,))
            .fetchone()
        ):
            error = "该用户名已被占用。"

        if error:
            flash(error, "error")
        else:
            db = get_db()
            db.execute(
                "INSERT INTO users (username, password_hash, role, created_at) VALUES (?, ?, ?, ?)",
                (username, generate_password_hash(password), "author", now_str()),
            )
            db.commit()
            flash("注册成功，请登录。", "success")
            return redirect(url_for("auth.login"))

    return render_template("register.html", username=username)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if g.user is not None:
        return redirect(url_for("articles.index"))

    next_url = request.args.get("next") or request.form.get("next") or ""
    username = ""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = (
            get_db()
            .execute("SELECT * FROM users WHERE username = ?", (username,))
            .fetchone()
        )
        if user is None or not check_password_hash(user["password_hash"], password):
            flash("用户名或密码错误。", "error")
        else:
            session.clear()
            session["user_id"] = user["id"]
            flash(f"欢迎回来，{user['username']}！", "success")
            return redirect(_safe_next(next_url))

    return render_template("login.html", username=username, next_url=next_url)


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("已退出登录。", "success")
    return redirect(url_for("articles.index"))
