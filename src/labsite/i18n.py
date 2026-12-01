"""Request language and display-only overlays for public record snapshots."""

from urllib.parse import urlencode

from flask import has_request_context, request

LANGUAGES = {"zh", "en"}
PUBLIC_BLUEPRINTS = {"web", "work", "community", "projects"}


def lang():
    if has_request_context():
        requested = request.args.get("lang")
        if requested in LANGUAGES:
            return requested
        if request.cookies.get("lab_language") == "en":
            return "en"
    return "zh"


def tr(zh, en):
    return en if lang() == "en" else zh


def localized(record, language=None):
    """Never change the editor's data or translate relation IDs/state enums."""
    if record is None or (language or lang()) != "en":
        return record
    data = record.get("source_data", record["data"])
    translation = data.get("i18n", {}).get("en", {})
    overlay = {key: value for key, value in translation.items() if value not in (None, "", [])}
    if record.get("kind") == "people" and data.get("english_name"):
        overlay.setdefault("name", data["english_name"])
    if record.get("kind") == "research" and data.get("english_title"):
        overlay.setdefault("title", data["english_title"])
    if not overlay:
        return record
    return {**record, "source_data": data, "data": {**data, **overlay}}


def switch_language_url(language):
    params = [(k, v) for k, v in request.args.items(multi=True) if k != "lang"]
    params.append(("lang", language if language in LANGUAGES else "zh"))
    return request.path + "?" + urlencode(params)


def init_app(app):
    app.jinja_env.globals.update(tr=tr, switch_language_url=switch_language_url)

    @app.context_processor
    def current_language():
        return {"language": lang()}

    @app.url_defaults
    def propagate_language(endpoint, values):
        if not has_request_context() or endpoint.partition(".")[0] not in PUBLIC_BLUEPRINTS:
            return
        if "lang" not in values and (lang() == "en" or request.args.get("lang") in LANGUAGES):
            values["lang"] = lang()

    @app.after_request
    def language_preference(response):
        if request.endpoint and request.endpoint.partition(".")[0] in PUBLIC_BLUEPRINTS:
            choice = request.args.get("lang")
            if choice in LANGUAGES and request.cookies.get("lab_language") != choice:
                response.set_cookie("lab_language", choice, max_age=365 * 86400,
                                    samesite="Lax", httponly=True)
            response.headers["Content-Language"] = "en" if lang() == "en" else "zh-CN"
            response.vary.add("Cookie")
        return response
