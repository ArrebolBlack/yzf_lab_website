"""Browser-based editing, publication and recovery for lab operators."""
from datetime import datetime
from difflib import SequenceMatcher
from itertools import zip_longest
from secrets import token_hex
from urllib.parse import quote

from flask import (
    Blueprint, abort, flash, jsonify, redirect, render_template,
    request, session, url_for,
)

from . import store
from .i18n import localized
from .schema import LOCALIZED_FIELDS, normalize_doi


bp = Blueprint("admin", __name__, url_prefix="/admin")
KINDS = {
    "people": "成员", "publications": "论文", "news": "动态",
    "work": "近期工作", "research": "研究方向", "courses": "课程", "projects": "项目",
    "join": "加入与联系", "site": "站点设置",
}
STATUSES = {"draft": "草稿", "published": "已发布", "withdrawn": "已撤回", "trash": "回收站"}
ACTIONS = {
    "draft": "保存草稿", "publish": "发布", "withdraw": "撤回", "trash": "移入回收站",
    "restore": "恢复为草稿", "version": "恢复历史版本",
}
MESSAGES = {
    "draft": "已保存草稿。", "publish": "已发布，可打开公开页面核对。",
    "withdraw": "已撤回，访客已无法从公开页面访问这条记录。",
    "trash": "已移入回收站，可在这里恢复。", "restore": "已恢复为草稿，核对后可重新发布。",
    "version": "已将所选版本恢复为新草稿。",
}


def field(key, label, type="text", **settings):
    return {"key": key, "label": label, "type": type, **settings}


def options(values):
    return [(value, value) for value in values]


GROUPS = {
    "people": [
        ("公开身份", [
            field("name", "公开显示名", required=True),
            field("english_name", "英文名"),
            field("role", "角色或培养阶段", "select", required=True, options=options(
                ["负责人", "教师", "研究人员", "博士后", "博士生", "硕士生", "本科生", "其他"])),
            field("membership", "在组状态", "select", required=True,
                  options=[("current", "在组"), ("alumni", "校友"), ("affiliate", "关联教师")]),
            field("position", "职务或培养阶段"), field("affiliations", "所属机构", "textarea"),
            field("directory_note", "成员名录简介", "textarea", rows=2, wide=True,
                  help="用一到两行写所属机构与身份，可注明有记录的入学年份或毕业去向。"),
        ]),
        ("履历与联系方式", [
            field("start_year", "入组年", "year"), field("end_year", "离组年", "year"),
            field("destination", "经本人确认的去向", wide=True),
            field("directions", "研究方向", "multiple", kind="research", wide=True),
            field("bio", "个人简介", "textarea", wide=True),
            field("interests", "研究兴趣", "textarea"), field("education", "教育经历", "textarea"),
            field("experience", "工作经历", "textarea"), field("honors", "荣誉与奖励", "textarea"),
            field("programs", "研究项目", "textarea", wide=True),
            field("mentors", "导师", "multiple", kind="people", wide=True),
            field("image", "头像", "media"), field("portrait_url", "头像网址", "image_address"),
            field("email", "公开邮箱", "email"), field("website", "学术主页", "url"),
            field("contact_note", "联系方式说明", "textarea", wide=True),
            field("source_url", "资料出处", "url"), field("links", "个人资源", "links"),
        ]),
    ],
    "publications": [
        ("书目信息", [
            field("title", "论文原题", required=True, wide=True),
            field("stage", "发表阶段", "select", required=True, options=options(["预印本", "已录用", "已发表"])),
            field("year", "年份", "year", required=True),
            field("venue", "会议、期刊或预印本平台", required=True, wide=True,
                  help="在会刊末尾用括号标注已确认的 Oral、Spotlight、Highlight、Best Paper、Best Student Paper 或 Honorable Mention，例如 (Best Paper)。"),
            field("venue_short", "会刊简称"), field("topic", "研究主题"),
            field("authors", "作者（按原文顺序）", "authors", required=True, wide=True,
                  help="逐行填写原始署名。站内成员可选择关联，外部作者只需填写署名。"),
        ]),
        ("资源与研究方向", [
            field("doi", "DOI", wide=True, help="可填写 10. 开头的标识或完整 DOI 链接。"),
            field("links", "论文资源", "links", wide=True,
                  help="为每项资源填写名称和网址，如原文、代码、项目或数据。"),
            field("directions", "研究方向", "multiple", kind="research", wide=True),
            field("summary", "研究简述", "textarea", wide=True,
                  help="根据论文原文，用几句话介绍研究问题、方法和验证结果。"),
            field("display_title", "成果短标题", help="首页成果卡优先使用此标题，留空时显示论文原题。"),
            field("contribution", "一句话贡献", "textarea", wide=True, help="首页代表论文使用这段文字。"),
            field("image", "成果配图", "media", wide=True),
            field("image_url", "成果配图网址", "image_address", wide=True),
            field("image_caption", "配图说明、署名与许可", "textarea", wide=True),
            field("result_image", "结果配图", "media", wide=True),
            field("result_caption", "结果图说明", "textarea", wide=True,
                  help="写明对比对象、实验条件以及原论文的图表出处。英文图和图注可在英文内容中填写。"),
        ]),
    ],
    "news": [
        ("动态内容", [
            field("title", "标题", required=True, wide=True),
            field("date", "事件日期", "date", required=True), field("category", "类型", help="例如“团队活动”或“论文发表”。"),
            field("body", "正文或简讯", "textarea", wide=True, help="正文与摘要至少填写一项。"),
        ]),
        ("列表展示与关联", [
            field("summary", "摘要", "textarea", wide=True), field("image", "配图", "media", wide=True),
            field("image_url", "配图网址", "image_address", wide=True),
            field("image_caption", "图注", wide=True), field("papers", "关联论文", "multiple", kind="publications", wide=True),
            field("image_alt", "配图替代文本", wide=True),
            field("links", "动态相关链接", "links"),
        ]),
    ],
    "research": [
        ("方向介绍", [
            field("title", "方向名称", required=True), field("english_title", "英文名称"),
            field("short_title", "方向简称", help="用于首页方向卡，可留空以显示完整名称。"),
            field("summary", "研究问题", "textarea", required=True, wide=True),
            field("body", "研究说明", "textarea", required=True, wide=True),
        ]),
        ("展示与资源", [
            field("order", "展示顺序", "number", help="数值小的方向排在前面。"),
            field("representative_paper", "该方向的代表论文", "reference", kind="publications", wide=True,
                  help="先在论文的“资源与研究方向”中勾选这个方向。访客可看到已公开且仍属于本方向的所选论文。"),
            field("image", "配图", "media", wide=True), field("links", "相关项目", "links", wide=True),
            field("image_url", "配图网址", "image_address", wide=True),
            field("image_alt", "配图替代文本", wide=True),
        ]),
    ],
    "work": [
        ("近期工作", [
            field("title", "标题", required=True, wide=True),
            field("summary", "简介", "textarea", required=True, wide=True), field("topics", "主题（每行一项）", "lines"),
            field("body", "工作介绍", "textarea", wide=True), field("results", "研究结果", "textarea", wide=True),
            field("citation", "文献引用", "textarea", wide=True),
            field("date", "日期", "date"), field("order", "展示顺序", "number"),
        ]),
        ("图片与资源", [
            field("image", "封面图", "media"), field("image_url", "封面图网址", "image_address"),
            field("image_caption", "封面图说明", wide=True), field("figures", "正文插图", "figures"),
            field("papers", "关联论文", "multiple", kind="publications"), field("links", "资源链接", "links"),
            field("source_url", "资料出处", "url", wide=True),
        ]),
    ],
    "courses": [
        ("课程信息", [
            field("title", "课程名称", required=True, wide=True), field("level", "培养层次"),
            field("term", "开课学期"), field("period", "起止时间"), field("hours", "学时"),
            field("summary", "课程简介", "textarea", wide=True),
            field("body", "课程内容", "textarea", wide=True),
            field("cover_url", "封面图网址", "image_address"), field("order", "展示顺序", "number"),
            field("links", "课程资源与大纲", "links"),
        ]),
    ],
    "projects": [
        ("项目信息", [
            field("title", "项目名称", required=True, wide=True),
            field("summary", "项目简介", "textarea", required=True, wide=True),
            field("body", "项目介绍", "textarea", wide=True), field("order", "展示顺序", "number"),
            field("image", "项目配图", "media"), field("image_url", "项目配图网址", "image_address"),
            field("sample_image", "数据样例图", "media"),
            field("sample_video", "样例视频地址", wide=True,
                  help="可选。填写 MP4 文件的完整网址，或随网站发布的视频路径（/static/imagery/…）。"),
            field("sample_poster", "样例视频封面", "media", help="请选择这段视频的静帧，在开始播放前显示。"),
            field("sample_frames", "样例图帧号", "lines", rows=3,
                  help="等宽横排的重建帧可从左到右逐行填写原帧号，最多六帧。中英文共用帧号，普通配图留空。"),
            field("sample_caption", "样例图说明", "textarea", wide=True,
                  help="写明图中展示的样本及其含义。原始数据或论文链接填在项目资源中。"),
            field("links", "项目资源", "links"),
        ]),
    ],
    "join": [
        ("招募信息", [
            field("title", "招募标题", required=True, wide=True), field("audience", "招募对象", required=True, wide=True),
            field("body", "方向与要求", "textarea", required=True, wide=True),
            field("materials", "所需材料", "textarea", required=True, wide=True),
            field("advisory", "长期申请指南", "checkbox", help="指南持续展示，当前名额另行确认。"),
            field("interests", "研究兴趣", "textarea", wide=True), field("timing", "申请时机", "textarea", wide=True),
            field("links", "申请资源", "links"),
        ]),
        ("投递与有效期", [
            field("email", "投递邮箱", "email", help="投递邮箱及正式入口留空时，使用站点设置里的公开邮箱。"),
            field("url", "正式申请入口", "url"), field("subject", "建议邮件标题", wide=True),
            field("start_date", "开始日期", "date"), field("end_date", "截止日期", "date"),
        ]),
    ],
    "site": [
        ("实验室信息", [
            field("name", "实验室名称", required=True), field("english_name", "英文名称"),
            field("unit", "所属单位", required=True), field("unit_url", "单位官网", "url"),
            field("headline", "研究主张", "textarea", required=True, wide=True, help="用简短的话说明研究主题。北大校园首图在实验室名称下显示这行文字。"),
            field("intro", "实验室简介", "textarea", required=True, wide=True),
            field("hero_image", "首页首屏图", "media", wide=True), field("hero_caption", "首屏图说明", wide=True),
            field("team_intro", "团队介绍", "textarea", wide=True), field("team_photo_url", "团队合照网址", "image_address"),
            field("team_photo_caption", "团队合照说明", wide=True),
            field("lead_member", "实验室负责人", "reference", kind="people"),
        ]),
        ("首页精选", [
            field("featured_directions", "精选研究方向", "ordered", kind="research", wide=True, max=3,
                  help="按此顺序展示首页方向卡，每张卡的代表论文在对应研究方向中选择。"),
            field("featured_papers", "代表论文", "ordered", kind="publications", wide=True, max=3,
                  help="最多选择三篇有贡献说明的已发布论文。“代表成果”先展示方向代表作，再依次展示这里选择的论文，同一篇只列一次。"),
            field("featured_project", "首页数据集", "reference", kind="projects", wide=True,
                  help="选用已发布的项目。样例图和图注在项目中维护。留空可取消展示。"),
        ]),
        ("招募与联系", [
            field("join_intro", "招募总说明", "textarea", wide=True), field("email", "公开联系邮箱", "email", required=True),
            field("timezone", "实验室时区", required=True, help="例如 Asia/Shanghai。"),
            field("address", "公开地址", wide=True), field("map_url", "地图链接", "url", wide=True),
            field("contact_links", "联系与社交链接", "links"), field("contact_photos", "联系页图片", "links"),
            field("footer_email", "页脚邮箱", "email"), field("footer_links", "页脚链接", "links"),
            field("funders", "资助机构", "funders"),
            field("demo", "标记为演示站点", "checkbox", help="使用示例资料时保留此标记。"),
        ]),
    ],
}


def record_title(row):
    data = row.get("data", {})
    return data.get("name") or data.get("title") or "未命名" + KINDS[row["kind"]]


def display_time(value):
    if not value:
        return "—"
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).astimezone().strftime("%Y-%m-%d %H:%M")
    except ValueError:
        return str(value)


@bp.app_context_processor
def admin_context():
    if not request.path.startswith("/admin/"):
        return {}
    return dict(kinds=KINDS, statuses=STATUSES, record_title=record_title, display_time=display_time, actions=ACTIONS)


def ensure_kind(kind):
    if kind not in KINDS:
        abort(404)


def read_record(kind, slug):
    ensure_kind(kind)
    record = store.get_record(kind, slug)
    if record is None:
        abort(404)
    return record


def searchable(value):
    if isinstance(value, dict):
        return " ".join(searchable(part) for part in value.values())
    if isinstance(value, (list, tuple)):
        return " ".join(searchable(part) for part in value)
    return str(value or "")


@bp.route("", strict_slashes=False)
def index():
    return redirect(url_for("admin.listing", kind="people"))


@bp.route("/<kind>/")
def listing(kind):
    ensure_kind(kind)
    q = request.args.get("q", "").strip()
    status = request.args.get("status", "")
    if status not in STATUSES:
        status = ""
    rows = [row for row in store.records(kind) if (
        row["status"] == status if status else row["status"] != "trash"
    )]
    term = q.casefold()
    doi = normalize_doi(q) if q and kind == "publications" else ""
    direction_names = {}
    if q and kind == "people":
        direction_names = {row["slug"]: record_title(row) for row in store.records("research")}
    items = []
    for row in rows:
        data = row["data"]
        titles = " ".join(direction_names.get(key, "") for key in data.get("directions", []))
        haystack = " ".join((row["slug"], searchable(data), titles)).casefold()
        if not term or term in haystack or doi and doi == data.get("doi"):
            items.append(row)
    items.sort(key=lambda row: row.get("updated_at", ""), reverse=True)
    return render_template("admin/list.html", kind=kind, items=items, total=len(rows), q=q, status=status)


def media_items():
    from .media import media_choices

    return media_choices()


@bp.get("/media-options")
def media_options():
    return jsonify(items=media_items())


def public_path(kind, slug):
    if kind == "site":
        return "/"
    if kind == "research":
        return "/#area-" + quote(slug)
    if kind == "courses":
        return "/education/#" + quote(slug)
    if kind == "projects":
        return "/project/" + quote(slug) + "/"
    if kind == "work":
        return "/recent-work/" + quote(slug) + "/"
    return "/" + kind + "/" + quote(slug)


ROW_COLUMNS = {
    "authors": ("name", "member"),
    "links": ("label", "url"),
    "figures": ("url", "caption"),
    "funders": ("label", "url", "image"),
}


def prepare_field(spec, prefix=""):
    key = spec["key"]
    item = dict(spec, name=prefix + key)
    if prefix:
        item.pop("required", None)
        if item["type"] == "select":
            item["type"] = "text"
    if columns := ROW_COLUMNS.get(spec["type"]):
        stem = {"authors": "author", "links": "link", "figures": "figure"}.get(key, key)
        item["row_names"] = {column: prefix + stem + "_" + column for column in columns}
    return item


def field_groups(kind):
    groups = [
        (label, [prepare_field(spec) for spec in fields]) for label, fields in GROUPS[kind]
    ]
    english = [
        prepare_field(spec, "en_") for _, fields in GROUPS[kind] for spec in fields
        if spec["key"] in LOCALIZED_FIELDS[kind]
    ]
    return groups, english


def form_values(fields, current, *, translated=False):
    form = request.form
    data = dict(current)
    present = set(form.getlist("_present"))
    for spec in fields:
        key, name, mode = spec["key"], spec["name"], spec["type"]
        columns = spec.get("row_names", {})
        if name not in present and name not in form and not any(col in form for col in columns.values()):
            continue
        if columns:
            submitted = (form.getlist(column) for column in columns.values())
            value = []
            for cells in zip_longest(*submitted, fillvalue=""):
                row = dict(zip(columns, (cell.strip() for cell in cells)))
                if any(row.values()):
                    value.append(row)
        elif mode in {"ordered", "multiple"}:
            value = [item.strip() for item in form.getlist(name) if item.strip()]
            if mode == "multiple":
                # Checkboxes arrive in display order, even when the editor left them alone.
                checked = set(value)
                kept = [item for item in current.get(key, []) if item in checked]
                value = list(dict.fromkeys([*kept, *value]))
        elif mode == "lines":
            value = [line.strip() for line in form.get(name, "").splitlines() if line.strip()]
        elif mode == "checkbox":
            value = bool(form.get(name))
        else:
            value = form.get(name, "").strip()
            if mode == "textarea":
                # Browsers send CRLF from textareas. Keep an unchanged stored paragraph byte for byte.
                value = value.replace("\r\n", "\n").replace("\r", "\n")
                previous = current.get(key)
                if isinstance(previous, str) and previous.replace("\r\n", "\n").replace("\r", "\n") == value:
                    value = previous
        if translated and not value:
            data.pop(key, None)
        elif key in data or value:
            data[key] = value
    return data


def collect_form(groups, english_fields, current):
    data = form_values((spec for _, fields in groups for spec in fields), current)
    translations = dict(current.get("i18n", {}))
    english = form_values(english_fields, translations.get("en", {}), translated=True)
    if english:
        translations["en"] = english
    else:
        translations.pop("en", None)
    if translations:
        data["i18n"] = translations
    else:
        data.pop("i18n", None)
    return data


def direction_paper_choices(slug):
    # A pending edit to a public paper must not change what the selector promises to visitors.
    rows = store.records("publications", public=True)
    rows.extend(row for row in store.records("publications") if row["status"] == "draft")
    return sorted((row for row in rows if slug in row["data"].get("directions", [])),
                  key=lambda row: record_title(row).casefold())


def choices_for(kind, slug):
    related = {f["kind"] for _, group in GROUPS[kind] for f in group if "kind" in f}
    if kind == "publications":
        related.add("people")
    choices = {}
    for target in related:
        choices[target] = []
        rows = (direction_paper_choices(slug) if kind == "research" and target == "publications"
                else store.records(target, public=kind in {"site", "news"}))
        for row in rows:
            if row["status"] == "trash":
                continue
            label = record_title(row)
            if target == "people":
                label += " · " + str(row["data"].get("role") or "成员") + " · " + row["slug"]
            if row["status"] != "published":
                label += "（" + STATUSES[row["status"]] + "）"
            choices[target].append({"value": row["slug"], "label": label})
    return choices


def matching_titles(record, kind, data):
    if kind != "publications" or not data.get("title") or data.get("doi"):
        return []
    title = " ".join(data["title"].casefold().split())
    matches = []
    for row in store.records(kind):
        if (record and row["slug"] == record["slug"]) or row["status"] == "trash":
            continue
        other = " ".join(row["data"].get("title", "").casefold().split())
        if other and SequenceMatcher(None, title, other).ratio() >= 0.88:
            matches.append(row)
    return matches[:5]


def public_locations(kind, record):
    from .views import home_sections

    if not record or record["status"] != "published":
        return []
    slug = record["slug"]
    public = store.get_record(kind, slug, public=True)
    if public is None:
        return []
    data = public["data"]
    links = [(KINDS[kind], public_path(kind, slug))]
    if kind in {"people", "news", "publications"}:
        links.append((KINDS[kind] + "列表", "/" + kind))
    if kind == "projects":
        links.append(("数据集列表", url_for("projects.index")))
        site = store.get_record("site", "lab", public=True)
        if site and site["data"].get("featured_project") == slug:
            links.append(("首页", "/"))
    if kind == "work":
        links.append(("近期工作列表", "/recent-work/"))
    if kind == "courses":
        links.append(("课程列表", "/education/"))
    if kind in {"people", "publications"}:
        for key in data.get("directions", []):
            direction = store.get_record("research", key, public=True)
            if direction:
                links.append((record_title(direction), public_path("research", key)))
    if kind == "publications":
        for key in dict.fromkeys(a.get("member") for a in data.get("authors", [])):
            person = store.get_record("people", key, public=True) if key else None
            if person:
                links.append((record_title(person), public_path("people", key)))
        for target in ("news", "work"):
            for item in store.records(target, public=True):
                if slug in item["data"].get("papers", []):
                    links.append((record_title(item), public_path(target, item["slug"])))
    elif kind == "people":
        cited = False
        for item in store.records("publications", public=True):
            if any(a.get("member") == slug for a in item["data"].get("authors", [])):
                links.append((record_title(item), public_path("publications", item["slug"])))
                cited = True
        if cited:
            links.append(("论文列表", "/publications"))
        for person in store.records("people", public=True):
            if slug in person["data"].get("mentors", []):
                links.append((record_title(person), public_path("people", person["slug"])))
        site = store.get_record("site", "lab", public=True)
        if site and site["data"].get("lead_member") == slug:
            links.append(("首页", "/"))
    elif kind == "research":
        for target in ("publications", "people"):
            for item in store.records(target, public=True):
                if slug in item["data"].get("directions", []):
                    links.append((record_title(item), public_path(target, item["slug"])))
    if kind in {"research", "publications", "news", "work"}:
        site = store.get_record("site", "lab", public=True)
        home = home_sections(site["data"] if site else {})
        paired_papers = [item["paper"] for item in home["direction_highlights"] if item["paper"]]
        papers = home["papers"] if home["papers_featured"] else []
        if not papers and not paired_papers:
            papers = home["recent_papers"] or home["papers"]
        shown = {"publications": list(papers) + list(home["direction_papers"].values()) + paired_papers,
                 "research": home["directions"], "news": home["news"], "work": home["recent_work"]}
        if any(item["slug"] == slug for item in shown[kind]):
            links.append(("首页", "/"))
    return links


def editor(kind, slug, record, *, missing=False):
    data = record["data"].copy() if record else {}
    if kind == "site" and not record:
        data["timezone"] = "Asia/Shanghai"
    form_slug = slug
    errors, duplicate, conflict, error_message = {}, None, False, ""
    revision = record["revision"] if record else 0
    status_code = 200
    groups, english_fields = field_groups(kind)
    if request.method == "POST":
        action = request.form.get("action", "draft")
        if action not in {"draft", "preview", "publish"}:
            abort(400)
        data = collect_form(groups, english_fields, data)
        form_slug = request.form.get("slug", slug).strip() or slug
        if kind == "site":
            form_slug = "lab"
        expected = request.form.get("revision", type=int)
        try:
            if missing:
                raise store.ConflictError("记录地址已变更，请到栏目列表核对最新记录。")
            if expected is None:
                raise store.ConflictError("无法核对版本，请打开最新记录后重试。")
            if not record and expected != 0:
                raise store.ConflictError("新建时的版本已失效，请核对栏目列表。")
            saved = dict(data)
            if record and form_slug != slug:
                saved["slug"] = form_slug
            result = store.save_record(
                kind, slug if record else form_slug, saved, "draft" if action == "preview" else action,
                expected_revision=expected, actor=session["user"],
            )
        except ValueError as exc:
            error_message = str(exc)
            if getattr(exc, "field", None):
                errors[exc.field] = error_message
            if isinstance(exc, store.DuplicateDOIError):
                duplicate = exc.slug
            record = store.get_record(kind, slug) if record else None
            current_revision = record["revision"] if record else 0
            conflict = isinstance(exc, store.ConflictError) or (expected is not None and expected != current_revision)
            status_code = 409 if conflict or duplicate else 422
            # A second submit acknowledges the displayed current revision after a conflict.
            revision = current_revision if conflict else expected
        else:
            if action == "preview":
                return redirect(url_for("admin.preview", kind=kind, slug=result["slug"]), code=303)
            flash(MESSAGES[action], "success")
            return redirect(url_for("admin.edit", kind=kind, slug=result["slug"]), code=303)
    return render_template(
        "admin/edit.html", kind=kind, groups=groups, english_fields=english_fields,
        record=record, data=data, slug=form_slug, revision=revision,
        field_errors=errors, error_message=error_message, duplicate=duplicate, conflict=conflict,
        choices=choices_for(kind, record["slug"] if record else form_slug),
        media_items=media_items(), locations=public_locations(kind, record),
        similar=matching_titles(record, kind, data),
        history=store.versions(kind, record["slug"]) if record else [],
    ), status_code


@bp.route("/<kind>/new", methods=["GET", "POST"])
def new(kind):
    ensure_kind(kind)
    if kind == "site":
        return redirect(url_for("admin.edit", kind=kind, slug="lab"), code=307)
    slug = request.form.get("initial_slug") or (kind + "-" + token_hex(5))
    return editor(kind, slug, None)


@bp.route("/<kind>/<slug>/edit", methods=["GET", "POST"])
def edit(kind, slug):
    ensure_kind(kind)
    record = store.get_record(kind, slug)
    missing = record is None and (kind, slug) != ("site", "lab")
    if missing and request.method != "POST":
        abort(404)
    return editor(kind, slug, record, missing=missing)


@bp.get("/<kind>/<slug>/preview")
def preview(kind, slug):
    record = read_record(kind, slug)
    lang = "en" if request.args.get("lang") == "en" else "zh"
    highlight = published_paper = None
    if kind == "research":
        from .views import direction_highlight

        direction = localized(record, lang)
        if choice := record["data"].get("representative_paper"):
            published_paper = localized(store.get_record("publications", choice, public=True), lang)
        lookup = {published_paper["slug"]: published_paper} if published_paper else {}
        highlight = direction_highlight(direction, lookup)
    sample = localized(record, lang)["data"] if kind == "projects" else None
    return render_template("admin/preview.html", kind=kind, record=record, preview_lang=lang, sample=sample,
                           direction_highlight=highlight, paper_is_public=bool(published_paper))


@bp.get("/<kind>/<slug>/preview/content")
def preview_content(kind, slug):
    record = read_record(kind, slug)
    if kind == "work":
        from .work import render_preview
    elif kind == "courses":
        from .community import render_preview
    elif kind == "projects":
        from .projects import preview as render_preview
    else:
        from .views import render_preview
        return render_preview(kind, record)
    return render_preview(record)


@bp.post("/<kind>/<slug>/action")
def change_state(kind, slug):
    record = read_record(kind, slug)
    action = request.form.get("action")
    if action not in {"publish", "withdraw", "trash", "restore", "version"}:
        abort(400)
    expected = request.form.get("revision", type=int)
    data = record["data"] if action == "publish" else {}
    if action == "version":
        data = {"version_id": request.form.get("version_id", type=int)}
    try:
        if expected is None:
            raise store.ConflictError("无法核对版本，请从最新编辑页重试。")
        if action == "publish" and record["revision"] != expected:
            # Submit the snapshot actually previewed, including on a double click.
            previous = next((v for v in store.versions(kind, slug) if v["revision"] == expected), None)
            if previous is None:
                raise store.ConflictError("预览版本已变更，请核对最新记录后重新预览。")
            data = previous["data"]
        store.save_record(kind, slug, data, action, expected_revision=expected, actor=session["user"])
    except ValueError as exc:
        flash(str(exc), "error")
    else:
        flash(MESSAGES[action], "success")
    return redirect(url_for("admin.edit", kind=kind, slug=slug), code=303)
