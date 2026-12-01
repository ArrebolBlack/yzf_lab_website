"""Exercise the editorial selection through the actual public homepage and editor."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

from flask import template_rendered

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from labsite import create_app, store
from labsite.auth import set_account
from labsite.schema import ValidationError


class DirectionHighlightsTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.app = create_app({"TESTING": True, "DATABASE": str(Path(temp.name) / "lab.db"),
                               "SECRET_KEY": "test-direction-pair"})
        context = self.app.app_context()
        context.push()
        self.addCleanup(context.pop)
        self.visitor = self.app.test_client()
        self.retina = {"title": "视网膜研究", "summary": "研究简介", "body": "研究内容",
                       "short_title": "视网膜", "i18n": {"en": {"short_title": "Retina"}}}
        self.paper = {"title": "Retinal paper", "contribution": "中文贡献", "year": 2025,
                      "authors": [{"name": "A. Author"}], "venue": "Journal", "stage": "已发表",
                      "directions": ["retina"], "i18n": {"en": {"contribution": "English finding"}}}
        store.save_record("research", "retina", self.retina, "publish", 0)
        store.save_record("research", "camera", {"title": "相机", "summary": "简介", "body": "内容"},
                          "publish", 0)

    def homepage(self, language="zh"):
        rendered = {}

        def capture(_app, template, context, **extra):
            rendered.update(context)

        with template_rendered.connected_to(capture, self.app):
            response = self.visitor.get("/?lang=" + language)
        self.assertEqual(response.status_code, 200)
        return {item["direction"]["slug"]: item for item in rendered["direction_highlights"]}

    def select_retinal_paper(self, slug="chosen"):
        return store.save_record("research", "retina", {**self.retina, "representative_paper": slug},
                                 "publish", 1)

    def signed_in_editor(self):
        set_account("editor", "test-direction-editor")
        client = self.app.test_client()
        client.get("/admin/login")
        with client.session_transaction() as session:
            token = session["csrf_token"]
        client.post("/admin/login", data={"username": "editor", "password": "test-direction-editor",
                                          "csrf_token": token})
        return client

    def test_first_curated_direction_can_illustrate_the_homepage(self):
        site = {"name": "Lab", "unit": "Institute", "headline": "Research", "intro": "Lab intro",
                "email": "lab@example.org", "timezone": "UTC", "featured_directions": ["retina", "camera"]}
        store.save_record("site", "lab", site, "publish", 0)
        photo = "/static/imagery/wisa-ssim-zh.webp"
        store.save_record("publications", "chosen", {**self.paper, "result_image": photo}, "publish", 0)
        self.select_retinal_paper()
        page = self.visitor.get("/").get_data(as_text=True)
        self.assertEqual(page.count(f'src="{photo}"'), 1)
        self.assertIn("#result-figure", page)
        store.save_record("site", "lab", {**site, "featured_directions": ["camera", "retina"]}, "publish", 1)
        reordered = self.visitor.get("/").get_data(as_text=True)
        self.assertNotIn(f'src="{photo}"', reordered)
        self.assertIn("Retinal paper", reordered)

    def test_homepage_uses_curated_order_and_only_the_public_paper(self):
        store.save_record("site", "lab", {
            "name": "Lab", "unit": "Institute", "headline": "Research", "intro": "About the lab",
            "email": "lab@example.org", "timezone": "UTC", "featured_directions": ["camera", "retina"],
        }, "publish", 0)
        store.save_record("publications", "chosen", self.paper, "publish", 0)
        store.save_record("publications", "alternative", {**self.paper, "title": "Another related paper"},
                          "publish", 0)
        self.select_retinal_paper()
        pairs = self.homepage("en")
        self.assertEqual(list(pairs), ["camera", "retina"])
        self.assertIsNone(pairs["camera"]["paper"])
        self.assertEqual(pairs["retina"]["direction"]["data"]["short_title"], "Retina")
        self.assertEqual(pairs["retina"]["paper"]["data"]["contribution"], "English finding")

        moved = {**self.paper, "title": "Upcoming title", "directions": ["camera"]}
        store.save_record("publications", "chosen", moved, "draft", 1)
        self.assertEqual(self.homepage()["retina"]["paper"]["data"]["title"], "Retinal paper")
        store.save_record("publications", "chosen", moved, "publish", 2)
        self.assertIsNone(self.homepage()["retina"]["paper"])
        store.save_record("publications", "chosen", self.paper, "publish", 3)
        self.assertEqual(self.homepage()["retina"]["paper"]["slug"], "chosen")
        store.save_record("publications", "chosen", {}, "withdraw", 4)
        self.assertIsNone(self.homepage()["retina"]["paper"])

    def test_draft_paper_rename_keeps_the_pair_without_exposing_the_draft(self):
        store.save_record("publications", "pending", self.paper, "draft", 0)
        self.select_retinal_paper("pending")
        self.assertIsNone(self.homepage()["retina"]["paper"])
        store.save_record("publications", "pending", {**self.paper, "slug": "final"}, "draft", 1)
        self.assertEqual(store.get_record("research", "retina", True)["data"]["representative_paper"], "final")
        store.save_record("publications", "final", self.paper, "publish", 2)
        self.assertEqual(self.homepage()["retina"]["paper"]["slug"], "final")

    def test_public_area_is_an_overview_and_private_preview_retains_research_details(self):
        alum = {"name": "甲", "role": "其他", "membership": "alumni",
                "i18n": {"en": {"name": "A. Graduate"}}}
        student = {"name": "乙", "role": "博士生", "membership": "current", "directions": ["retina"],
                   "i18n": {"en": {"name": "B. Student"}}}
        affiliate = {"name": "丙", "role": "教师", "membership": "affiliate",
                     "i18n": {"en": {"name": "C. Faculty"}}}
        store.save_record("people", "alum", alum, "publish", 0)
        store.save_record("people", "faculty", affiliate, "publish", 0)
        store.save_record("people", "student", student, "publish", 0)
        store.save_record("people", "pending", {**student, "name": "Private profile"}, "draft", 0)
        authors = [{"name": "B. Student"}, {"name": "C. Faculty", "member": "faculty"},
                   {"name": "A. Graduate", "member": "alum"}, {"name": "Private", "member": "pending"}]
        store.save_record("publications", "chosen", {**self.paper, "authors": authors}, "publish", 0)
        self.select_retinal_paper()
        editor = self.signed_in_editor()

        for language, label, graduate, faculty, researchers, related in (
                ("zh", "有站内档案的论文作者", "甲（校友）", "丙（关联教师）", "研究成员", "相关论文"),
                ("en", "Paper authors with lab profiles", "A. Graduate (alum)", "C. Faculty (affiliated faculty)",
                 "Researchers", "Related publications")):
            with self.subTest(language=language):
                page = self.visitor.get("/?lang=" + language).get_data(as_text=True)
                section = page.split('id="area-retina"', 1)[1].split("</article>", 1)[0]
                self.assertIn("研究简介", section)
                self.assertIn("<h3>" + ("视网膜" if language == "zh" else "Retina") + "</h3>", section)
                self.assertNotIn("<a ", section)
                self.assertNotIn("<details", section)
                self.assertNotIn("研究内容", section)
                self.assertIn("/publications/chosen", page.split('id="our-publications"', 1)[1])
                preview = editor.get("/admin/research/retina/preview/content?lang=" + language)
                self.assertEqual(preview.status_code, 200)
                details = preview.get_data(as_text=True)
                header = details.split(researchers, 1)[0]
                self.assertLess(header.index(label), header.index(faculty))
                self.assertLess(header.index(faculty), header.index(graduate))
                self.assertIn("/people/faculty", header)
                self.assertIn("/people/alum", header)
                self.assertNotIn("/people/student", header)
                self.assertNotIn("Private profile", details)
                self.assertNotIn("/people/pending", details)
                self.assertLess(details.index(researchers), details.index(related))
                self.assertIn("/people/student", details.split(researchers)[1].split(related)[0])
                self.assertEqual(details.count(label), 1)

        store.save_record("people", "alum", {**alum, "name": "Unpublished edit"}, "draft", 1)
        self.assertNotIn("Unpublished edit", self.visitor.get("/").get_data(as_text=True))
        store.save_record("people", "alum", {}, "withdraw", 2)
        store.save_record("people", "faculty", {}, "withdraw", 1)
        page = self.visitor.get("/?lang=zh").get_data(as_text=True)
        self.assertNotIn("有站内档案的论文作者", page)
        self.assertNotIn("/people/alum", page)
        self.assertNotIn("/people/faculty", page)
        self.assertIn("/publications/chosen", page)
        store.save_record("publications", "chosen", {}, "withdraw", 1)
        self.assertNotIn("/publications/chosen", self.visitor.get("/").get_data(as_text=True))

    def test_direction_publish_cannot_select_a_paper_only_related_in_its_draft(self):
        store.save_record("publications", "chosen", {**self.paper, "directions": ["camera"]}, "publish", 0)
        store.save_record("publications", "chosen", self.paper, "draft", 1)
        with self.assertRaises(ValidationError) as error:
            self.select_retinal_paper()
        self.assertEqual(error.exception.field, "representative_paper")
        self.assertIsNone(self.homepage()["retina"]["paper"])

    def test_operator_can_select_and_clear_the_paper_without_retyping_either_record(self):
        store.save_record("publications", "chosen", self.paper, "publish", 0)
        editor = self.signed_in_editor()
        path = "/admin/research/retina/edit"
        form = editor.get(path).get_data(as_text=True)
        self.assertIn('name="representative_paper"', form)
        self.assertIn('name="en_short_title"', form)
        with editor.session_transaction() as session:
            token = session["csrf_token"]
        fields = {"csrf_token": token, "revision": 1, "action": "draft", "short_title": "编码",
                  "en_short_title": "Encoding", "representative_paper": "chosen"}
        self.assertEqual(editor.post(path, data=fields).status_code, 303)
        self.assertIsNone(self.homepage()["retina"]["paper"])
        self.assertEqual(editor.post(path, data={**fields, "action": "publish", "revision": 2}).status_code, 303)
        pair = self.homepage("en")["retina"]
        self.assertEqual(pair["direction"]["data"]["short_title"], "Encoding")
        self.assertEqual(pair["paper"]["slug"], "chosen")
        response = editor.post(path, data={"action": "publish", "csrf_token": token, "revision": 3,
                                           "representative_paper": ""})
        self.assertEqual(response.status_code, 303)
        self.assertIsNone(self.homepage()["retina"]["paper"])
