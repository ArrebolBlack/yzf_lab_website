"""Local accounts, signed editor sessions, and form verification."""

import hmac
import secrets
import sqlite3
import time
from contextlib import contextmanager
from urllib.parse import urlsplit

from flask import (
    Blueprint, abort, current_app, redirect, render_template, request, session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

bp = Blueprint("auth", __name__)


@contextmanager
def connection():
    db = sqlite3.connect(current_app.config["DATABASE"], timeout=10)
    db.row_factory = sqlite3.Row
    try:
        with db:
            yield db
    finally:
        db.close()


def init_db():
    with connection() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS accounts (
            username TEXT PRIMARY KEY, password_hash TEXT NOT NULL, role TEXT NOT NULL,
            auth_version INTEGER NOT NULL DEFAULT 1, failed_attempts INTEGER NOT NULL DEFAULT 0,
            locked_until REAL NOT NULL DEFAULT 0
        )""")


def set_account(username, password, role="operator"):
    username = username.strip()
    if not username or len(username) > 80 or len(password) < 12:
        raise ValueError("请提供有效用户名和至少 12 个字符的密码。")
    if role not in {"operator", "maintainer"}:
        raise ValueError("未知账号角色。")
    with connection() as db:
        db.execute("""INSERT INTO accounts(username, password_hash, role) VALUES (?, ?, ?)
            ON CONFLICT(username) DO UPDATE SET password_hash=excluded.password_hash,
            role=excluded.role, auth_version=auth_version+1, failed_attempts=0, locked_until=0""",
            (username, generate_password_hash(password), role))


def csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)
    return session["csrf_token"]


def safe_destination(value):
    if not value or not value.startswith("/admin/") or "\\" in value:
        return "/admin/"
    parts = urlsplit(value)
    if parts.path in ("/admin/login", "/admin/logout"):
        return "/admin/"
    return value


def authenticate(username, password):
    with connection() as db:
        account = db.execute("SELECT * FROM accounts WHERE username=?", (username,)).fetchone()
        now = time.time()
        if account is None or account["locked_until"] > now:
            return None
        if check_password_hash(account["password_hash"], password):
            db.execute("UPDATE accounts SET failed_attempts=0, locked_until=0 WHERE username=?", (username,))
            return account
        db.execute("""UPDATE accounts SET
            locked_until=CASE WHEN failed_attempts >= 7 THEN ? ELSE 0 END,
            failed_attempts=CASE WHEN failed_attempts >= 7 THEN 0 ELSE failed_attempts+1 END
            WHERE username=?""", (now + 120, username))
        return None


@bp.route("/admin/login", methods=["GET", "POST"])
def login():
    destination = safe_destination(request.values.get("next", ""))
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        account = authenticate(username, request.form.get("password", ""))
        if account:
            session.clear()
            session.update(user=account["username"], role=account["role"], auth_version=account["auth_version"])
            session.permanent = True
            return redirect(destination, code=303)
        error = "登录未成功，请核对用户名和密码。连续多次失败后请稍候再试。"
    return render_template("login.html", error=error, destination=destination), 401 if error else 200


@bp.post("/admin/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"), code=303)


def init_app(app):
    app.register_blueprint(bp)
    app.jinja_env.globals["csrf_token"] = csrf_token

    @app.before_request
    def editor_access():
        if session.get("user"):
            with connection() as db:
                account = db.execute("SELECT auth_version FROM accounts WHERE username=?", (session["user"],)).fetchone()
            if not account or account["auth_version"] != session.get("auth_version"):
                session.clear()
        if request.path == "/admin" or request.path.startswith("/admin/"):
            if request.endpoint != "auth.login" and not session.get("user"):
                return redirect(url_for("auth.login", next=request.full_path.rstrip("?")), code=303)
            if request.method == "POST":
                token = request.form.get("csrf_token", "")
                expected = session.get("csrf_token", "")
                if not expected or not hmac.compare_digest(expected.encode(), token.encode()):
                    abort(403)
