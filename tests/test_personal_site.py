"""The lab mount, standalone site and saved faculty bookmarks share the same pages."""

import re
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urljoin

from flask import url_for

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from labsite import create_app


class PersonalSite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        cls.app = create_app({"TESTING": True, "SECRET_KEY": "test-personal",
                              "DATABASE": str(Path(directory.name) / "lab.sqlite3")})

    def test_default_and_backup_have_distinct_layouts_and_footers(self):
        client = self.app.test_client()
        for language, prefix in (("zh", ""), ("en", "en/")):
            with self.app.test_request_context():
                self.assertEqual(url_for("personal.home", language=language), "/zhaofei-yu/" + prefix)
            for page in ("", "publications/", "teaching/", "cv/"):
                with self.subTest(language=language, page=page):
                    main = client.get(f"/zhaofei-yu/{prefix}{page}")
                    self.assertEqual(main.status_code, 200)
                    html = main.get_data(as_text=True)
                    self.assertIn("/deng.css?v=", html)
                    self.assertNotIn("<a ", html.split("<footer>")[1].split("</footer>")[0])
                    backup = f"/zhaofei-yu/zhu/{prefix}{page}"
                    old = client.get(backup).get_data(as_text=True)
                    self.assertIn('class="profile-rail"', old)
                    href = re.search(r'<a href="([^"]+)" data-main-page>', old.split("<footer>")[1])
                    self.assertIsNotNone(href)
                    self.assertEqual(urljoin(backup, href[1]), f"/zhaofei-yu/{prefix}{page}index.html")

    def test_home_links_work_when_lab_is_deployed_under_a_prefix(self):
        response = self.app.test_client().get("/zhaofei-yu/en/", environ_overrides={"SCRIPT_NAME": "/lab"})
        self.assertEqual(response.headers["Content-Language"], "en")
        html = response.get_data(as_text=True)
        base = "/lab/zhaofei-yu/en/"
        destinations = {urljoin(base, href) for href in re.findall(r'<a [^>]*href="([^"]+)"', html)}
        self.assertIn("/lab/?lang=en", destinations)
        self.assertIn("/lab/join?lang=en", destinations)
        self.assertIn("/lab/zhaofei-yu/index.html", destinations)

    def test_home_navigation_opens_all_three_subpages_in_the_current_language(self):
        client = self.app.test_client()
        for prefix in ("", "en/"):
            base = "/zhaofei-yu/" + prefix
            html = client.get(base).get_data(as_text=True)
            nav = re.search(r"<nav\b[^>]*>(.*?)</nav>", html, re.S)[1]
            links = {urljoin(base, href) for href in re.findall(r'href="([^"]+)"', nav)}
            for section in ("publications", "teaching", "cv"):
                with self.subTest(prefix=prefix, section=section):
                    target = f"{base}{section}/index.html"
                    self.assertIn(target, links)
                    self.assertEqual(client.get(target).status_code, 200)

    def test_directory_and_saved_deng_bookmark(self):
        client = self.app.test_client()
        response = client.get("/zhaofei-yu/en/teaching?term=1", follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.request.path, "/zhaofei-yu/en/teaching/")
        self.assertEqual(response.request.args["term"], "1")
        old = "/zhaofei-yu/deng/en/teaching/"
        html = client.get(old).get_data(as_text=True)
        canonical = re.search(r'<link rel="canonical" href="([^"]+)"', html)
        self.assertEqual(urljoin(old, canonical[1]), "/zhaofei-yu/en/teaching/")
        self.assertIn('id="principles-of-machine-learning"', html)
        self.assertEqual(client.get("/zhaofei-yu/unknown/").status_code, 404)

    def test_paper_figure_opens_as_an_image(self):
        with self.app.test_client().get("/zhaofei-yu/assets/research/wisa-retinal-reconstructions.webp") as figure:
            self.assertEqual(figure.mimetype, "image/webp")
            self.assertEqual(figure.status_code, 200)
