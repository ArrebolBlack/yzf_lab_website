"""Visitor journeys and stable links for the original three research highlights."""

import json
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from labsite import create_app, store


class WorkPage(HTMLParser):
    def __init__(self, response):
        super().__init__(convert_charrefs=True)
        self.articles = []
        self.links = []
        self.images = []
        self.ids = set()
        self.current_topics = []
        self.reading_current = False
        self.feed(response.get_data(as_text=True))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "article" and "work-row" in attrs.get("class", "").split():
            self.articles.append(attrs["id"])
        if tag == "a":
            self.links.append(attrs.get("href", ""))
        if tag == "img":
            self.images.append(attrs.get("src", ""))
        self.reading_current = attrs.get("aria-current") == "true" and "work-tag" in attrs.get("class", "").split()

    def handle_data(self, text):
        if self.reading_current:
            self.current_topics.append(text)
            self.reading_current = False


class LegacyWorkTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.app = create_app({
            "TESTING": True, "DATABASE": str(Path(directory.name) / "site.sqlite3"),
            "SECRET_KEY": "work-tests",
        })
        self.client = self.app.test_client()
        self.rows = json.loads((ROOT / "content" / "legacy" / "work.json").read_text(encoding="utf-8"))
        with self.app.app_context():
            store.save_record("people", "researcher", {
                "name": "Researcher", "role": "教师", "membership": "current",
            }, "publish")
            for row in self.rows:
                paper = row["data"]["papers"][0]
                store.save_record("publications", paper, {
                    "title": row["data"]["i18n"]["en"]["title"], "year": 2025,
                    "venue": "Venue", "stage": "已发表",
                    "authors": [{"name": "Researcher", "member": "researcher"}],
                }, "publish")
                store.save_record("work", row["slug"], row["data"], "publish")

    def page(self, path, **query):
        response = self.client.get(path, query_string=query or None)
        self.assertEqual(response.status_code, 200, path)
        return WorkPage(response)

    def test_old_filters_and_keyword_intersection(self):
        order = ["project-1", "project-2", "project-3"]
        self.assertEqual(self.page("/recent-work/").articles, order)
        old_tags = {
            "spiking neural networks": order[:2], "spike camera": order[2:],
            "reinforcement learning": order[1:2], "neuromorphic computing": order[:1],
            "gaussian splatting": order[2:], "batch normalization": order[1:2],
            "3D reconstruction": order[2:],
        }
        for tag, expected in old_tags.items():
            with self.subTest(tag=tag):
                self.assertEqual(self.page("/recent-work/", search=f'"tag: {tag}"').articles, expected)
        page = self.page("/recent-work/", q="care-bn", tag="spiking neural networks", lang="en")
        self.assertEqual(page.articles, ["project-2"])
        path = "/recent-work/" + self.rows[1]["slug"] + "/"
        detail = next(link for link in page.links if urlsplit(link).path == path)
        returned = next(link for link in self.page(detail).links
                        if urlsplit(link).path == "/recent-work/" and "q" in parse_qs(urlsplit(link).query))
        self.assertEqual(parse_qs(urlsplit(returned).query), parse_qs(urlsplit(detail).query))
        empty = self.page("/recent-work/", q="CaRe-BN", tag="spike camera")
        self.assertEqual(empty.articles, [])

    def test_a_shared_chinese_tag_still_matches_a_partially_translated_record(self):
        with self.app.app_context():
            store.save_record("work", "partially-translated", {
                "title": "新工作", "summary": "简讯", "topics": ["主题甲", "主题乙"],
                "i18n": {"en": {"topics": ["Topic B"]}},
            }, "publish")
        page = self.page("/recent-work/", tag="主题甲", lang="en")
        self.assertEqual(page.articles, ["work-partially-translated"])
        self.assertEqual(page.current_topics, ["主题甲"])

    def test_details_preserve_figures_sources_papers_and_section_fragments(self):
        for index, row in enumerate(self.rows):
            data, slug = row["data"], row["slug"]
            path = f"/recent-work/{slug}/"
            for language in ("zh", "en"):
                with self.subTest(slug=slug, language=language):
                    expected = data if language == "zh" else {**data, **data["i18n"]["en"]}
                    response = self.client.get(path, query_string={"lang": language})
                    self.assertEqual(response.status_code, 200)
                    self.assertIn(expected["title"], response.get_data(as_text=True))
                    page = WorkPage(response)
                    figures = [figure["url"] for figure in expected["figures"]]
                    self.assertEqual(len(figures), (3, 3, 4)[index])
                    self.assertTrue(all(url in page.images and url in page.links for url in figures))
                    self.assertTrue(all(link["url"] in page.links for link in expected["links"]))
                    self.assertIn(data["source_url"], page.links)
                    self.assertTrue({"core-method", "representative-results", "section-6"} <= page.ids)
                    internal = [urlsplit(link).path for link in page.links]
                    self.assertIn("/publications/" + data["papers"][0], internal)
                    self.assertIn("/people/researcher", internal)

    def test_visibility_and_optional_order(self):
        row = self.rows[0]
        path = "/recent-work/" + row["slug"] + "/"
        with self.app.app_context():
            changed = {**row["data"], "title": "未公开的专题修改"}
            store.save_record("work", row["slug"], changed, "draft")
            store.save_record("work", "new-work", {
                "title": "独立专题", "summary": "简介", "order": None,
            }, "publish")
            store.save_record("publications", row["data"]["papers"][0], {}, "withdraw")
        self.assertEqual(self.page("/recent-work/").articles[-1], "work-new-work")
        detail = self.client.get(path)
        self.assertNotIn(changed["title"], detail.get_data(as_text=True))
        self.assertNotIn("/publications/" + row["data"]["papers"][0], WorkPage(detail).links)
        with self.app.app_context():
            store.save_record("work", row["slug"], {}, "withdraw")
        self.assertEqual(self.client.get(path).status_code, 404)
        self.assertNotIn("project-1", self.page("/recent-work/").articles)


if __name__ == "__main__":
    unittest.main()
