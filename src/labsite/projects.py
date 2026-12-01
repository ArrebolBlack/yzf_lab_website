"""Public research datasets and their original project addresses."""

from pathlib import PurePosixPath
from urllib.parse import urlsplit

from flask import Blueprint, abort, render_template

from . import store
from .i18n import localized
from .legacy_media import asset_url
from .views import external_url


bp = Blueprint("projects", __name__)
IMAGE_SUFFIXES = {".avif", ".gif", ".jpeg", ".jpg", ".png", ".webp"}


@bp.get("/datasets/")
def index():
    projects = [localized(row) for row in store.records("projects", public=True)]
    projects.sort(key=lambda row: (
        row["data"].get("order") is None, row["data"].get("order"),
        row["data"]["title"].casefold(), row["slug"]))
    return render_template("projects/index.html", projects=projects)


def _render(record):
    record = localized(record)
    data = record["data"]
    cover_source = data.get("image_url")
    cover = asset_url(cover_source)
    cover_label = ""
    resources = []
    figures = []
    for link in data.get("links", []):
        url = external_url(link.get("url"))
        if not url:
            continue
        if url == cover_source:
            cover_label = link.get("label", "")
        elif PurePosixPath(urlsplit(url).path).suffix.lower() in IMAGE_SUFFIXES:
            figures.append({**link, "url": asset_url(url)})
        else:
            resources.append(link)
    animated = cover and urlsplit(cover).path.lower().endswith(".gif")
    return render_template("projects/detail.html", record=record, cover=cover,
                           cover_label=cover_label, animated=animated,
                           resources=resources, figures=figures)


@bp.get("/project/<slug>/")
def detail(slug):
    record = store.get_record("projects", slug, public=True)
    if record is None:
        abort(404)
    return _render(record)


def preview(record):
    return _render(record)
