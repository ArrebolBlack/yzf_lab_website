"""Exercise the migrated project addresses through the public and editorial views."""

import json
import sys
import unittest
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from labsite import create_app, store
from labsite.projects import preview


class PageImages(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.in_template = False
        self.images = {}
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        if tag == "template":
            self.in_template = True
        elif tag == "img":
            attrs = dict(attrs)
            self.images[attrs.get("src")] = (attrs.get("alt"), self.in_template)

    def handle_endtag(self, tag):
        if tag == "template":
            self.in_template = False


class LegacyProjectsTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.app = create_app({"TESTING": True, "SECRET_KEY": "test-projects",
                               "DATABASE": str(Path(directory.name) / "projects.sqlite3"),
                               "LEGACY_MEDIA_DIR": Path(directory.name) / "legacy-media"})
        self.client = self.app.test_client()
        self.projects = json.loads((ROOT / "content/legacy/projects.json").read_text("utf-8"))
        with self.app.app_context():
            for row in self.projects:
                store.save_record("projects", row["slug"], row["data"], "publish", 0)

    def test_original_addresses_figures_and_translations(self):
        self.assertEqual(len(self.projects), 10)
        index = self.client.get("/datasets/").get_data(as_text=True)
        self.assertIn('href="/recent-work/"', index)
        originals = set()
        for row in self.projects:
            path = "/project/" + row["slug"] + "/"
            self.assertIn('href="' + path + '"', index)
            for lang in ("zh", "en"):
                with self.subTest(slug=row["slug"], lang=lang):
                    response = self.client.get(path, query_string={"lang": lang})
                    self.assertEqual(response.status_code, 200)
                    source = response.get_data(as_text=True)
                    images = PageImages(source).images
                    data = row["data"] if lang == "zh" else row["data"]["i18n"]["en"]
                    self.assertIn(escape(data["summary"], quote=False), source)
                    for link in data["links"]:
                        self.assertIn('href="' + escape(link["url"]) + '"', source)
                        if "/images/dataset_image/" in link["url"]:
                            originals.add(link["url"])
                            self.assertIn(link["url"], images)
                            caption, deferred = images[link["url"]]
                            self.assertEqual(caption, link["label"])
                            if link["url"].endswith(".gif"):
                                self.assertTrue(deferred, link["url"])
        self.assertEqual(len(originals), 57)

    def test_dataset_discovery_and_legacy_redirects(self):
        for path in ("/projects/", "/projects", "/projects/index.html"):
            with self.subTest(path=path):
                response = self.client.get(path + "?lang=en")
                self.assertEqual(response.status_code, 308)
                self.assertEqual(response.location, "/recent-work/?lang=en")
        work = self.client.get("/recent-work/?lang=en").get_data(as_text=True)
        main = work.split("<main", 1)[1].split("</main>", 1)[0]
        self.assertIn('href="/datasets/?lang=en"', main)
        sitemap = self.client.get("/sitemap.xml").get_data(as_text=True)
        self.assertIn("/datasets/</loc>", sitemap)
        self.assertNotIn("/projects/</loc>", sitemap)

    def test_private_revision_and_withdrawal(self):
        row = self.projects[0]
        slug, data = row["slug"], row["data"]
        path = "/project/" + slug + "/"
        updated = {**data, "title": "Unpublished dataset correction"}
        with self.app.app_context():
            store.save_record("projects", slug, updated, "draft", 1)
            draft = store.get_record("projects", slug)
        with self.app.test_request_context("/admin/projects/preview/content"):
            self.assertIn(updated["title"], preview(draft))
        self.assertNotIn(updated["title"], self.client.get(path).get_data(as_text=True))
        with self.app.app_context():
            store.save_record("projects", slug, updated, "withdraw", 2)
        self.assertEqual(self.client.get(path).status_code, 404)
        self.assertNotIn('href="' + path + '"', self.client.get("/datasets/").get_data(as_text=True))
