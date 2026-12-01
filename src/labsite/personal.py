"""Serve the standalone faculty site under the lab's own origin."""

from runpy import run_path

from flask import Blueprint, abort, current_app, redirect, request, send_from_directory, url_for

from . import ROOT


SITE = ROOT / "personal-site"
bp = Blueprint("personal", __name__, url_prefix="/zhaofei-yu")


def init_app(app):
    # Use the standalone renderer so a fresh checkout can serve both language editions.
    render_pages = run_path(str(SITE / "build.py"))["render_pages"]
    app.extensions["personal_pages"] = dict(render_pages(mounted=True))
    app.register_blueprint(bp)


@bp.get("/", defaults={"language": "zh"})
@bp.get("/<any(en):language>/")
def home(language):
    return page("en/index.html" if language == "en" else "index.html")


@bp.get("/assets/<path:filename>")
def assets(filename):
    # Some Windows MIME registries omit WebP, which makes a full-size figure download.
    mimetype = "image/webp" if filename.lower().endswith(".webp") else None
    return send_from_directory(SITE / "public", filename, mimetype=mimetype)


@bp.get("/<path:filename>")
def page(filename):
    pages = current_app.extensions["personal_pages"]
    if filename.endswith("/"):
        filename += "index.html"
    if filename in pages:
        response = current_app.response_class(pages[filename], mimetype="text/html")
        response.headers["Content-Language"] = "en" if "en" in filename.split("/") else "zh-CN"
        return response
    if f"{filename}/index.html" in pages:
        target = url_for("personal.page", filename=filename + "/")
        query = request.query_string.decode("latin-1")
        return redirect(target + ("?" + query if query else ""), code=308)
    abort(404)
