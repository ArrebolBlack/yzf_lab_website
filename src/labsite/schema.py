"""Field definitions and validation shared by the editor and the content store."""

from collections.abc import Callable
from datetime import date
import re
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


class StoreError(ValueError):
    """An actionable error in a content operation."""


class ValidationError(StoreError):
    def __init__(self, message: str, field: str | None = None):
        super().__init__(message)
        self.field = field


FIELDS = {
    "site": (
        "name english_name unit headline intro email address unit_url timezone hero_image "
        "hero_caption featured_directions featured_papers featured_project demo join_intro map_url team_intro "
        "team_photo_url team_photo_caption lead_member footer_address footer_email footer_links funders contact_links contact_photos"
    ).split(),
    "research": "title short_title english_title summary body representative_paper image image_url image_alt order links".split(),
    "people": (
        "name english_name role membership start_year end_year bio image email website "
        "directions destination position directory_note interests education affiliations experience honors programs "
        "portrait_url source_url links mentors contact_note"
    ).split(),
    "publications": (
        "title display_title authors year venue venue_short topic stage summary contribution doi links directions "
        "image image_url image_caption result_image result_caption"
    ).split(),
    "news": "title date category summary body image image_url image_alt image_caption papers links".split(),
    "join": "title audience body materials email url start_date end_date subject advisory interests timing links".split(),
    "work": (
        "title summary body results citation source_url image image_url image_caption topics "
        "links papers figures order date"
    ).split(),
    "courses": "title level term period hours order summary body cover_url links".split(),
    "projects": "title summary body image image_url sample_image sample_caption sample_frames sample_video sample_poster links order".split(),
}
KINDS = tuple(FIELDS)
# Stable identifiers, relationships and factual metadata are shared by both languages.
SHARED_FIELDS = set((
    "english_name english_title timezone year start_year end_year date start_date end_date "
    "order demo advisory stage membership role doi authors mentors directions papers "
    "featured_papers featured_directions featured_project lead_member representative_paper sample_frames"
).split())
LOCALIZED_FIELDS = {
    kind: tuple(field for field in fields if field not in SHARED_FIELDS)
    for kind, fields in FIELDS.items()
}
REQUIRED = {
    "site": ("name", "unit", "headline", "intro", "email", "timezone"),
    "research": ("title", "summary", "body"),
    "people": ("name", "role", "membership"),
    "publications": ("title", "authors", "year", "venue", "stage"),
    "news": ("title", "date"),
    "join": ("title", "audience", "body", "materials"),
    "work": ("title", "summary"),
    "courses": ("title",),
    "projects": ("title", "summary"),
}
LABELS = {
    "name": "名称", "unit": "所属单位", "headline": "研究主张", "intro": "实验室简介",
    "email": "邮箱", "timezone": "实验室时区", "title": "标题", "summary": "摘要或说明",
    "body": "正文说明", "role": "角色", "membership": "成员身份", "authors": "有序作者",
    "year": "发表年份", "venue": "会议、期刊或平台", "stage": "发表阶段", "date": "事件日期",
    "audience": "招募对象", "materials": "申请材料", "start_year": "入组年", "end_year": "离组年",
    "start_date": "开始日期", "end_date": "截止日期", "order": "展示顺序", "hero_caption": "首图图注",
    "unit_url": "单位官网", "website": "个人主页", "map_url": "地图链接", "url": "申请入口",
    "links": "资源链接", "directions": "关联方向", "papers": "关联论文", "image": "配图",
    "hero_image": "首页首图", "demo": "示例标记", "featured_directions": "首页精选方向",
    "featured_papers": "首页代表论文", "doi": "DOI", "english_name": "英文名称",
    "english_title": "英文标题", "address": "地址", "join_intro": "招募总说明", "bio": "简介",
    "destination": "确认去向", "display_title": "成果短标题", "contribution": "贡献说明", "category": "动态类型",
    "image_caption": "配图说明", "subject": "邮件标题",
    "venue_short": "会刊简称", "topic": "研究主题", "topics": "主题标签", "figures": "专题插图",
    "results": "结果", "citation": "引用", "source_url": "原始来源", "image_url": "配图网址",
    "portrait_url": "头像网址", "mentors": "导师", "position": "职务", "interests": "研究兴趣",
    "education": "教育经历", "affiliations": "所属单位", "experience": "工作经历",
    "honors": "荣誉", "programs": "研究项目", "timing": "申请时间", "advisory": "申请指南",
    "level": "授课对象", "term": "学期", "period": "起止时间", "hours": "学时", "cover_url": "封面网址",
    "team_intro": "团队简介", "team_photo_url": "团队照片网址", "team_photo_caption": "团队合照说明",
    "lead_member": "负责人",
    "footer_address": "页脚短地址", "footer_email": "页脚联系邮箱", "footer_links": "页脚链接", "funders": "资助单位",
    "contact_links": "联系链接", "contact_photos": "联系页照片",
    "contact_note": "联系方式说明", "image_alt": "图片替代文本",
    "short_title": "方向短标题", "representative_paper": "方向代表论文",
    "featured_project": "首页数据集", "sample_image": "数据样例图", "sample_caption": "样例图说明",
    "sample_frames": "样例图帧号", "sample_video": "样例视频地址", "sample_poster": "样例视频封面",
    "result_image": "结果配图", "result_caption": "结果图说明",
}
CHOICES = {
    "role": ("负责人", "教师", "研究人员", "博士后", "博士生", "硕士生", "本科生", "其他"),
    "membership": ("current", "alumni", "affiliate"),
    "stage": ("预印本", "已录用", "已发表"),
}
RELATIONS = {
    "directions": "research",
    "papers": "publications",
    "featured_directions": "research",
    "featured_papers": "publications",
    "mentors": "people",
}
MEDIA_PATH = re.compile(
    r"/media/[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}"
    r"|/static/imagery/(?:[\w-]+/)*[\w-]+\.(?:webp|png|jpe?g|gif|avif)"
)
IMAGE_URL_FIELDS = {"portrait_url", "cover_url", "team_photo_url", "image_url"}
VIDEO_PATH = re.compile(r"/static/imagery/(?:[\w-]+/)*[\w-]+\.mp4", re.I)
LINK_FIELDS = {"links", "contact_links", "footer_links"}
DOI_PREFIX = re.compile(r"^(?:doi\s*:\s*)?(?:(?:https?://)?(?:dx\.)?doi\.org/)?", re.I)


def _error(field: str, problem: str) -> ValidationError:
    return ValidationError(f"「{LABELS.get(field, field)}」{problem}", field)


def _text(value, field: str) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise _error(field, "应填写文字。")
    return value.strip()


def normalize_doi(value) -> str:
    return DOI_PREFIX.sub("", _text(value, "doi"), count=1).strip().casefold()


def _url(value, field: str) -> str:
    url = _text(value, field)
    if not url:
        return ""
    try:
        parsed = urlsplit(url)
        has_host = bool(parsed.hostname)
        # Accessing port checks both its syntax and its valid range.
        parsed.port
    except ValueError:
        has_host = False
    if (not has_host or parsed.scheme not in ("http", "https") or "\\" in url
            or any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in url)):
        raise _error(field, "请填写以 https:// 或 http:// 开头的完整网址。")
    return url


def _image_url(value, field: str) -> str:
    text = _text(value, field)
    return text if MEDIA_PATH.fullmatch(text) else _url(text, field)


def safe_image_url(value) -> str:
    """Return a displayable image URL for templates, including incomplete drafts."""
    if not isinstance(value, str):
        return ""
    try:
        return _image_url(value, "image_url")
    except ValidationError:
        return ""


def _video_url(value) -> str:
    url = _text(value, "sample_video")
    if not url or VIDEO_PATH.fullmatch(url):
        return url
    url = _url(url, "sample_video")
    if not urlsplit(url).path.lower().endswith(".mp4"):
        raise _error("sample_video", "请填写 MP4 文件的直接地址。")
    return url


def safe_video_url(value) -> str:
    if not isinstance(value, str):
        return ""
    try:
        return _video_url(value)
    except ValidationError:
        return ""


def _integer(value, field: str) -> int | None:
    if value is None or isinstance(value, str) and not value.strip():
        return None
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise _error(field, "应为整数。")
    raw = str(value).strip()
    if not re.fullmatch(r"[+-]?[0-9]+", raw):
        raise _error(field, "应为整数。")
    try:
        number = int(raw)
    except ValueError:
        raise _error(field, "数值过大。") from None
    if field != "order" and not 1000 <= number <= 9999:
        raise _error(field, "请填写四位年份。")
    return number


def _list_value(value, field: str, publishing: bool) -> list:
    if value is None or value == "":
        return []
    if not isinstance(value, list):
        raise _error(field, "应逐项填写。")
    result = []
    for item in value:
        if field in RELATIONS or field == "topics":
            entry = _text(item, field)
            if entry and entry not in result:
                result.append(entry)
            continue
        if not isinstance(item, dict):
            raise _error(field, "的每一行都应单独填写。")
        if field == "authors":
            name = _text(item.get("name"), field)
            member = _text(item.get("member"), field)
            if publishing and member and not name:
                raise _error(field, "请为每位已关联成员填写论文上的原始署名。")
            if name or member:
                result.append({"name": name, "member": member})
        elif field == "figures":
            url = _image_url(item.get("url"), field)
            caption = _text(item.get("caption"), field)
            if publishing and caption and not url:
                raise _error(field, "请为插图说明选择图片或填写图片网址。")
            if url or caption:
                result.append({"url": url, "caption": caption})
        else:
            label = _text(item.get("label"), field)
            validate_url = _image_url if field == "contact_photos" else _url
            url = validate_url(item.get("url"), field)
            entry = {"label": label, "url": url}
            if field == "funders" and item.get("image"):
                entry["image"] = _image_url(item["image"], field)
            if publishing and any(entry.values()) and not (label and url):
                raise _error(field, "每个资源都需要名称和完整网址。")
            if any(entry.values()):
                result.append(entry)
    return result


def _value(field: str, value, publishing: bool):
    if field == "sample_frames":
        if value is None or value == "":
            return []
        if not isinstance(value, list) or len(value) > 6:
            raise _error(field, "请按从左至右的顺序逐行填写，最多六帧。")
        frames = []
        for item in value:
            raw = str(item).strip()
            if not re.fullmatch(r"[0-9]{1,9}", raw) or int(raw) < 1:
                raise _error(field, "每行应为一至九位正整数。")
            frames.append(int(raw))
        return frames
    if field in RELATIONS or field in LINK_FIELDS or field in ("authors", "topics", "figures", "funders", "contact_photos"):
        return _list_value(value, field, publishing)
    if field in ("year", "start_year", "end_year", "order"):
        return _integer(value, field)
    if field in IMAGE_URL_FIELDS:
        return _image_url(value, field)
    if field == "sample_video":
        return _video_url(value)
    if field in ("unit_url", "map_url", "url", "website", "source_url"):
        return _url(value, field)
    if field in ("demo", "advisory"):
        if not isinstance(value, bool):
            raise _error(field, "请选择是或否。")
        return value
    text = _text(value, field)
    if not text:
        return ""
    if field == "doi":
        doi = normalize_doi(text)
        if publishing and not re.fullmatch(r"10\.[0-9]+(?:\.[0-9]+)*/\S+", doi):
            raise _error(field, "格式示例为 10.1234/example，也可粘贴 DOI 链接。")
        return doi
    if field in ("date", "start_date", "end_date"):
        try:
            if date.fromisoformat(text).isoformat() != text:
                raise ValueError
        except ValueError:
            raise _error(field, "请填写有效日期，格式为 YYYY-MM-DD。") from None
    if field == "timezone":
        try:
            ZoneInfo(text)
        except (ValueError, ZoneInfoNotFoundError):
            raise _error(field, "请填写有效时区，例如 Asia/Shanghai。") from None
    if field in ("email", "footer_email") and not re.fullmatch(r"[^\s@,;<>?#/\\]+@[\w.-]+\.[\w-]+", text):
        raise _error(field, "请填写完整的电子邮件地址。")
    if field in ("image", "hero_image", "sample_image", "sample_poster", "result_image") and not MEDIA_PATH.fullmatch(text):
        raise _error(field, "请选择媒体库或本站随附的图片。")
    if field in CHOICES and text not in CHOICES[field]:
        raise _error(field, "请选择列表内的有效选项。")
    return text


def _translations(kind: str, value, publishing: bool) -> dict:
    if not isinstance(value, dict) or set(value) - {"en"}:
        raise ValidationError("请选择支持的翻译语言。", "i18n")
    if "en" not in value:
        return {}
    if not isinstance(value["en"], dict):
        raise ValidationError("英文内容应逐项填写。", "i18n")
    english = {}
    for key, raw in value["en"].items():
        if key not in LOCALIZED_FIELDS[kind]:
            raise ValidationError(f"此栏目没有独立的英文字段「{key}」。", "i18n")
        try:
            translated = _value(key, raw, publishing)
        except ValidationError as error:
            raise ValidationError(f"英文内容：{error}", "en_" + key) from error
        if translated:
            english[key] = translated
    return {"en": english} if english else {}


def normalize_content(kind: str, data: dict, *, publishing: bool = False) -> dict:
    """Create a detached JSON-compatible payload. Incomplete drafts are allowed."""
    if kind not in KINDS:
        raise ValidationError("请选择有效的内容栏目。")
    if not isinstance(data, dict):
        raise ValidationError("内容应以字段形式提交。")
    result = {}
    for field, value in data.items():
        if field == "i18n":
            translations = _translations(kind, value, publishing)
            if translations:
                result[field] = translations
            continue
        if field not in FIELDS[kind]:
            raise ValidationError(f"此栏目没有字段「{field}」。")
        result[field] = _value(field, value, publishing)
    if not publishing:
        return result
    for field in REQUIRED[kind]:
        if not result.get(field):
            raise _error(field, "为发布必填项。")
    if kind == "news" and not (result.get("body") or result.get("summary")):
        raise _error("body", "请填写动态正文或简讯。")
    if kind == "site":
        if result.get("hero_image") and not result.get("hero_caption"):
            raise _error("hero_caption", "请说明首图中展示的内容。")
        english = result.get("i18n", {}).get("en", {})
        if english.get("hero_image") and not (english.get("hero_caption") or result.get("hero_caption")):
            raise ValidationError("请说明英文首页的首图内容。", "en_hero_caption")
    for field in ("featured_directions", "featured_papers"):
        if len(result.get(field, [])) > 3:
            raise _error(field, "最多可选择三项。")
    for start, end in (("start_year", "end_year"), ("start_date", "end_date")):
        if result.get(start) and result.get(end) and result[end] < result[start]:
            raise _error(end, f"不能早于{LABELS[start]}。")
    return result


def rewrite_references(kind: str, data: dict, handler: Callable[[str, str, str], str]) -> None:
    """Resolve stable references in place, preserving presentation and author order."""
    for field, target in RELATIONS.items():
        if field in data:
            data[field] = [handler(target, slug, field) for slug in data[field]]
    if kind == "site" and data.get("lead_member"):
        data["lead_member"] = handler("people", data["lead_member"], "lead_member")
    if kind == "site" and data.get("featured_project"):
        data["featured_project"] = handler("projects", data["featured_project"], "featured_project")
    if kind == "research" and data.get("representative_paper"):
        data["representative_paper"] = handler("publications", data["representative_paper"], "representative_paper")
    if kind == "publications":
        for author in data.get("authors", []):
            if member := author.get("member"):
                author["member"] = handler("people", member, "authors")
