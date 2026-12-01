"""Check the teaching, application and contact pages with the legacy records."""

import json
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from labsite import create_app, store


class MainContent(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.in_main = False
        self.ids = set()
        self.links = set()
        self.images = set()
        self.words = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "main":
            self.in_main = True
        if self.in_main:
            if "id" in attrs:
                self.ids.add(attrs["id"])
            if tag == "a" and "href" in attrs:
                self.links.add(attrs["href"])
            if tag == "img" and "src" in attrs:
                self.images.add(attrs["src"])

    def handle_endtag(self, tag):
        if tag == "main":
            self.in_main = False

    def handle_data(self, data):
        if self.in_main:
            self.words.append(data)

    @property
    def text(self):
        return " ".join(" ".join(self.words).split())


def fixture(filename):
    return json.loads((ROOT / "content" / "legacy" / filename).read_text(encoding="utf-8"))


class LegacyCommunity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        cls.app = create_app({
            "TESTING": True, "SECRET_KEY": "test-legacy-community",
            "DATABASE": str(Path(directory.name) / "community.sqlite3"),
        })
        cls.courses = fixture("courses.json")
        cls.guides = fixture("opportunities.json")
        cls.contact = fixture("community-site.json")
        with cls.app.app_context():
            store.save_record("site", "lab", {
                "name": "Test Lab", "unit": "PKU", "headline": "Research",
                "intro": "Teaching and research", "timezone": "Asia/Shanghai", **cls.contact,
            }, "publish", expected_revision=0)
            for kind, rows in (("courses", cls.courses), ("join", cls.guides)):
                for row in rows:
                    store.save_record(kind, row["slug"], row["data"], "publish", expected_revision=0)
            store.save_record("courses", "unpublished-course", {"title": "Private draft course"},
                              "draft", expected_revision=0)

    def page(self, path, language):
        response = self.app.test_client().get(path, query_string={"lang": language},
                                              follow_redirects=True)
        self.assertEqual(response.status_code, 200, path)
        self.assertEqual(response.headers.get("Content-Language"), "en" if language == "en" else "zh-CN")
        return MainContent(response.get_data(as_text=True))

    def test_course_bookmarks_and_bilingual_details(self):
        slugs = {"numerical-analysis", "neuroai-from-brain-science-to-brain-inspired-intelligence",
                 "brain-cognition-and-computing", "principles-of-machine-learning"}
        self.assertEqual({course["slug"] for course in self.courses}, slugs)
        for language in ("zh", "en"):
            with self.subTest(language=language):
                page = self.page("/education/", language)
                self.assertTrue(slugs <= page.ids, slugs - page.ids)
                self.assertNotIn("Private draft course", page.text)
                for course in self.courses:
                    data = course["data"] if language == "zh" else course["data"]["i18n"]["en"]
                    for key in ("title", "level", "term", "period", "hours", "summary"):
                        self.assertIn(data[key], page.text)
                    self.assertIn(data["links"][0]["url"], page.links)

    def test_contact_mailboxes_address_map_and_campus_photos(self):
        for language in ("zh", "en"):
            with self.subTest(language=language):
                page = self.page("/contact/", language)
                data = self.contact if language == "zh" else self.contact["i18n"]["en"]
                self.assertIn(data["address"], page.text)
                self.assertIn("mailto:yuzf12@pku.edu.cn", page.links)
                self.assertIn("mailto:hcypkuwork@pku.edu.cn", page.links)
                self.assertIn(self.contact["map_url"], page.links)
                self.assertIn("https://maps.app.goo.gl/ahdfwnCyMBeUpZyx9", page.links)
                self.assertIn("https://github.com/hcypkuwork", page.links)
                for photo in data["contact_photos"]:
                    self.assertIn(photo["url"], page.images)
                    self.assertIn(photo["label"], page.text)

    def test_apply_and_join_preserve_guidance_without_announcing_openings(self):
        bookmarks = {"doctoral-admissions", "postdoctoral-opportunities", "summer-camp",
                     "how-do-you-assess-phd-applications", "what-are-your-current-research-priority-areas",
                     "where-to-check-your-admission-files-and-policy", "when-should-i-submit-my-application",
                     "how-should-i-structure-my-research-statement"}
        for path in ("/apply/", "/join"):
            for language in ("zh", "en"):
                with self.subTest(path=path, language=language):
                    page = self.page(path, language)
                    self.assertTrue(bookmarks <= page.ids, bookmarks - page.ids)
                    self.assertNotIn("正在招募" if language == "zh" else "Open opportunities", page.text)
                    self.assertNotIn("GPA", page.text)
                    for guide in self.guides:
                        data = guide["data"] if language == "zh" else guide["data"]["i18n"]["en"]
                        self.assertIn(data["title"], page.text)
                        detail_url = "/join/" + guide["slug"]
                        self.assertIn(f"{detail_url}?lang={language}", page.links)
                        detail = self.page(detail_url, language)
                        self.assertIn(data["body"], detail.text)
                        self.assertNotIn(data["body"], page.text)
                        self.assertIn("mailto:yuzf12@pku.edu.cn", detail.links)
                        for link in data.get("links", guide["data"].get("links", [])):
                            self.assertIn(link["url"], detail.links)
                        if guide["slug"] == "doctoral-admissions":
                            self.assertIn("GPA", detail.text)
                            for fragment in bookmarks - {g["slug"] for g in self.guides}:
                                self.assertIn(fragment, detail.ids)
                                self.assertIn(f"{detail_url}?lang={language}#{fragment}", page.links)

    def test_saved_draft_is_visible_in_guide_preview_only(self):
        from labsite.views import render_preview
        with self.app.test_request_context("/admin/join/preview-only/preview/content?lang=en"):
            data = {"title": "新申请指南", "body": "保存草稿", "advisory": True,
                    "i18n": {"en": {"title": "Draft guide", "body": "Unpublished guide text"}}}
            record = store.save_record("join", "preview-only", data, "draft", expected_revision=0)
            self.assertIn("Unpublished guide text", render_preview("join", record))
        client = self.app.test_client()
        self.assertEqual(client.get("/join/preview-only").status_code, 404)
        self.assertNotIn("Draft guide", self.page("/join", "en").text)
