"""Application factory for the public site and its editorial workspace."""

import os
import secrets
from datetime import date, timedelta
from pathlib import Path

from flask import Flask, render_template, request

ROOT = Path(__file__).resolve().parents[2]


def instance_directory():
    return Path(os.environ.get("YZF_INSTANCE_DIR", ROOT / "instance")).resolve()


def session_secret(directory):
    directory.mkdir(parents=True, exist_ok=True)
    key_path = directory / "session.key"
    try:
        with key_path.open("x", encoding="ascii") as output:
            output.write(secrets.token_hex(48))
    except FileExistsError:
        pass
    return key_path.read_text(encoding="ascii").strip()


def create_app(config=None):
    from . import admin, auth, community, i18n, legacy_media, legacy_urls, media, personal, projects, store, views, work
    from .schema import safe_video_url

    directory = instance_directory()
    app = Flask(__name__, static_folder=str(ROOT / "public"), static_url_path="/static")
    app.config.from_mapping(
        DATABASE=str(directory / "lab.sqlite3"),
        SESSION_COOKIE_NAME="yzf_editor",
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
        MAX_CONTENT_LENGTH=10 * 1024 * 1024,
        MAX_FORM_MEMORY_SIZE=2 * 1024 * 1024,
        TRUSTED_HOSTS=["localhost", "127.0.0.1", "[::1]"],
    )
    if config:
        app.config.update(config)
    if not app.config.get("LEGACY_MEDIA_DIR"):
        database = str(app.config["DATABASE"])
        media_parent = directory if database == ":memory:" or database.startswith("file:") else Path(database).resolve().parent
        app.config["LEGACY_MEDIA_DIR"] = os.environ.get("YZF_LEGACY_MEDIA_DIR") or media_parent / "legacy-media"
    if not app.config.get("SECRET_KEY"):
        app.config["SECRET_KEY"] = session_secret(directory)
    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    store.init_app(app)
    app.add_template_global(legacy_media.asset_url)
    app.add_template_global(safe_video_url)
    auth.init_app(app)
    i18n.init_app(app)
    app.register_blueprint(media.bp)
    app.register_blueprint(legacy_media.bp)
    app.register_blueprint(views.bp)
    app.register_blueprint(work.bp)
    app.register_blueprint(community.bp)
    app.register_blueprint(projects.bp)
    personal.init_app(app)
    app.register_blueprint(admin.bp)
    legacy_urls.init_app(app)
    with app.app_context():
        store.init_db()
        auth.init_db()
        media.init_db()

    @app.context_processor
    def shared_template_values():
        settings = i18n.localized(store.get_record("site", "lab", public=True))
        return {
            "site": settings["data"] if settings else {"name": "YZF Lab"},
            "current_year": date.today().year,
            "media_choices": media.media_choices,
            "image_alt": media.image_alt,
        }

    @app.after_request
    def response_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        if request.path == "/admin" or request.path.startswith("/admin/"):
            response.headers["Cache-Control"] = "private, no-store"
            response.headers["X-Robots-Tag"] = "noindex, nofollow"
        return response

    @app.get("/robots.txt")
    def robots():
        return "User-agent: *\nDisallow: /admin\nSitemap: " + request.url_root + "sitemap.xml\n", 200, {"Content-Type": "text/plain; charset=utf-8"}

    @app.get("/favicon.ico")
    def favicon():
        return app.send_static_file("favicon.ico")

    @app.get("/sitemap.xml")
    def sitemap():
        from urllib.parse import quote
        from xml.etree.ElementTree import Element, SubElement, tostring

        urls = ["", "people", "publications", "news", "join", "gallery/",
                "education/", "contact/", "datasets/", "recent-work/", "zhaofei-yu/", "zhaofei-yu/en/"]
        details = {"people": "people/{}", "publications": "publications/{}", "news": "news/{}",
                   "join": "join/{}", "work": "recent-work/{}/", "projects": "project/{}/"}
        for kind, pattern in details.items():
            urls.extend(pattern.format(quote(item["slug"], safe=""))
                        for item in store.records(kind, public=True))
        tree = Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
        for path in urls:
            SubElement(SubElement(tree, "url"), "loc").text = request.url_root + path
        return tostring(tree, encoding="utf-8", xml_declaration=True), 200, {"Content-Type": "application/xml"}

    @app.errorhandler(404)
    @app.errorhandler(400)
    @app.errorhandler(403)
    @app.errorhandler(413)
    def display_error(error):
        messages = {
            404: ("页面暂未公开或地址有误", "可以从首页重新寻找研究、成员或论文。"),
            400: ("请求未能完成", "请返回上一页，刷新后再试。"),
            403: ("当前操作需要重新确认", "请刷新表单或重新登录后再试。"),
            413: ("文件过大", "请压缩图片后再上传。"),
        }
        title, message = messages[error.code]
        return render_template("error.html", error_title=title, message=message, status=error.code), error.code

    return app
