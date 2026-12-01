"""Build both languages into a self-contained directory for static hosting."""

import json
import posixpath
import shutil
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "dist"
PAGES = {
    "home": {"zh": "首页", "en": "Home"},
    "publications": {"zh": "论文", "en": "Publications"},
    "teaching": {"zh": "教学", "en": "Teaching"},
    "cv": {"zh": "履历", "en": "CV"},
}


def destination(lang, page):
    parts = ([] if lang == "zh" else ["en"]) + ([] if page == "home" else [page])
    return "/".join([*parts, "index.html"])


def read_content(name):
    return json.loads((ROOT / "content" / f"{name}.json").read_text(encoding="utf-8-sig"))


def build():
    environment = Environment(
        loader=FileSystemLoader(ROOT / "src" / "templates"),
        autoescape=select_autoescape(["html"]),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    profile = read_content("profile")
    papers = sorted(read_content("papers"), key=lambda item: item["year"], reverse=True)
    courses = read_content("courses")
    shutil.copytree(ROOT / "public", OUTPUT / "assets", dirs_exist_ok=True)
    for lang in ("zh", "en"):
        for page in PAGES:
            filename = destination(lang, page)
            directory = posixpath.dirname(filename) or "."
            links = {item: posixpath.relpath(destination(lang, item), directory) for item in PAGES}
            alternate = destination("en" if lang == "zh" else "zh", page)
            result = environment.get_template(f"{page}.html").render(
                profile=profile, papers=papers, courses=courses, page=page, lang=lang,
                nav=PAGES, links=links, alternate=posixpath.relpath(alternate, directory),
                assets=posixpath.relpath("assets", directory),
            )
            target = OUTPUT / filename
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(result + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
    print(f"Built the Chinese and English sites in {OUTPUT}")
