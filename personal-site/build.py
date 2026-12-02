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


def render_pages(mounted=False):
    """Yield each page's output path and HTML, including the former /deng/ URLs."""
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
    section_script_version = sha256((ROOT / "public" / "language.js").read_bytes()).hexdigest()[:12]
    for prefix, lang, page in product(("", "zhu", "deng"), ("zh", "en"), PAGES):
        # An old /deng/ bookmark also renders the main page if scripts are disabled.
        site_prefix = "zhu" if prefix == "zhu" else ""
        filename = destination(lang, page, prefix)
        directory = posixpath.dirname(filename) or "."
        links = {item: posixpath.relpath(destination(lang, item, site_prefix), directory) for item in PAGES}
        alternate = destination("en" if lang == "zh" else "zh", page, site_prefix)
        main_file = destination(lang, page)
        main_directory = posixpath.dirname(main_file) or "."
        template = environment.get_template(f"{page}.html" if site_prefix else f"deng/{page}.html")
        page_profile = profile
        if mounted:
            lab_root = posixpath.relpath("/", posixpath.join("/zhaofei-yu", directory))
            page_profile = dict(profile, lab_url=f"{lab_root}/?lang={lang}",
                                applications_url=f"{lab_root}/join?lang={lang}")
        result = template.render(
            profile=page_profile, papers=papers, courses=courses, page=page, lang=lang,
            nav=PAGES, links=links, alternate=posixpath.relpath(alternate, directory),
            main_page=posixpath.relpath(main_file, directory),
            moved_to=posixpath.relpath(main_directory, directory) + "/" if prefix == "deng" else None,
            deng_css_version=deng_css_version,
            section_script_version=section_script_version,
            assets=posixpath.relpath("assets", directory),
        )
        yield filename, result + "\n"


def build(output=OUTPUT, mounted=False):
    output = Path(output)
    shutil.copytree(ROOT / "public", output / "assets", dirs_exist_ok=True)
    for filename, html in render_pages(mounted=mounted):
        target = output / filename
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    build()
    print(f"Built both site designs in Chinese and English in {OUTPUT}")
