"""Build both bilingual site designs into one directory for static hosting."""

import json
import posixpath
import shutil
from hashlib import sha256
from itertools import product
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


def destination(lang, page, style=""):
    return posixpath.join(style, "" if lang == "zh" else "en",
                          "" if page == "home" else page, "index.html")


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
    deng_css_version = sha256((ROOT / "public" / "deng.css").read_bytes()).hexdigest()[:12]
    shutil.copytree(ROOT / "public", OUTPUT / "assets", dirs_exist_ok=True)
    for style, lang, page in product(("", "deng"), ("zh", "en"), PAGES):
        filename = destination(lang, page, style)
        directory = posixpath.dirname(filename) or "."
        links = {item: posixpath.relpath(destination(lang, item, style), directory) for item in PAGES}
        alternate = destination("en" if lang == "zh" else "zh", page, style)
        other_style = destination(lang, page, "" if style == "deng" else "deng")
        template = environment.get_template(posixpath.join(style, f"{page}.html"))
        result = template.render(
            profile=profile, papers=papers, courses=courses, page=page, lang=lang,
            nav=PAGES, links=links, alternate=posixpath.relpath(alternate, directory),
            other_style=posixpath.relpath(other_style, directory),
            deng_css_version=deng_css_version,
            assets=posixpath.relpath("assets", directory),
        )
        target = OUTPUT / filename
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(result + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
    print(f"Built both site designs in Chinese and English in {OUTPUT}")
