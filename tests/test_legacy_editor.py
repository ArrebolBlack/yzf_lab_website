"""Editorial coverage for migrated material, its translations and its history."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from labsite import create_app, store
from labsite.auth import set_account
from labsite.maintenance import backup, restore
from labsite.schema import ValidationError, normalize_content


class LegacyEditorTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.database = self.directory / "editor.sqlite3"
        self.app = create_app({
            "TESTING": True, "DATABASE": str(self.database), "SECRET_KEY": "editor-test",
        })
        with self.app.app_context():
            set_account("editor", "test-editor-password")
        self.client = self.app.test_client()
        self.client.get("/admin/login")
        with self.client.session_transaction() as session:
            login_token = session["csrf_token"]
        self.client.post("/admin/login", data={
            "username": "editor", "password": "test-editor-password", "csrf_token": login_token,
        })
        self.client.get("/admin/work/new")
        with self.client.session_transaction() as session:
            self.token = session["csrf_token"]

    def submit(self, path, revision, action, **fields):
        return self.client.post(path, data={
            "csrf_token": self.token, "revision": revision, "action": action, **fields,
        })

    def record(self, kind, public=False):
        with self.app.app_context():
            return store.get_record(kind, "example", public)

    def test_new_sections_publish_preview_and_recover_both_languages(self):
        for kind in ("work", "projects", "courses"):
            with self.subTest(kind=kind):
                prefix = "/admin/" + kind
                item = prefix + "/example"
                result = self.submit(prefix + "/new", 0, "draft", slug="example",
                                     title="初版", summary="说明", en_title="First English title")
                self.assertEqual(result.status_code, 303)
                self.assertIsNone(self.record(kind, public=True))
                visitor = self.app.test_client()
                self.assertEqual(visitor.get(item + "/preview/content?lang=en").status_code, 303)
                en_preview = self.client.get(item + "/preview/content?lang=en")
                self.assertEqual(en_preview.status_code, 200)
                self.assertIn("First English title", en_preview.get_data(as_text=True))
                self.assertEqual(self.submit(item + "/edit", 1, "publish").status_code, 303)
                self.assertEqual(self.record(kind, True)["data"]["title"], "初版")
                self.assertEqual(self.submit(item + "/edit", 2, "draft", en_title="A later title").status_code, 303)
                self.assertEqual(self.record(kind, True)["data"]["i18n"]["en"]["title"], "First English title")
                with self.app.app_context():
                    original = store.versions(kind, "example")[-1]["id"]
                for revision, action in ((3, "trash"), (4, "restore"), (5, "version")):
                    result = self.submit(item + "/action", revision, action, version_id=original)
                    self.assertEqual(result.status_code, 303)
                self.assertIsNone(self.record(kind, public=True))
                self.assertEqual(self.record(kind)["data"]["i18n"]["en"]["title"], "First English title")
                self.assertEqual(self.submit(item + "/action", 6, "publish").status_code, 303)
                self.assertEqual(self.record(kind, True)["revision"], 7)
        snapshot = self.directory / "backup.sqlite3"
        restored = self.directory / "restored.sqlite3"
        backup(self.database, snapshot)
        restore(restored, snapshot)
        other = create_app({"TESTING": True, "DATABASE": str(restored), "SECRET_KEY": "restore-test"})
        with other.app_context():
            for kind in ("work", "projects", "courses"):
                self.assertEqual(store.get_record(kind, "example", True)["data"]["i18n"]["en"]["title"],
                                 "First English title")
                self.assertEqual(len(store.versions(kind, "example")), 7)

    def test_optional_footer_address_is_independent_of_contact_address(self):
        long_address = "某大学，理科楼 101 室"
        long_en = "Room 101, Science Building, Example University"
        addresses = (("zh", long_address, "理科楼 101"), ("en", long_en, "Science 101"))
        with self.app.app_context():
            store.save_record("site", "lab", {
                "name": "示例实验室", "unit": "某大学", "headline": "视觉计算", "intro": "研究简介",
                "email": "lab@example.org", "timezone": "UTC", "address": long_address,
                "i18n": {"en": {"address": long_en}},
            }, "publish", 0)
        path = "/admin/site/lab"
        edit = self.client.get(path + "/edit").get_data(as_text=True)
        for name in ("footer_address", "en_footer_address"):
            self.assertIn(f'name="{name}"', edit)
        update = self.submit(path + "/edit", 1, "draft",
                             footer_address="理科楼 101", en_footer_address="Science 101")
        self.assertEqual(update.status_code, 303)
        for lang, full, short in addresses:
            preview = self.client.get(path + "/preview/content?lang=" + lang).get_data(as_text=True)
            self.assertIn(short, preview.split('<address class="footer-address">', 1)[1].split("</address>")[0])
            self.assertIn(full, self.client.get("/?lang=" + lang).get_data(as_text=True))
        self.assertEqual(self.submit(path + "/edit", 2, "publish").status_code, 303)
        for lang, full, short in addresses:
            contact = self.client.get("/contact/?lang=" + lang).get_data(as_text=True)
            self.assertIn(full, contact.split("</main>", 1)[0])
            footer = contact.split('<address class="footer-address">', 1)[1].split("</address>")[0]
            self.assertIn(short, footer)
            self.assertNotIn(full, footer)
        cleared = self.submit(path + "/edit", 3, "publish", footer_address="", en_footer_address="")
        self.assertEqual(cleared.status_code, 303)
        self.assertIn(long_en, self.client.get("/?lang=en").get_data(as_text=True))

    def test_directory_notes_preview_publish_and_classify_contacts(self):
        with self.app.app_context():
            store.save_record("people", "example", {
                "name": "示例", "role": "博士生", "membership": "current",
                "email": "student@example.org", "website": "https://github.com/me",
                "links": [
                    {"label": "GitHub", "url": "https://github.com/me/"},
                    {"label": "GitHub", "url": "https://me.github.io/"},
                    {"label": "研究档案", "url": "https://scholar.google.com/citations?user=example"},
                ],
            }, "publish", 0)
        item = "/admin/people/example"
        result = self.submit(item + "/edit", 1, "draft", directory_note="某大学\n博士生",
                             en_directory_note="Example University\nPhD student")
        self.assertEqual(result.status_code, 303)
        self.assertNotIn("Example University", self.client.get("/people?lang=en").get_data(as_text=True))
        self.assertIn("Example University", self.client.get(item + "/preview/content?lang=en").get_data(as_text=True))
        self.assertEqual(self.submit(item + "/edit", 2, "publish").status_code, 303)
        for lang, note in (("zh", "某大学"), ("en", "Example University")):
            html = self.client.get("/people?lang=" + lang).get_data(as_text=True)
            self.assertIn(note, html)
            self.assertEqual(html.count('href="https://github.com/me"'), 1)
            self.assertNotIn('href="https://github.com/me/"', html)
            for icon in ("email", "scholar", "github", "home"):
                self.assertIn("profile-links.svg#" + icon, html)

    def test_publication_display_titles_round_trip_without_changing_citation(self):
        with self.app.app_context():
            store.save_record("publications", "example", {
                "title": "Full paper title", "year": 2026, "venue": "Journal",
                "authors": [{"name": "A. Author"}], "stage": "已发表",
            }, "publish", 0)
        path = "/admin/publications/example/edit"
        form = self.client.get(path).get_data(as_text=True)
        self.assertIn('name="display_title"', form)
        self.assertIn('name="en_display_title"', form)
        result = self.submit(path, 1, "publish", display_title="成果简称", en_display_title="Short name")
        self.assertEqual(result.status_code, 303)
        data = self.record("publications", public=True)["data"]
        self.assertEqual(data["display_title"], "成果简称")
        self.assertEqual(data["i18n"]["en"]["display_title"], "Short name")
        self.assertEqual(data["title"], "Full paper title")

    def test_translation_rows_and_partial_submissions(self):
        result = self.submit("/admin/work/new", 0, "publish", slug="example",
                             title="标题", summary="描述", body="第一段\n\n第二段", en_title="Title",
                             en_link_label=["Article", "Data"], en_link_url=["https://example.org/a", "https://example.org/b"],
                             en_figure_url=["/static/imagery/hero.webp"], en_figure_caption=["Overview"])
        self.assertEqual(result.status_code, 303)
        before = self.record("work")["data"]
        self.assertEqual(before["i18n"]["en"]["figures"][0]["caption"], "Overview")
        self.assertEqual([row["label"] for row in before["i18n"]["en"]["links"]], ["Article", "Data"])
        path = "/admin/work/example/edit"
        self.assertEqual(self.submit(path, 1, "publish", summary="新说明", en_title="").status_code, 303)
        after = self.record("work", public=True)["data"]
        self.assertEqual(after["body"], "第一段\n\n第二段")
        self.assertEqual(after["i18n"]["en"]["links"], before["i18n"]["en"]["links"])
        self.assertNotIn("title", after["i18n"]["en"])
        self.assertEqual(self.submit(path, 2, "draft", en_link_label=["Bad"],
                                     en_link_url=["javascript:alert(1)"]).status_code, 422)
        self.assertEqual(self.record("work")["data"], after)

    def test_invalid_translated_urls_are_rejected_in_drafts(self):
        for kind, field, value in (
            ("people", "portrait_url", "//example.org/implicit"),
            ("courses", "cover_url", "data:text/plain,test"),
            ("work", "figures", [{"url": "/static/imagery/../index.html", "caption": "X"}]),
            ("site", "funders", [{"label": "F", "url": "https://example.org", "image": "javascript:a()"}]),
            ("site", "contact_links", [{"url": "https://example.org:invalid", "label": "X"}]),
        ):
            with self.subTest(field=field), self.assertRaises(ValidationError) as error:
                normalize_content(kind, {"i18n": {"en": {field: value}}})
            self.assertEqual(error.exception.field, "en_" + field)

    def test_work_and_people_references_resolve_draft_renames(self):
        with self.app.app_context():
            store.save_record("people", "mentor", {}, "draft", 0)
            person = {"name": "学生", "role": "博士生", "membership": "current", "mentors": ["mentor"]}
            store.save_record("people", "student", person, "publish", 0)
            store.save_record("people", "mentor", {"slug": "professor"}, "draft", 1)
            self.assertEqual(store.get_record("people", "student", True)["data"]["mentors"], ["professor"])
            store.save_record("publications", "early-paper", {}, "draft", 0)
            work = {"title": "进展", "summary": "说明", "papers": ["early-paper"]}
            store.save_record("work", "paper-study", work, "publish", 0)
            store.save_record("publications", "early-paper", {"slug": "final-paper"}, "draft", 1)
            self.assertEqual(store.get_record("work", "paper-study", True)["data"]["papers"], ["final-paper"])
