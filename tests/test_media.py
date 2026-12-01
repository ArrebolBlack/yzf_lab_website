"""Regression checks for media visibility, file validation and offline recovery."""

from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from uuid import UUID

from PIL import Image

from labsite import create_app, store
from labsite.auth import set_account
from labsite.maintenance import backup, restore
from labsite.media import image_alt, image_paths, media_choices


def png(color="red", size=(24, 12)):
    stream = BytesIO()
    with Image.new("RGB", size, color) as image:
        image.save(stream, format="PNG")
    stream.seek(0)
    return stream


class MediaTest(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.database = Path(self.temp.name) / "site.sqlite3"
        self.config = {"TESTING": True, "DATABASE": str(self.database), "SECRET_KEY": "test"}
        self.app = create_app(self.config)
        with self.app.app_context():
            set_account("qa", "lab-test-pass-123", "operator")
        self.editor = self.app.test_client()
        self.visitor = self.app.test_client()
        self.editor.get("/admin/login")
        response = self.post("/admin/login", {"username": "qa", "password": "lab-test-pass-123"})
        self.assertIn(response.status_code, (302, 303))
        self.assertEqual(self.editor.get("/admin/media/").status_code, 200)

    def post(self, url, fields):
        with self.editor.session_transaction() as session:
            csrf = session["csrf_token"]
        response = self.editor.post(url, data={**fields, "csrf_token": csrf})
        # Werkzeug backs large multipart test requests with a temporary file.
        self.addCleanup(response.request.input_stream.close)
        return response

    def metadata(self):
        return {"label": "测试示意图", "alt": "红色矩形", "source": "实验室自制", "permission": "允许网站公开"}

    def paths(self):
        with self.app.app_context():
            return {item["path"] for item in media_choices() if item["path"].startswith("/media/")}

    def upload(self, size=(24, 12)):
        before = self.paths()
        data = {**self.metadata(), "file": (png(size=size), "figure.png")}
        self.assertIn(self.post("/admin/media/upload", data).status_code, (302, 303))
        new, = self.paths() - before
        self.assertEqual(UUID(new.split("/")[-1]).version, 4)
        return new

    def save_news(self, data, action, revision=0):
        with self.app.app_context():
            return store.save_record("news", "fieldwork", data, action, expected_revision=revision, actor="qa")

    def test_image_url_fields_publish_media_library_images_on_visitor_pages(self):
        path = self.upload()
        stock = "/static/imagery/learning.webp"
        fields = {
            "site": dict(name="示例团队", unit="示例单位", headline="研究", intro="团队简介",
                         timezone="Asia/Shanghai", email="group@example.org", team_photo_url=path,
                         funders_label="支持方", funders_url="https://example.org", funders_image=path,
                         contact_photos_label="办公室", contact_photos_url=path),
            "people": dict(name="教师", role="教师", membership="current", portrait_url=path,
                           en_portrait_url=stock),
            "research": dict(title="方向", summary="摘要", body="研究说明", image_url=path),
            "publications": dict(title="Paper", author_name="Author", venue="Journal", year=2025,
                                 stage="已发表", image_url=path),
            "news": dict(title="新闻", body="事件", date="2025-01-01", image_url=path),
            "work": dict(title="工作", summary="研究结果", image_url=path, figure_url=stock,
                         figure_caption="补图"),
            "courses": dict(title="课程", cover_url=path),
            "projects": dict(title="数据集", summary="数据说明", image_url=path),
        }
        for kind, values in fields.items():
            with self.subTest(kind=kind):
                editor = "/admin/site/lab/edit" if kind == "site" else f"/admin/{kind}/new"
                response = self.post(editor, {**values, "slug": "sample", "revision": 0, "action": "publish"})
                self.assertEqual(response.status_code, 303)
        src = f'src="{path}"'
        for page in ("/people", "/people/sample", "/research", "/publications", "/publications/sample",
                     "/news/sample", "/recent-work/", "/recent-work/sample/", "/education/", "/contact/",
                     "/project/sample/"):
            with self.subTest(page=page):
                response = self.visitor.get(page)
                self.assertEqual(response.status_code, 200)
                self.assertIn(src, response.get_data(as_text=True))
        homepage = self.visitor.get("/").get_data(as_text=True)
        for section in ('id="our-publications"', 'id="research-areas"', 'id="recent-work"',
                        'class="home-team"', 'id="our-funders"'):
            with self.subTest(homepage_section=section):
                section_start = homepage.index(section)
                self.assertIn(src, homepage[section_start:homepage.index("</section>", section_start)])
        self.assertIn(f'src="{stock}"', self.visitor.get("/people/sample?lang=en").get_data(as_text=True))
        self.assertIn(f'src="{stock}"', self.visitor.get("/recent-work/sample/").get_data(as_text=True))
        self.assertEqual(self.visitor.get(path).mimetype, "image/webp")

    def test_image_template_global_obeys_the_editor_url_rules(self):
        asset_url = self.app.jinja_env.globals["asset_url"]
        for value in (None, "/admin/login", "//example.org/a", "/static/imagery/../other.webp",
                      "/media/not-an-id", "javascript:1", "https://example.org:invalid/picture"):
            with self.subTest(value=value):
                self.assertEqual(asset_url(value), "")
        for value in ("https://example.org/image", "/static/imagery/hero.webp"):
            self.assertEqual(asset_url(value), value)

    def test_publication_result_figure_preview_and_public_access(self):
        result = self.upload()
        translated_result = self.upload()
        method = "/static/imagery/learning.webp"
        record = {"title": "Decoding study", "year": 2025, "venue": "Journal", "stage": "已发表",
                  "authors": [{"name": "Author"}], "image": method, "image_caption": "Method diagram"}
        with self.app.app_context():
            store.save_record("publications", "decoding", record, "publish", expected_revision=0)
        edit = "/admin/publications/decoding/edit"
        fields = {"result_image": result, "result_caption": "重建结果",
                  "en_result_image": translated_result, "en_result_caption": "Decoding results"}
        form = self.editor.get(edit).get_data(as_text=True)
        for field in ("result_image", "result_caption", "en_result_image", "en_result_caption"):
            self.assertIn(f'name="{field}"', form)
        self.assertEqual(self.post(edit, dict(fields, revision=1, action="draft")).status_code, 303)
        public_path = "/publications/decoding"
        self.assertNotIn('id="result-figure"', self.visitor.get(public_path).get_data(as_text=True))
        self.assertEqual(self.visitor.get(result).status_code, 404)
        self.assertEqual(self.visitor.get(translated_result).status_code, 404)
        for lang, image, caption in (("zh", result, "重建结果"), ("en", translated_result, "Decoding results")):
            html = self.editor.get(f"/admin/publications/decoding/preview/content?lang={lang}").get_data(as_text=True)
            self.assertIn('id="result-figure"', html)
            self.assertIn(f'src="{image}"', html)
            self.assertIn(f'>{caption}</figcaption>', html)
            self.assertIn(f'src="{method}"', html)
        self.assertEqual(self.post(edit, dict(fields, revision=2, action="publish")).status_code, 303)
        public = self.visitor.get(public_path + "?lang=en").get_data(as_text=True)
        self.assertIn('id="result-figure"', public)
        self.assertIn('>Decoding results</figcaption>', public)
        self.assertIn('>Method diagram</figcaption>', public)
        self.assertIn(f'src="{translated_result}"', public)
        self.assertEqual(self.visitor.get(result).status_code, 200)
        self.assertEqual(self.visitor.get(translated_result).status_code, 200)
        with self.app.app_context():
            store.save_record("publications", "decoding", {}, "withdraw", expected_revision=3)
        self.assertEqual(self.visitor.get(public_path).status_code, 404)
        self.assertEqual(self.visitor.get(result).status_code, 404)
        self.assertEqual(self.visitor.get(translated_result).status_code, 404)

    def test_restored_legacy_images_replace_only_display_urls(self):
        images = self.database.parent / "legacy-media" / "images" / "papers"
        images.mkdir(parents=True)
        with png() as source:
            image_bytes = source.read()
        # The original site includes a PNG without a suffix and paths with spaces.
        (images / "local fig").write_bytes(image_bytes)
        (images / "another.png").write_bytes(image_bytes)
        local = "/images/papers/local%20fig"
        other = "/images/papers/another.png"
        original = "https://brain-inspired-lab.github.io" + local
        source_page = "https://brain-inspired-lab.github.io/project/example/"
        missing = "https://brain-inspired-lab.github.io/images/missing.png"
        project = dict(title="Dataset", summary="Description", image_url=original, links=[
            {"label": "Cover credit", "url": original},
            {"label": "Another figure", "url": "https://brain-inspired-lab.github.io" + other},
            {"label": "Source project", "url": source_page},
        ])
        with self.app.app_context():
            store.save_record("projects", "legacy", project, "publish", 0)
            store.save_record("work", "legacy", {
                "title": "Highlights", "summary": "Results", "image_url": original,
                "figures": [{"url": original, "caption": "Overview"}],
            }, "publish", 0)
            store.save_record("courses", "missing", {"title": "Course", "cover_url": missing}, "publish", 0)
            self.assertEqual(store.get_record("projects", "legacy", True)["data"]["image_url"], original)
        page = self.visitor.get("/project/legacy/").get_data(as_text=True)
        for url in (local, other):
            self.assertIn(f'href="{url}"', page)
        self.assertIn(source_page, page)
        self.assertIn("Cover credit", page)
        self.assertNotIn(original, page)
        work = self.visitor.get("/recent-work/legacy/").get_data(as_text=True)
        self.assertEqual(work.count(f'src="{local}"'), 1)
        self.assertIn(f'href="{local}"', work)
        course = self.visitor.get("/education/").get_data(as_text=True)
        self.assertIn(f'src="{missing}"', course)
        with self.visitor.get(local) as response:
            self.assertEqual((response.status_code, response.mimetype, response.data), (200, "image/png", image_bytes))

    def test_legacy_image_directory_override_rejects_unsafe_files(self):
        root = self.database.parent / "restored"
        files = root / "images"
        files.mkdir(parents=True)
        self.app.config["LEGACY_MEDIA_DIR"] = root
        with png() as source:
            image_bytes = source.read()
        (files / "known.png").write_bytes(image_bytes)
        (files / "课程.png").write_bytes(image_bytes)
        (files / "pretend.png").write_text("<html>not an image</html>", encoding="utf-8")
        (root / "private.txt").write_text("secret", encoding="utf-8")
        base = "https://brain-inspired-lab.github.io"
        with self.app.test_request_context():
            display = self.app.jinja_env.globals["asset_url"]
            self.assertEqual(display(base + "/images/known.png"), "/images/known.png")
            chinese_path = "/images/%E8%AF%BE%E7%A8%8B.png"
            self.assertEqual(display(base + chinese_path), chinese_path)
            self.assertEqual(display(base + "/images/pretend.png"), base + "/images/pretend.png")
            unrelated = "https://example.org/images/known.png"
            self.assertEqual(display(unrelated), unrelated)
        for path in ("/images/pretend.png", "/images/%2e%2e/private.txt", "/images/nonexistent.png"):
            with self.subTest(path=path):
                self.assertEqual(self.visitor.get(path).status_code, 404)

    def test_public_image_follows_published_field_and_withdrawal(self):
        path = self.upload()
        news = {"title": "田野工作", "date": "2026-01-02", "body": path, "image": ""}
        record = self.save_news({**news, "image": path}, "draft")
        self.assertEqual(self.visitor.get(path).status_code, 404)
        self.assertEqual(self.editor.get(path).status_code, 200)
        record = self.save_news(news, "publish", record["revision"])
        self.assertEqual(self.visitor.get(path).status_code, 404)
        record = self.save_news({**news, "image": path}, "publish", record["revision"])
        visible = self.visitor.get(path)
        self.assertEqual(visible.status_code, 200)
        self.assertTrue(visible.cache_control.no_store)
        record = self.save_news(news, "draft", record["revision"])
        self.assertEqual(self.visitor.get(path).data, visible.data)
        self.save_news({}, "withdraw", record["revision"])
        withdrawn = self.visitor.get(path, headers={"If-None-Match": "*"})
        self.assertEqual(withdrawn.status_code, 404)
        self.assertNotEqual(withdrawn.data, visible.data)

    def test_only_dedicated_media_locations_are_collected(self):
        for kind, key in (
            ("work", "image"), ("projects", "image"), ("work", "image_url"),
            ("projects", "image_url"), ("publications", "image_url"), ("news", "image_url"),
            ("research", "image_url"), ("courses", "cover_url"), ("people", "portrait_url"),
            ("site", "team_photo_url"),
        ):
            with self.subTest(kind=kind, key=key):
                data = {key: "first", "i18n": {"en": {key: "second"}},
                        "body": "private", "links": [{"url": "private"}]}
                self.assertEqual(image_paths(kind, data), {"first", "second"})
        site = {"contact_photos": [{"label": "credit", "url": "photo"}],
                "i18n": {"en": {"funders": [{"label": "funder", "url": "website", "image": "logo"}]}}}
        self.assertEqual(image_paths("site", site), {"photo", "logo"})
        self.assertEqual(image_paths("news", site), set())

    def test_translated_work_figures_follow_the_published_snapshot(self):
        first, second, unused = self.upload(), self.upload(), self.upload()
        work = {
            "title": "研究成果", "summary": "结果概要", "body": unused,
            "figures": [{"caption": "实验", "url": first}],
            "i18n": {"en": {"figures": [{"caption": "Result", "url": second}]}},
        }
        with self.app.app_context():
            store.save_record("work", "experiment", work, "draft", 0)
        for path in (first, second, unused):
            self.assertEqual(self.visitor.get(path).status_code, 404)
        with self.app.app_context():
            store.save_record("work", "experiment", work, "publish", 1)
        for path in (first, second):
            self.assertEqual(self.visitor.get(path).status_code, 200)
        self.assertEqual(self.visitor.get(unused).status_code, 404)
        with self.app.app_context():
            store.save_record("work", "experiment", {}, "withdraw", 2)
            store.save_record("work", "experiment", {"title": "存档"}, "draft", 3)
        for path in (first, second):
            self.assertEqual(self.visitor.get(path).status_code, 404)
            deletion = self.post(f"/admin{path}/delete", {"version": 1})
            self.assertEqual(deletion.status_code, 409)
            self.assertIn("/admin/work/experiment/edit", deletion.get_data(as_text=True))
        self.assertEqual(self.post(f"/admin{unused}/delete", {"version": 1}).status_code, 303)

    def test_history_protects_image_and_unused_image_can_be_deleted(self):
        path = self.upload()
        entry = self.save_news({"image": path, "title": "早期图像"}, "draft")
        with self.app.app_context():
            first_version = store.versions("news", "fieldwork")[0]["id"]
        entry = self.save_news({"image": "", "title": "新版本"}, "draft", entry["revision"])
        listing = self.editor.get("/admin/media/").get_data(as_text=True)
        self.assertIn("历史版本", listing)
        self.assertIn("fieldwork", listing)
        deletion = self.post(f"/admin{path}/delete", {"version": 1})
        self.assertLess(deletion.status_code, 500)
        self.assertIn(path, self.paths())
        recovered = self.save_news({"version_id": first_version}, "version", entry["revision"])
        self.assertEqual(recovered["data"]["image"], path)
        self.assertEqual(self.visitor.get(path).status_code, 404)
        unused = self.upload()
        self.assertIn(self.post(f"/admin{unused}/delete", {"version": 1}).status_code, (302, 303))
        self.assertNotIn(unused, self.paths())
        self.assertEqual(self.editor.get(unused).status_code, 404)

    def test_homepage_reference_and_revoked_operator_session(self):
        path = self.upload()
        site = {
            "name": "测试实验室", "unit": "测试单位", "headline": "测试研究主张",
            "intro": "测试简介", "email": "lab@example.org", "timezone": "UTC",
            "hero_image": path, "hero_caption": "测试用红色矩形。",
        }
        with self.app.app_context():
            entry = store.save_record("site", "lab", site, "publish", expected_revision=0, actor="qa")
        self.assertEqual(self.visitor.get(path).status_code, 200)
        with self.app.app_context():
            store.save_record("site", "lab", {}, "withdraw", expected_revision=entry["revision"], actor="qa")
            set_account("qa", "replacement-pass-123", "operator")
        self.assertEqual(self.visitor.get(path).status_code, 404)
        self.assertEqual(self.editor.get(path).status_code, 404)

    def test_replace_keeps_public_path_and_rejects_stale_edits(self):
        path = self.upload(size=(2200, 1100))
        self.save_news({"title": "配图", "date": "2026-01-02", "body": "图像说明", "image": path}, "publish")
        with Image.open(BytesIO(self.visitor.get(path).data)) as image:
            self.assertEqual(image.size, (1920, 960))
        replacement = {"file": (png("blue", (30, 30)), "replacement.png"), "version": 1}
        self.assertIn(self.post(f"/admin{path}/replace", replacement).status_code, (302, 303))
        updated = self.visitor.get(path)
        self.assertEqual(updated.status_code, 200)
        with Image.open(BytesIO(updated.data)) as image:
            self.assertEqual(image.size, (30, 30))
        stale = {**self.metadata(), "alt": "过期编辑", "version": 1}
        self.assertEqual(self.post(f"/admin{path}/edit", stale).status_code, 409)
        with self.app.app_context():
            self.assertEqual(image_alt(path), "红色矩形")
        fresh = {**self.metadata(), "alt": "", "decorative": "1", "version": 2}
        self.assertIn(self.post(f"/admin{path}/edit", fresh).status_code, (302, 303))
        with self.app.app_context():
            self.assertEqual(image_alt(path), "")

    def test_invalid_upload_and_failed_replacement_leave_original_intact(self):
        path = self.upload()
        original = self.editor.get(path).data
        invalid = {"file": (BytesIO(b"plain text"), "photo.jpg"), "version": 1}
        self.assertEqual(self.post(f"/admin{path}/replace", invalid).status_code, 422)
        self.assertEqual(self.editor.get(path).data, original)
        for fields in ({"alt": ""}, {"source": ""}, {"permission": ""}):
            with self.subTest(fields=fields):
                data = {**self.metadata(), **fields, "file": (png(), "figure.png")}
                self.assertEqual(self.post("/admin/media/upload", data).status_code, 422)
        self.assertEqual(self.paths(), {path})

    def test_upload_enforces_byte_limit_and_requires_a_single_frame(self):
        oversized = BytesIO(png().getvalue() + b"\x00" * (8 * 1024 * 1024))
        animated = BytesIO()
        with Image.new("RGB", (8, 8), "red") as first, Image.new("RGB", (8, 8), "blue") as next_frame:
            first.save(animated, format="PNG", save_all=True, append_images=[next_frame])
        animated.seek(0)
        for stream, name in ((oversized, "large.png"), (animated, "animated.png")):
            with self.subTest(name=name):
                result = self.post("/admin/media/upload", {**self.metadata(), "file": (stream, name)})
                self.assertIn(result.status_code, (413, 422))
        self.assertFalse(self.paths())

    def test_restored_site_serves_identical_image_and_keeps_draft_private(self):
        public = self.upload()
        draft = self.upload()
        news = {"title": "备份演练", "date": "2026-01-02", "body": "检查还原的配图。"}
        record = self.save_news({**news, "image": public}, "publish")
        self.save_news({**news, "image": draft}, "draft", record["revision"])
        image_bytes = self.visitor.get(public).data
        snapshot = Path(self.temp.name) / "backup.sqlite3"
        recovered = Path(self.temp.name) / "restored.sqlite3"
        backup(self.database, snapshot)
        restore(recovered, snapshot)
        with self.assertRaises(FileExistsError):
            restore(recovered, snapshot)
        restored_app = create_app({**self.config, "DATABASE": str(recovered)})
        anonymous = restored_app.test_client()
        self.assertEqual(anonymous.get(public).data, image_bytes)
        self.assertEqual(anonymous.get(draft).status_code, 404)
        with restored_app.app_context():
            self.assertEqual(store.get_record("news", "fieldwork")["data"]["image"], draft)
