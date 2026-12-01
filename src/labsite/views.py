from collections import defaultdict
from datetime import datetime, timezone
from io import BytesIO
from itertools import groupby
import re
from urllib.parse import parse_qs, quote, unquote, urlencode, urlsplit
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from flask import Blueprint, abort, render_template, request, send_file, url_for

from . import store
from .citations import bibtex_entry
from .i18n import localized
from .schema import normalize_doi


bp = Blueprint("web", __name__)
PAGE_SIZE = 20


@bp.app_template_global()
def external_url(value):
    """Return a visitor-facing HTTP(S) link, including for unvalidated drafts."""
    if not isinstance(value, str):
        return ""
    value = value.strip()
    if "\\" in value or any(char.isspace() or ord(char) < 32 for char in value):
        return ""
    try:
        parts = urlsplit(value)
        if parts.scheme in {"http", "https"} and parts.hostname:
            return value
    except ValueError:
        pass
    return ""


@bp.app_template_global()
def email_url(value, subject=""):
    if not isinstance(value, str) or not re.fullmatch(r"[^\s@,;<>?#/\\]+@[\w.-]+\.[\w-]+", value):
        return ""
    link = "mailto:" + quote(value, safe="@.+-_")
    return link + ("?" + urlencode({"subject": subject}) if subject else "")


def _paper_resource_key(url, label, doi):
    parts = urlsplit(url)
    path = unquote(parts.path).rstrip("/")
    if parts.hostname in {"doi.org", "dx.doi.org"} and not parts.fragment:
        return ("doi", path.lstrip("/").casefold())
    if doi and label.casefold() in {"原文", "论文", "全文", "paper", "full text"} and not parts.fragment:
        if path.casefold().endswith("/" + doi) or any(
            value.casefold() == doi for value in parse_qs(parts.query).get("id", [])
        ):
            return ("doi", doi)
        # Elsevier's primary article links use a PII even when the record has a DOI.
        if doi.startswith("10.1016/") and parts.hostname in {"www.sciencedirect.com", "sciencedirect.com"}:
            if re.fullmatch(r"/science/article/(?:abs/)?pii/[A-Za-z0-9]+", path):
                return ("doi", doi)
    return ("url", url)


@bp.app_template_global()
def publication_resources(record):
    data = record["data"]
    doi = normalize_doi(data.get("doi"))
    links = list(data.get("links", []))
    if doi:
        links.append({"label": "DOI", "url": "https://doi.org/" + quote(doi, safe="/()-.")})
    resources = []
    seen = set()
    for item in links:
        url = external_url(item.get("url"))
        if url:
            label = item.get("label") or "研究资源"
            key = _paper_resource_key(url, label, doi)
            if key not in seen:
                resources.append({"label": label, "url": url})
                seen.add(key)
    return resources


_RESOURCE_KIND = {
    "document": {"原文", "论文", "预印本", "全文", "paper", "full text", "preprint", "pdf", "arxiv", "doi"},
    "website": {"网站", "项目", "主页", "项目主页", "项目网站", "website", "project", "project page",
                "project website", "homepage", "project homepage"},
    "github": {"github", "github repo", "github repository"},
    "huggingface": {"hugging face", "huggingface", "hf"},
    "code": {"代码", "源码", "源代码", "code", "source code", "repository"},
    "data": {"数据", "数据集", "data", "dataset"},
}


@bp.app_template_global()
def paper_resource_kind(label, url):
    """Choose a resource icon without changing the editor's link or its caption."""
    parts = urlsplit(url)
    host = (parts.hostname or "").lower().rstrip(".")
    caption = " ".join(label.casefold().split())
    if parts.path.lower().endswith(".pdf"):
        return "document"
    if host in {"hf.co", "huggingface.co", "hf.space"} or host.endswith((".huggingface.co", ".hf.space")):
        return "huggingface"
    if host in {"github.com", "www.github.com", "gist.github.com"}:
        return "github"
    for kind, labels in _RESOURCE_KIND.items():
        if caption in labels:
            return kind
    if host.endswith(".github.io"):
        return "website"
    return "link"


def _rows(kind):
    return [localized(record) for record in store.records(kind, public=True)]


def _site():
    record = localized(store.get_record("site", "lab", public=True))
    return record["data"] if record else {}


def _detail(kind, slug):
    record = store.get_record(kind, slug, public=True)
    if record is None:
        abort(404)
    return localized(record)


def _by_slug(records):
    return {record["slug"]: record for record in records}


def _number(value, default=0):
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


def _directions():
    return sorted(_rows("research"), key=lambda r: (
        _number(r["data"].get("order"), 999999), r["data"].get("title", ""), r["slug"]))


def _papers():
    return sorted(_rows("publications"), key=lambda r: (
        -_number(r["data"].get("year")), r["data"].get("title", "").casefold(), r["slug"]))


def _news():
    rows = sorted(_rows("news"), key=lambda r: r["slug"])
    return sorted(rows, key=lambda r: (r["data"].get("date", ""), r.get("published_at") or ""),
                  reverse=True)


def _resolve(slugs, records):
    index = _by_slug(records)
    return [index[slug] for slug in dict.fromkeys(slugs or []) if slug in index]


def _by_direction(records):
    result = defaultdict(list)
    for record in records:
        for slug in dict.fromkeys(record["data"].get("directions", [])):
            result[slug].append(record)
    return result


def direction_highlight(direction, public_papers_by_slug):
    paper = public_papers_by_slug.get(direction["data"].get("representative_paper"))
    if paper and direction["slug"] not in paper["data"].get("directions", []):
        paper = None
    return {"direction": direction, "paper": paper}


def home_sections(site, preview_direction=None):
    """Select the same public content for the homepage and the editor's impact report."""
    directions = _directions()
    papers = _papers()
    selected = (_resolve(site.get("featured_directions"), directions) or directions)[:3]
    if preview_direction:
        selected = [preview_direction]
        directions = selected
    primary_slugs = {row["slug"] for row in selected}
    ordered_directions = selected + [row for row in directions if row["slug"] not in primary_slugs]
    people = _rows("people")
    project = None
    if project_slug := site.get("featured_project"):
        project = localized(store.get_record("projects", project_slug, public=True))
    chosen_papers = [r for r in _resolve(site.get("featured_papers"), papers)
                     if (r["data"].get("contribution") or "").strip()]
    recent = sorted(papers, key=lambda r: (
        _number(r["data"].get("year")), r.get("published_at") or ""), reverse=True)
    by_direction = _by_direction(papers)
    paper_index = _by_slug(papers)
    direction_highlights = [direction_highlight(direction, paper_index) for direction in selected]
    paired = [entry["paper"] for entry in direction_highlights if entry["paper"]]
    studies = _resolve([row["slug"] for row in paired + chosen_papers], papers) or recent[:2]
    direction_papers = {}
    for direction in ordered_directions:
        slug = direction["slug"]
        related = by_direction.get(slug, [])
        if related:
            direction_papers[slug] = direction_highlight(direction, paper_index)["paper"] or related[0]
    return {
        "directions": ordered_directions,
        "papers_by_direction": by_direction,
        "people_by_direction": _by_direction(_directory_people(people)),
        "featured_project": project,
        "papers": (chosen_papers or recent)[:3],
        "papers_featured": bool(chosen_papers),
        "recent_work": sorted(_rows("work"), key=lambda r: (
            _number(r["data"].get("order"), 999999), r["slug"]))[:3],
        "recent_papers": recent[:2],
        "direction_highlights": direction_highlights,
        "selected_studies": studies,
        "direction_papers": direction_papers,
        "news": _news()[:4],
        "people_by_slug": _by_slug(people),
    }


def _home(site, **context):
    return render_template("home.html", site=site, **home_sections(site), **context)


@bp.get("/")
def home():
    return _home(_site())


def _gallery(site, **context):
    project = None
    if slug := site.get("featured_project"):
        project = localized(store.get_record("projects", slug, public=True))
    return render_template("pages/gallery.html", site=site, featured_project=project, **context)


@bp.get("/gallery/")
def gallery():
    return _gallery(_site())


@bp.app_template_global()
def member_contact_links(data):
    """Classify a member's published contact destinations for the directory and profile."""
    resources = []
    if email := email_url(data.get("email")):
        resources.append(("email", data["email"], email))
    candidates = [("home", "", data.get("website"))]
    candidates.extend(("link", item.get("label", ""), item.get("url")) for item in data.get("links", []))
    seen = set()
    order = {"email": 0, "scholar": 1, "github": 2, "home": 3, "link": 4}
    for symbol, label, target in candidates:
        href = external_url(target)
        if not href or href.rstrip("/") in seen:
            continue
        seen.add(href.rstrip("/"))
        host = urlsplit(href).hostname.lower()
        if host in {"github.com", "www.github.com"}:
            symbol = "github"
        elif re.fullmatch(r"scholar\.google\.(?:com|[a-z]{2}|com\.[a-z]{2}|co\.[a-z]{2})", host):
            symbol = "scholar"
        elif host.endswith(".github.io") or label.casefold() in {"homepage", "website", "personal website", "个人主页", "学术主页"}:
            symbol = "home"
        resources.append((symbol, label, href))
    return sorted(resources, key=lambda entry: order[entry[0]])


def _people_group(data):
    if data.get("membership") == "alumni":
        return 7, "校友"
    groups = {
        "负责人": (0, "负责人及教师"), "教师": (0, "负责人及教师"),
        "研究人员": (1, "研究人员"), "博士后": (2, "博士后"),
        "博士生": (3, "博士生"), "硕士生": (4, "硕士生"), "本科生": (5, "本科生"),
    }
    return groups.get(data.get("role"), (6, "其他成员"))


def _directory_people(records):
    def key(record):
        data = record["data"]
        group, _ = _people_group(data)
        year_key = "end_year" if data.get("membership") == "alumni" else "start_year"
        return (group, group == 0 and data.get("role") != "负责人", -_number(data.get(year_key)),
                data.get("name", ""), record["slug"])
    members = (row for row in records if row["data"].get("membership") != "affiliate")
    return sorted(members, key=key)


@bp.get("/people")
def people():
    groups = [(group, list(records)) for group, records in
              groupby(_directory_people(_rows("people")), key=lambda r: _people_group(r["data"])[1])]
    return render_template("pages/people.html", groups=groups, direction_map=_by_slug(_directions()))


def _person(record, **context):
    related = [paper for paper in _papers()
               if any(a.get("member") == record["slug"] for a in paper["data"].get("authors", []))]
    return render_template("pages/person.html", record=record, related_papers=related,
                           resolved_directions=_resolve(record["data"].get("directions"), _directions()),
                           mentors=_resolve(record["data"].get("mentors"), _rows("people")), **context)


@bp.get("/people/<slug>")
def person(slug):
    return _person(_detail("people", slug))


_PAPER_TOPICS = {
    "Retinal Encoding/Decoding": "视网膜编码与解码",
    "Spiking Neural Networks": "脉冲神经网络",
    "Neuromorphic camera": "神经形态相机",
    "Others": "其他",
}


@bp.app_template_global()
def paper_topic_label(topic):
    from .i18n import lang

    return _PAPER_TOPICS.get(topic, topic) if lang() == "zh" else topic


def _paper_venue(data):
    return data.get("venue_short") or data.get("venue", "")


_VENUE_DISTINCTION = re.compile(
    r"\s*[(（](oral|spotlight|highlight|best (?:student )?paper|honorable mention)(?: award)?[)）][.。]?\s*$",
    re.I,
)


@bp.app_template_global()
def paper_venue_details(record):
    venue = record["data"].get("venue", "")
    source = record.get("source_data", record["data"]).get("venue", "")
    match = _VENUE_DISTINCTION.search(venue) or _VENUE_DISTINCTION.search(source)
    return _VENUE_DISTINCTION.sub("", venue).strip(), match.group(1).title() if match else ""


def _paper_search(source, terms, phrases, tags, people):
    labels = set()
    fields = [str(source.get("year", "")), source.get("doi", "")]
    for data in (source, source.get("i18n", {}).get("en", {})):
        topic = data.get("topic", "")
        labels.update((_paper_venue(data), topic, _PAPER_TOPICS.get(topic, "")))
        fields.extend((data.get("title", ""), data.get("display_title", ""), data.get("venue", "")))
        if distinction := _VENUE_DISTINCTION.search(data.get("venue", "")):
            labels.add(distinction.group(1))
    if tags and tags.isdisjoint(label.casefold() for label in labels if label):
        return False
    fields.extend(labels)
    for author in source.get("authors", []):
        fields.append(author.get("name", ""))
        member = people.get(author.get("member"))
        if member:
            profile = member.get("source_data", member["data"])
            fields.extend((profile.get("name", ""), profile.get("english_name", "")))
            fields.append(profile.get("i18n", {}).get("en", {}).get("name", ""))
    text = " ".join(fields).casefold()
    return all(term in text for term in terms) and (
        not phrases or any(phrase in text for phrase in phrases))


def _archive_params(kind):
    params = {}
    for key in (("q", "year", "venue", "topic") if kind == "publications" else ("year",)):
        # The previous site's shareable search URLs used ?search=.
        fallback = request.args.get("search", "") if key == "q" else ""
        value = request.args.get(key, fallback).strip()
        if value:
            params[key] = value
    page = _number(request.args.get("page"), 1)
    if page > 1:
        params["page"] = page
    return params


def _archive(kind, records):
    is_paper = kind == "publications"
    people = _by_slug(_rows("people")) if is_paper else {}
    params = _archive_params(kind)
    year = params.get("year", "")
    q = params.get("q", "")
    venue = params.get("venue", "").casefold()
    topic = params.get("topic", "").casefold()
    terms, phrases, tags = [], [], set()
    for part in re.findall(r'"[^"]*"|\S+', q.casefold()):
        if part.startswith('"tag:') and part.endswith('"'):
            tags.add(part[5:-1].strip())
        elif part.startswith('"') and part.endswith('"'):
            phrases.append(part[1:-1].strip())
        else:
            terms.append(part)

    def year_of(record):
        data = record["data"]
        return str(data.get("year", "")) if is_paper else data.get("date", "")[:4]

    def matches(record):
        if year and year_of(record) != year:
            return False
        source = record.get("source_data", record["data"])
        if ((venue and venue != _paper_venue(source).casefold()) or
                (topic and topic != source.get("topic", "").casefold())):
            return False
        return not q or _paper_search(source, terms, phrases, tags, people)

    years = sorted({year_of(r) for r in records} - {""}, reverse=True)
    venue_labels, topic_labels = {}, {}
    if is_paper:
        for record in records:
            data = record["data"]
            source = record.get("source_data", data)
            if key := _paper_venue(source):
                venue_labels[key] = _paper_venue(data)
            if key := source.get("topic"):
                topic_labels[key] = paper_topic_label(data["topic"])
    venues = sorted(venue_labels, key=lambda v: venue_labels[v].casefold())
    topics = [t for t in _PAPER_TOPICS if t in topic_labels]
    topics += sorted(topic_labels.keys() - set(topics), key=lambda t: topic_labels[t].casefold())
    filtered = [r for r in records if matches(r)]
    total = len(filtered)
    pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
    page = min(params.get("page", 1), pages)
    params.pop("page", None)
    list_endpoint = "web." + kind
    detail_endpoint = "web.publication" if is_paper else "web.news_detail"

    def page_url(n):
        return url_for(list_endpoint, **params, **({"page": n} if n > 1 else {}))

    def detail_url(record):
        return url_for(detail_endpoint, slug=record["slug"], **params,
                       **({"page": page} if page > 1 else {}))

    page_numbers = sorted({1, pages, *range(max(1, page - 2), min(pages, page + 2) + 1)})
    items = filtered[(page - 1) * PAGE_SIZE:page * PAGE_SIZE]
    groups = [(key, list(rows)) for key, rows in groupby(items, key=year_of)]
    pager = dict(page=page, pages=pages, total=total, numbers=page_numbers, url=page_url)
    return render_template(
        f"pages/{kind}.html", groups=groups, pager=pager, q=q, year=year, years=years,
        venue=params.get("venue", ""), venues=venues, topic=params.get("topic", ""), topics=topics,
        venue_labels=venue_labels, topic_labels=topic_labels,
        detail_url=detail_url, people_by_slug=people)


@bp.get("/publications")
def publications():
    return _archive("publications", _papers())


def _publication(record, **context):
    return render_template(
        "pages/publication.html", record=record,
        list_url=url_for("web.publications", **_archive_params("publications")),
        people_by_slug=_by_slug(_rows("people")),
        resolved_directions=_resolve(record["data"].get("directions"), _directions()), **context)


@bp.get("/publications/<slug>")
def publication(slug):
    return _publication(_detail("publications", slug))


@bp.get("/publications/<slug>/citation.bib")
def publication_citation(slug):
    record = store.get_record("publications", slug, public=True)
    if record is None:
        abort(404)
    entry = bibtex_entry(record, publication_resources(record))
    response = send_file(BytesIO(entry.encode("utf-8")), mimetype="application/x-bibtex; charset=utf-8",
                         as_attachment=True, download_name=f"{slug}.bib")
    response.cache_control.no_store = True
    return response


@bp.get("/news")
def news():
    return _archive("news", _news())


def _news_detail(record, **context):
    return render_template(
        "pages/news_detail.html", record=record, list_url=url_for("web.news", **_archive_params("news")),
        related_papers=_resolve(record["data"].get("papers"), _papers()), **context)


@bp.get("/news/<slug>")
def news_detail(slug):
    return _news_detail(_detail("news", slug))


def _lab_date(site):
    zone = site.get("timezone") or "UTC"
    try:
        tz = ZoneInfo(zone)
    except (TypeError, ValueError, ZoneInfoNotFoundError):
        tz = timezone.utc
    return datetime.now(tz).date().isoformat()


def _opportunity_status(data, today):
    if data.get("start_date") and today < data["start_date"]:
        return "即将开放"
    if data.get("end_date") and today > data["end_date"]:
        return "已截止"
    return "开放"


def _join(records, **context):
    site = _site()
    today = _lab_date(site)
    priorities = {"开放": 0, "即将开放": 1, "已截止": 2}
    guides = sorted((r for r in records if r["data"].get("advisory")), key=lambda r: r["slug"])
    opportunities = [(r, _opportunity_status(r["data"], today)) for r in records
                     if not r["data"].get("advisory")]
    opportunities.sort(key=lambda item: (priorities[item[1]], item[0]["data"].get("title", "")))
    return render_template("pages/join.html", site=site, opportunities=opportunities, guides=guides,
                           is_open=any(state == "开放" for _, state in opportunities), **context)


@bp.get("/join")
def join():
    return _join(_rows("join"))


def _join_detail(record, **context):
    site = _site()
    status = None if record["data"].get("advisory") else _opportunity_status(record["data"], _lab_date(site))
    return render_template("pages/join_detail.html", site=site, record=record, status=status,
                           direction_map=_by_slug(_directions()), **context)


@bp.get("/join/<slug>")
def join_detail(slug):
    return _join_detail(_detail("join", slug))


def render_preview(kind, record):
    """Render the saved private draft inside the authenticated preview route."""
    record = localized(record)
    context = {"is_preview": True}
    details = {"people": _person, "publications": _publication, "news": _news_detail}
    if kind in details:
        return details[kind](record, **context)
    if kind == "site":
        if request.args.get("section") == "gallery":
            return _gallery(record["data"], **context)
        return _home(record["data"], **context)
    if kind == "research":
        return render_template("pages/research.html", **home_sections(_site(), preview_direction=record), **context)
    if kind == "join":
        return _join_detail(record, **context)
    abort(404)
