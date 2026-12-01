"""Research highlights, including the tag links shared by the previous site."""

from flask import Blueprint, abort, render_template, request

from . import store
from .i18n import localized


bp = Blueprint("work", __name__)

# Old links used numbered fragments. Keep those attached to the original work
# when editors later change the sort order or add another highlight.
LEGACY_ANCHORS = {
    "neuromorphic-computing-paradigms-enhance-robustness-through-spiking-neural-networks": "project-1",
    "care-bn-precise-moving-statistics-for-stabilizing-spiking-neural-networks-in-reinforcement-learning": "project-2",
    "usp-gaussian-unifying-spike-based-image-reconstruction-pose-correction-and-gaussian-splatting": "project-3",
}


def _filters():
    query = (request.args.get("q") or "").strip()
    tag = (request.args.get("tag") or "").strip()
    legacy = (request.args.get("search") or "").strip().strip('"').strip()
    if legacy.lower().startswith("tag:"):
        tag = tag or legacy[4:].strip()
    elif not query:
        query = legacy
    return {k: v for k, v in (("q", query), ("tag", tag)) if v}


def _matches(raw, query, tag):
    versions = (raw, raw.get("i18n", {}).get("en", {}))
    # A shared link may use either language, even when the editor has
    # translated only some topics or changed their order.
    if tag and not any(tag == label.casefold() for data in versions
                       for label in data.get("topics", [])):
        return False
    words = query.casefold().split()
    if not words:
        return True
    parts = []
    for data in versions:
        parts.extend(data.get(k, "") for k in ("title", "summary", "body", "results", "citation"))
        parts.extend(data.get("topics", []))
    haystack = " ".join(parts).casefold()
    return all(word in haystack for word in words)


@bp.get("/recent-work/")
def index():
    filters = _filters()
    query = filters.get("q", "")
    tag = filters.get("tag", "").casefold()
    results = []
    options = {}
    rows = sorted(store.records("work", public=True), key=lambda row: (
        row["data"].get("order") is None, row["data"].get("order") or 0, row["slug"]))
    for raw in rows:
        record = localized(raw)
        topics = record["data"].get("topics", [])
        for topic in topics:
            options.setdefault(topic.casefold(), topic)
        if _matches(raw["data"], query, tag):
            results.append({"record": record, "topics": topics,
                            "anchor": LEGACY_ANCHORS.get(record["slug"], "work-" + record["slug"])})
    return render_template("work/list.html", results=results, options=options,
                           query=query, tag=tag, filters=filters)


def _render(raw):
    record = localized(raw)
    papers = []
    for slug in dict.fromkeys(record["data"].get("papers", [])):
        paper = store.get_record("publications", slug, public=True)
        if paper:
            papers.append(localized(paper))
    people = {r["slug"]: r for r in store.records("people", public=True)} if papers else {}
    return render_template("work/detail.html", record=record, papers=papers, people=people,
                           filters=_filters())


@bp.get("/recent-work/<slug>/")
def detail(slug):
    record = store.get_record("work", slug, public=True)
    if record is None:
        abort(404)
    return _render(record)


def render_preview(record):
    return _render(record)
