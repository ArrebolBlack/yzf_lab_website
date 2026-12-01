"""Exercise the dataset selected for the homepage through the public site and editor."""
from io import BytesIO
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest

from flask import template_rendered
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from labsite import create_app, store
from labsite.auth import set_account
from labsite.media import media_choices
from labsite.schema import ValidationError


class FeaturedProjectTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.app = create_app({"TESTING": True, "SECRET_KEY": "test-feature",
                               "DATABASE": str(Path(temp.name) / "lab.db")})
        context = self.app.app_context()
        context.push()
        self.addCleanup(context.pop)
        self.visitor = self.app.test_client()
        self.editor = self.app.test_client()
        set_account("editor", "test-dataset-editor")
        self.editor.get("/admin/login")
        self.assertEqual(self.post("/admin/login", username="editor", password="test-dataset-editor").status_code, 303)
        self.assertEqual(self.editor.get("/admin/media/").status_code, 200)
        self.site = {"name": "Lab", "unit": "Institute", "intro": "研究简介",
                     "headline": "研究", "email": "lab@example.org", "timezone": "UTC"}
        self.project = {"title": "车辆序列", "summary": "高速车辆的视觉记录",
                        "sample_caption": "车辆连续帧", "sample_image": "/static/imagery/learning.webp",
                        "i18n": {"en": {"title": "Car sequence", "sample_caption": "Frames from the car sequence"}}}
        store.save_record("site", "lab", self.site, "publish", 0)

    def post(self, path, **fields):
        with self.editor.session_transaction() as session:
            token = session["csrf_token"]
        response = self.editor.post(path, data={"csrf_token": token, **fields})
        self.addCleanup(response.request.input_stream.close)
        return response

    def featured(self, language="zh", preview=False):
        rendered = {}

        def capture(_app, template, context, **extra):
            rendered.update(context)

        path = "/admin/site/lab/preview/content" if preview else "/"
        client = self.editor if preview else self.visitor
        with template_rendered.connected_to(capture, self.app):
            response = client.get(path, query_string={"lang": language})
        self.assertEqual(response.status_code, 200)
        return rendered["featured_project"]

    def test_operator_can_preview_publish_and_clear_one_dataset(self):
        store.save_record("projects", "cars", self.project, "publish", 0)
        edit = "/admin/site/lab/edit"
        self.assertIn('name="featured_project"', self.editor.get(edit).get_data(as_text=True))
        self.assertIsNone(self.featured())
        self.assertEqual(self.post(edit, revision=1, action="draft", featured_project="cars").status_code, 303)
        self.assertIsNone(self.featured())
        self.assertEqual(self.featured("en", preview=True)["data"]["title"], "Car sequence")
        self.assertEqual(self.post(edit, revision=2, action="publish", featured_project="cars").status_code, 303)
        for language, caption in (("zh", "车辆连续帧"), ("en", "Frames from the car sequence")):
            with self.subTest(language=language):
                selected = self.featured(language)
                self.assertEqual(selected["slug"], "cars")
                self.assertEqual(selected["data"]["sample_caption"], caption)
                self.assertEqual(selected["data"]["sample_image"], self.project["sample_image"])
        self.assertEqual(self.post(edit, revision=3, action="publish", featured_project="").status_code, 303)
        self.assertIsNone(self.featured())

    def test_gallery_separates_the_public_album_from_the_bilingual_site_draft(self):
        photo = "/static/imagery/pku-campus.webp"
        project = {**self.project, "sample_video": "/static/imagery/recvidar-car.mp4"}
        store.save_record("projects", "cars", project, "publish", 0)
        draft = {**self.site, "team_photo_url": photo, "team_photo_caption": "团队合影",
                 "featured_project": "cars", "i18n": {"en": {"team_photo_caption": "Team photograph"}}}
        store.save_record("site", "lab", draft, "draft", 1)
        for lang, caption in (("zh", "团队合影"), ("en", "Team photograph")):
            with self.subTest(lang=lang):
                public = self.visitor.get("/gallery/", query_string={"lang": lang})
                self.assertNotIn(photo, public.get_data(as_text=True))
                preview = self.editor.get("/admin/site/lab/preview/content",
                                          query_string={"lang": lang, "section": "gallery"})
                self.assertIn(caption, preview.get_data(as_text=True))
                self.assertIn('src="/static/imagery/recvidar-car.mp4"', preview.get_data(as_text=True))
        store.save_record("site", "lab", draft, "publish", 2)
        public = self.visitor.get("/gallery/?lang=en").get_data(as_text=True)
        self.assertIn("Team photograph", public)
        self.assertIn('/project/cars/', public)
        store.save_record("projects", "cars", {}, "withdraw", 1)
        self.assertNotIn("<video ", self.visitor.get("/gallery/").get_data(as_text=True))
        self.assertIn("/gallery/", self.visitor.get("/sitemap.xml").get_data(as_text=True))

    def test_only_published_project_revisions_are_featured(self):
        def assert_no_public_sample(slug):
            for lang, label in (("zh", "第 67 帧"), ("en", "Frame 67")):
                with self.subTest(unpublished=slug, lang=lang):
                    page = self.visitor.get("/", query_string={"lang": lang}).get_data(as_text=True)
                    self.assertNotIn(label, page)
                    self.assertNotIn(f'href="/project/{slug}/', page)

        with self.assertRaises(ValidationError):
            store.save_record("site", "lab", {**self.site, "featured_project": "missing"}, "publish", 1)
        project = {**self.project, "sample_frames": [67]}
        store.save_record("projects", "cars", project, "draft", 0)
        store.save_record("site", "lab", {**self.site, "featured_project": "cars",
                                          "hero_image": project["sample_image"],
                                          "hero_caption": "站点主图说明"}, "publish", 1)
        self.assertIsNone(self.featured())
        assert_no_public_sample("cars")
        store.save_record("projects", "cars", {**project, "slug": "car-sequence"}, "draft", 1)
        self.assertEqual(store.get_record("site", "lab", public=True)["data"]["featured_project"], "car-sequence")
        store.save_record("projects", "car-sequence", project, "publish", 2)
        store.save_record("projects", "car-sequence", {**project, "sample_caption": "待核对的草稿"}, "draft", 3)
        self.assertEqual(self.featured()["data"]["sample_caption"], "车辆连续帧")
        store.save_record("projects", "car-sequence", {}, "withdraw", 4)
        self.assertIsNone(self.featured())
        assert_no_public_sample("car-sequence")
        self.assertEqual(self.visitor.get("/project/car-sequence/").status_code, 404)

    def test_homepage_positions_featured_sample_once_with_its_own_caption_and_detail_link(self):
        sample_image = self.project["sample_image"]
        camera_image = "/static/imagery/spike-camera.webp"
        store.save_record("projects", "cars", {**self.project, "sample_frames": [34, 67]}, "publish", 0)
        site = {**self.site, "featured_project": "cars", "hero_caption": "站点主图说明",
                "i18n": {"en": {"hero_caption": "Site cover caption"}}}
        sample_src = f'src="{sample_image}"'
        linked_sample = re.compile(r"(<a\b[^>]*>)\s*(<img\b[^>]*" + re.escape(sample_src) + r"[^>]*>)")
        translations = (("zh", "车辆连续帧", "第 {} 帧"), ("en", "Frames from the car sequence", "Frame {}"))
        for revision, cover_image in enumerate((sample_image, camera_image), start=1):
            store.save_record("site", "lab", {**site, "hero_image": cover_image}, "publish", revision)
            for lang, caption, frame in translations:
                with self.subTest(cover=cover_image, lang=lang):
                    response = self.visitor.get("/", query_string={"lang": lang})
                    self.assertEqual(response.status_code, 200)
                    page = response.get_data(as_text=True)
                    content = page.split("<main", 1)[1]
                    intro, section_end, rest = content.partition("</section>")
                    self.assertTrue(section_end)
                    self.assertIn('id="home-title"', intro)
                    self.assertIn(f'src="{cover_image}"', intro)
                    self.assertEqual(page.count(sample_src), 1)
                    sample_section = intro if cover_image == sample_image else rest
                    self.assertIn(caption, sample_section)
                    picture = linked_sample.search(sample_section)
                    self.assertIsNotNone(picture, "The sample image should open its dataset.")
                    self.assertIn('href="/project/cars/', picture[1])
                    for number in (34, 67):
                        frame_label = f"<li>{frame.format(number)}</li>"
                        self.assertIn(frame_label, sample_section)
                        self.assertEqual(page.count(frame_label), 1)
                    if cover_image == sample_image:
                        self.assertIn('fetchpriority="high"', picture[2])

    def test_translated_sample_media_is_private_until_publication(self):
        stream = BytesIO()
        with Image.new("RGB", (24, 16), "gray") as image:
            image.save(stream, format="PNG")
        stream.seek(0)
        self.assertEqual(self.post("/admin/media/upload", file=(stream, "sample.png"), label="Sample",
                                   alt="A square", source="Lab", permission="Lab sample").status_code, 303)
        upload, = [item["path"] for item in media_choices() if item["path"].startswith("/media/")]
        store.save_record("projects", "cars", self.project, "draft", 0)
        path = "/admin/projects/cars/edit"
        form = self.editor.get(path).get_data(as_text=True)
        for name in ("sample_image", "sample_caption", "en_sample_image", "en_sample_caption"):
            self.assertIn(f'name="{name}"', form)
        fields = {"en_sample_image": upload, "en_sample_caption": "Recorded frame"}
        self.assertEqual(self.post(path, revision=1, action="draft", **fields).status_code, 303)
        preview = self.editor.get("/admin/projects/cars/preview?lang=en")
        self.assertEqual(preview.status_code, 200)
        self.assertIn(f'src="{upload}"', preview.get_data(as_text=True))
        self.assertIn("Recorded frame", preview.get_data(as_text=True))
        self.assertEqual(self.visitor.get(upload).status_code, 404)
        self.assertEqual(self.editor.get(upload).status_code, 200)
        self.assertEqual(self.post(path, revision=2, action="publish", **fields).status_code, 303)
        store.save_record("site", "lab", {**self.site, "featured_project": "cars"}, "publish", 1)
        self.assertEqual(self.featured("en")["data"]["sample_image"], upload)
        self.assertEqual(self.visitor.get(upload).status_code, 200)
        store.save_record("projects", "cars", {}, "withdraw", 3)
        self.assertEqual(self.visitor.get(upload).status_code, 404)

    def test_edit_preview_and_publish_frame_numbers_in_both_languages(self):
        store.save_record("projects", "cars", self.project, "publish", 0)
        store.save_record("site", "lab", {**self.site, "featured_project": "cars"}, "publish", 1)
        edit = "/admin/projects/cars/edit"
        self.assertIn('name="sample_frames"', self.editor.get(edit).get_data(as_text=True))
        self.assertEqual(self.post(edit, revision=1, action="draft", sample_frames="034\n 67\n134").status_code, 303)
        self.assertEqual(store.get_record("projects", "cars")["data"]["sample_frames"], [34, 67, 134])
        self.assertNotIn('class="frame-numbers"', self.visitor.get("/").get_data(as_text=True))
        for language, label in (("zh", "第 34 帧"), ("en", "Frame 34")):
            preview = self.editor.get("/admin/projects/cars/preview", query_string={"lang": language})
            self.assertIn(label, preview.get_data(as_text=True))
        self.assertEqual(self.post(edit, revision=2, action="publish").status_code, 303)
        for path in ("/", "/project/cars/"):
            for lang, template in (("zh", "第 {} 帧"), ("en", "Frame {}")):
                html = self.visitor.get(path, query_string={"lang": lang}).get_data(as_text=True)
                positions = [html.index("<li>" + template.format(n) + "</li>") for n in (34, 67, 134)]
                self.assertEqual(positions, sorted(positions))
        self.assertEqual(self.post(edit, revision=3, action="publish", sample_frames="").status_code, 303)
        self.assertNotIn('class="frame-numbers"', self.visitor.get("/project/cars/").get_data(as_text=True))

    def test_operator_can_publish_translate_and_remove_sample_video(self):
        store.save_record("projects", "cars", self.project, "publish", 0)
        edit = "/admin/projects/cars/edit"
        detail = "/project/cars/"
        video = "/static/imagery/recvidar-car.mp4"
        poster = "/static/imagery/recvidar-car-poster.webp"
        translated = "https://example.org/sequence.mp4?lang=en"
        form = self.editor.get(edit).get_data(as_text=True)
        for name in ("sample_video", "sample_poster", "en_sample_video", "en_sample_poster"):
            self.assertIn(f'name="{name}"', form)
        fields = {"sample_video": video, "sample_poster": poster, "en_sample_video": translated}
        self.assertEqual(self.post(edit, revision=1, action="draft", **fields).status_code, 303)
        self.assertNotIn("<video ", self.visitor.get(detail).get_data(as_text=True))
        draft = self.editor.get("/admin/projects/cars/preview?lang=en").get_data(as_text=True)
        self.assertIn(f'src="{translated}"', draft)
        self.assertIn(f'poster="{poster}"', draft)
        self.assertEqual(self.post(edit, revision=2, action="publish").status_code, 303)
        for lang, url in (("zh", video), ("en", translated)):
            html = self.visitor.get(detail, query_string={"lang": lang}).get_data(as_text=True)
            self.assertIn(f'src="{url}" type="video/mp4"', html)
            self.assertIn(f'poster="{poster}"', html)
            self.assertNotIn("autoplay", html)
        response = self.post(edit, revision=3, action="publish", sample_video="", en_sample_video="")
        self.assertEqual(response.status_code, 303)
        self.assertNotIn("<video ", self.visitor.get(detail).get_data(as_text=True))

    def test_reject_unsupported_sample_video_sources(self):
        for url in ("javascript:alert(1)", "//example.org/car.mp4", "/admin/file.mp4",
                    "/static/imagery/../file.mp4", "https://example.org/view.html"):
            with self.subTest(url=url), self.assertRaises(ValidationError) as error:
                store.save_record("projects", "cars", {**self.project, "sample_video": url}, "draft", 0)
            self.assertEqual(error.exception.field, "sample_video")

    def test_reject_invalid_sample_frame_numbers(self):
        for invalid in ([0], [-1], [False], [1.2], ["34x"], ["<img>"], list(range(1, 8))):
            with self.subTest(invalid=invalid), self.assertRaises(ValidationError) as error:
                store.save_record("projects", "cars", {**self.project, "sample_frames": invalid}, "draft", 0)
            self.assertEqual(error.exception.field, "sample_frames")


if __name__ == "__main__":
    unittest.main()
