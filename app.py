# 2024214408 郝寿辰
import os

from flask import Flask, g, render_template, session

from admin import admin_bp
from articles import articles_bp
from auth import auth_bp
from comments import comments_bp
from db import (
    AUDIT_LABELS,
    DEFAULT_DATABASE,
    ROLE_LABELS,
    STATUS_LABELS,
    close_db,
    get_db,
    init_database,
)


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-secret-key-change-me"),
        DATABASE=os.environ.get("BLOG_DATABASE", DEFAULT_DATABASE),
    )
    if test_config:
        app.config.update(test_config)

    init_database(app.config["DATABASE"])
    app.teardown_appcontext(close_db)
    app.register_blueprint(auth_bp)
    app.register_blueprint(articles_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(comments_bp)

    @app.before_request
    def load_logged_in_user():
        user_id = session.get("user_id")
        g.user = None
        if user_id is not None:
            g.user = get_db().execute(
                "SELECT * FROM users WHERE id = ?", (user_id,)
            ).fetchone()

    @app.context_processor
    def inject_globals():
        return {
            "STATUS_LABELS": STATUS_LABELS,
            "ROLE_LABELS": ROLE_LABELS,
            "AUDIT_LABELS": AUDIT_LABELS,
        }

    @app.errorhandler(403)
    def forbidden(error):
        return render_template("error.html", code=403, message="没有权限访问该页面。"), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template("error.html", code=404, message="页面或文章不存在。"), 404

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
