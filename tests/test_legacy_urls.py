"""Follow historic bookmarks through the real app and the imported public records."""

import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from labsite import create_app, store
from labsite.bootstrap import seed_legacy


class LegacyBookmarks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        cls.app = create_app({"TESTING": True, "SECRET_KEY": "legacy-link-test",
                              "DATABASE": str(Path(directory.name) / "legacy.sqlite3")})
        with cls.app.app_context():
            seed_legacy()
            cls.slugs = {kind: [record["slug"] for record in store.records(kind, public=True)]
                         for kind in ("people", "projects", "work")}

    def setUp(self):
        self.client = self.app.test_client()

    def assert_arrives(self, source, destination):
        response = self.client.get(source, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.request.path, destination)
        self.assertTrue(all(item.status_code == 308 for item in response.history))
        self.assertLessEqual(len(response.history), 1)
        return response

    def test_every_published_page_and_lab_related_source_alias(self):
        # Directory, extensionless file and index.html are distinct in GitHub Pages.
        addresses = {"/": "/", "/index.html": "/"}
        folders = {
            "/team": "/people", "/papers": "/publications", "/apply": "/join",
            "/news": "/news", "/education": "/education/", "/contact": "/contact/",
            "/projects": "/recent-work/", "/recent-work": "/recent-work/",
            "/home": "/", "/teaching": "/education/", "/publication_types": "/publications",
        }
        files = {
            "/author": "/people", "/recruitment": "/join",
            "/research_highlights": "/publications", "/people": "/people",
            "/publications": "/publications", "/recent-work": "/recent-work/",
        }
        for number in range(1, 7):
            folders[f"/publication-type/{number}"] = "/publications"
        for slug in self.slugs["people"]:
            files[f"/members/{slug}"] = f"/people/{slug}"
        for kind, prefix in (("projects", "/project/"), ("work", "/recent-work/")):
            for slug in self.slugs[kind]:
                folders[prefix + slug] = prefix + slug + "/"
        for stem, target in folders.items():
            addresses.update({stem + suffix: target for suffix in ("", "/", "/index.html")})
        for stem, target in files.items():
            addresses[stem] = addresses[stem + ".html"] = target
        addresses.update({"/research": "/research", "/research.html": "/publications"})

        self.assertEqual(len(addresses), 157)
        for source, target in addresses.items():
            with self.subTest(source=source):
                self.assert_arrives(source, target)

    def test_paper_filter_bookmarks_and_language(self):
        old = "/papers/index.html?search=spike&venue=CVPR&year=2025&topic=Vision&lang=en"
        response = self.assert_arrives(old, "/publications")
        self.assertEqual(response.headers["Content-Language"], "en")
        self.assertEqual(response.request.args.to_dict(), {
            "q": "spike", "year": "2025", "venue": "CVPR", "topic": "Vision", "lang": "en",
        })
        response = self.client.get("/papers?search=previous&q=updated&x=a%2Bb&x=c")
        self.assertEqual(parse_qs(urlsplit(response.location).query),
                         {"q": ["updated"], "x": ["a+b", "c"]})
        response = self.client.get("/team/?lang=zh&name=%E4%BD%99&x=a%2Bb&x=c")
        self.assertEqual(response.location, "/people?lang=zh&name=%E4%BD%99&x=a%2Bb&x=c")

    def test_projects_bookmarks_preserve_the_recent_work_filter(self):
        query = "?lang=en&search=%22tag%3A+spiking%22&x=a%2Bb&x=c"
        for source in ("/projects", "/projects/", "/projects/index.html"):
            with self.subTest(source=source):
                response = self.assert_arrives(source + query, "/recent-work/")
                self.assertEqual(len(response.history), 1)
                self.assertEqual(response.history[0].location, "/recent-work/" + query)
                self.assertEqual(response.headers["Content-Language"], "en")

    def test_other_addresses_keep_their_own_behavior(self):
        for path in ("/no-such-page", "/members/unlisted.html", "/members/zhaofei-yu/",
                     "/team.html", "/publication-type/7/", "/project/missing/index.html",
                     "/cive60008_22/week01/notebooks/"):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 404)
        self.assertEqual(urlsplit(self.client.get("/admin").location).path, "/admin/login")
        self.assertEqual(self.client.post("/team/").status_code, 405)


if __name__ == "__main__":
    unittest.main()
