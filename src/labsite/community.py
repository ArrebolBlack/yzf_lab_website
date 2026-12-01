"""Public teaching and contact pages."""

from flask import Blueprint, render_template

from .i18n import localized
from .views import _number, _published_lead, _rows, _site

bp = Blueprint("community", __name__)


@bp.get("/education/")
def education():
    courses = sorted(_rows("courses"), key=lambda row: (
        _number(row["data"].get("order"), 999999), row["slug"]))
    return render_template("community/education.html", courses=courses)


@bp.get("/contact/")
def contact():
    return render_template("community/contact.html", lead=_published_lead(_site()))


def render_preview(record):
    return render_template("community/education.html", courses=[localized(record)], is_preview=True)
