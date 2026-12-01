"""Visitor and editor journeys against an isolated, temporary SQLite site."""

import re
import sys
import unittest
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from labsite import create_app
from labsite.auth import set_account
from labsite.bootstrap import seed_demo


class Page(HTMLParser):
    """Read actual form tokens, version identifiers and navigation links."""

    def __init__(self, response):
        super().__init__()
        self.html = response.get_data(as_text=True)
        self.inputs = {}
        self.links = []
        self.feed(self.html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "input" and "name" in attrs:
            self.inputs.setdefault(attrs["name"], []).append(attrs.get("value", ""))
        if tag == "a" and "href" in attrs:
            self.links.append(attrs)

    @property
    def urls(self):
        return [link["href"] for link in self.links]

    def value(self, name):
        return self.inputs[name][0]


class WebsiteAcceptance(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.app = create_app({
            "TESTING": True, "DATABASE": str(Path(directory.name) / "acceptance.sqlite3"),
            "SECRET_KEY": "isolated-acceptance-test-key",
        })
        self.editor = self.app.test_client()
        self.visitor = self.app.test_client()
        self.password = "test-operator-acceptance"
        with self.app.app_context():
            set_account("acceptance-editor", self.password)
        self.login(self.editor)

    def page(self, path, *, client=None):
        response = (client or self.visitor).get(path)
        self.assertEqual(response.status_code, 200, path)
        return Page(response)

    def login(self, client):
        form = self.page("/admin/login", client=client)
        response = client.post("/admin/login", data={
            "username": "acceptance-editor", "password": self.password,
            "csrf_token": form.value("csrf_token"),
        })
        self.assertEqual(response.status_code, 303)

    def submit(self, path, fields, action, *, form=None, client=None):
        client = client or self.editor
        form = form or self.page(path, client=client)
        data = {key: form.value(key) for key in ("csrf_token", "revision", "initial_slug")}
        return client.post(path, data={**data, **fields, "action": action})

    def save(self, kind, slug, fields, *, new=False, action="publish"):
        path = f"/admin/{kind}/new" if new else f"/admin/{kind}/{slug}/edit"
        response = self.submit(path, {"slug": slug, **fields}, action)
        self.assertEqual(response.status_code, 303, response.get_data(as_text=True)[:3000])
        self.assertEqual(urlsplit(response.location).path, f"/admin/{kind}/{slug}/edit")

    def change_state(self, kind, slug, action, **extra):
        path = f"/admin/{kind}/{slug}"
        form = self.page(path + "/edit", client=self.editor)
        self.assertIn(action, form.inputs.get("action", []))
        response = self.editor.post(path + "/action", data={
            "action": action, "csrf_token": form.value("csrf_token"),
            "revision": form.value("revision"), **extra,
        })
        self.assertEqual(response.status_code, 303)
        self.assertEqual(urlsplit(response.location).path, path + "/edit")

    def assert_login_required(self, path):
        response = self.visitor.get(path)
        self.assertIn(response.status_code, (302, 303), path)
        self.assertEqual(urlsplit(response.location).path, "/admin/login")

    @staticmethod
    def paper(**changes):
        return {
            "title": "Geometry of Sample Scenes", "stage": "预印本", "year": "2025",
            "venue": "Sample Archive", "author_name": ["External Author"], "author_member": [""],
            "contribution": "演示论文贡献说明。", **changes,
        }

    @staticmethod
    def site(**changes):
        return {
            "name": "验收实验室", "unit": "示例研究中心", "headline": "示例研究",
            "intro": "用于验证访客与操作员流程。", "email": "general@example.org",
            "timezone": "Asia/Shanghai", **changes,
        }

    def test_demo_navigation_and_protected_editor(self):
        with self.app.app_context():
            seed_demo()
        home = self.page("/")
        self.assertNotIn("/research", home.urls)
        self.assertIn('id="research-areas"', home.html)
        for path in ("/", "/people", "/publications", "/news", "/join"):
            with self.subTest(path=path):
                self.assertIn(path, home.urls)
                self.page(path)
        self.assertTrue(any(url.startswith("mailto:") for url in self.page("/join").urls))
        for kind in ("people", "publications", "news"):
            detail = next(url for url in self.page("/" + kind).urls if url.startswith(f"/{kind}/"))
            self.page(detail)
        for path in ("/admin", "/admin/people/", "/admin/publications/new", "/admin/media/"):
            self.assert_login_required(path)
        for kind in ("people", "publications", "news", "research", "join", "site", "media"):
            self.page(f"/admin/{kind}/", client=self.editor)

    def test_incomplete_drafts_and_previews_require_login(self):
        for kind, field in (("people", "name"), ("publications", "title"), ("news", "title")):
            with self.subTest(kind=kind):
                slug = f"unfinished-{kind}"
                label = "仅限编辑预览-" + kind
                fields = {field: label}
                self.save(kind, slug, fields, new=True, action="draft")
                path = f"/admin/{kind}/{slug}"
                invalid = self.submit(path + "/edit", fields, "publish")
                self.assertEqual(invalid.status_code, 422)
                self.assertIn(label, invalid.get_data(as_text=True))
                self.assertIn('aria-invalid="true"', invalid.get_data(as_text=True))
                preview = self.submit(path + "/edit", fields, "preview")
                self.assertEqual(preview.status_code, 303)
                self.assertEqual(urlsplit(preview.location).path, path + "/preview")
                self.page(preview.location, client=self.editor)
                self.assertIn(label, self.page(path + "/preview/content", client=self.editor).html)
                self.assert_login_required(preview.location)
                self.assert_login_required(path + "/preview/content")
                self.assertEqual(self.visitor.get(f"/{kind}/{slug}").status_code, 404)
                self.assertNotIn(label, self.page("/" + kind).html)
                self.assertNotIn(slug, self.page("/sitemap.xml").html)

    def test_personal_home_links_follow_published_member_and_language(self):
        faculty = {"role": "负责人", "membership": "current"}
        self.save("people", "zhaofei-yu", {
            **faculty, "name": "余肇飞", "english_name": "Zhaofei Yu", "email": "yu@example.org",
        }, new=True)
        self.save("people", "other-faculty", {
            **faculty, "name": "另一位教师", "website": "https://faculty.example.org/",
        }, new=True)
        settings = self.site(lead_member="zhaofei-yu", email="yu@example.org")
        self.save("site", "lab", settings)
        for language, target in (("zh", "/zhaofei-yu/"), ("en", "/zhaofei-yu/en/")):
            for path in ("/", "/people", "/people/zhaofei-yu", "/join", "/contact/"):
                with self.subTest(language=language, path=path):
                    self.assertIn(target, self.page(f"{path}?lang={language}").urls)
            # Names and portraits still open the member dossier. A language cookie also works.
            directory = self.page("/people")
            self.assertIn(target, directory.urls)
            self.assertIn("/people/zhaofei-yu", {urlsplit(url).path for url in directory.urls})
            other = self.page("/people/other-faculty")
            self.assertIn("https://faculty.example.org/", other.urls)
            self.assertNotIn(target, other.urls)

        self.save("site", "lab", {**settings, "email": "group@example.org"})
        self.assertNotIn("/zhaofei-yu/en/", self.page("/contact/").urls)
        self.assertIn("/zhaofei-yu/en/", self.page("/join").urls)
        self.save("site", "lab", {**settings, "lead_member": "other-faculty"})
        self.assertNotIn("/zhaofei-yu/en/", self.page("/join").urls)
        self.assertIn("/people/other-faculty?lang=en", self.page("/").urls)

        self.save("site", "lab", settings)
        self.change_state("people", "zhaofei-yu", "withdraw")
        for path in ("/", "/people", "/join", "/contact/"):
            with self.subTest(withdrawn=path):
                self.assertNotIn("/zhaofei-yu/en/", self.page(path).urls)

    def test_authors_alumni_and_preprint_keep_stable_links(self):
        self.save("research", "geometry", {
            "title": "几何研究示例", "summary": "研究问题", "body": "研究说明",
        }, new=True)
        member = {"role": "博士生", "membership": "current", "directions": ["geometry"]}
        self.save("people", "lee", {**member, "name": "李同学"}, new=True)
        self.save("people", "lin", {**member, "name": "林同学", "email": "lin@example.org"}, new=True)
        profile_without_papers = self.page("/people/lin")
        self.assertIn("mailto:lin@example.org", profile_without_papers.urls)
        self.assertNotIn("#publications", profile_without_papers.urls)
        preprint = self.paper(
            author_name=["Y. Lee", "External Author", "R. Lin"],
            author_member=["lee", "", "lin"], directions=["geometry"],
        )
        self.save("publications", "sample-geometry", preprint, new=True)
        url = "/publications/sample-geometry"
        detail = self.page(url)
        self.assertIn("/people/lee", detail.urls)
        self.assertIn("/people/lin", detail.urls)
        self.assertLess(detail.html.index("Y. Lee"), detail.html.index("External Author"))
        self.assertLess(detail.html.index("External Author"), detail.html.index("R. Lin"))
        for path in ("/people/lee", "/people/lin", "/", "/publications"):
            self.assertIn(url, self.page(path).urls, path)
        self.save("people", "lee", {**member, "name": "李同学", "membership": "alumni",
                                    "end_year": "2025", "destination": "示例研究中心"})
        profile = self.page("/people/lee")
        self.assertIn("示例研究中心", profile.html)
        self.assertIn("#publications", profile.urls)
        self.assertIn('id="publications"', profile.html)
        profile_header = profile.html.split('class="profile-header"', 1)[1].split("</header>", 1)[0]
        self.assertIn('href="/contact/"', profile_header)
        self.assertIn(url, profile.urls)
        directory = self.page("/people").html
        self.assertLess(directory.index('href="/people/lin"'), directory.index(">校友</h2>"))
        self.assertLess(directory.index(">校友</h2>"), directory.index('href="/people/lee"'))
        published = {**preprint, "stage": "已发表", "venue": "Sample Journal",
                     "doi": "10.5555/Acceptance-Geometry"}
        self.save("publications", "sample-geometry", published, action="draft")
        self.assertIn("Sample Archive", self.page(url).html)
        self.assertNotIn("Sample Journal", self.page(url).html)
        preview = self.page("/admin/publications/sample-geometry/preview/content", client=self.editor)
        self.assertIn("Sample Journal", preview.html)
        self.save("publications", "sample-geometry", published)
        self.assertIn("已发表", self.page(url).html)
        self.assertIn("https://doi.org/10.5555/acceptance-geometry", self.page(url).urls)
        duplicate = self.submit("/admin/publications/new", {
            **published, "slug": "another-geometry", "doi": " https://doi.org/10.5555/ACCEPTANCE-GEOMETRY ",
        }, "publish")
        self.assertEqual(duplicate.status_code, 409)
        self.assertIn("/admin/publications/sample-geometry/edit", Page(duplicate).urls)
        self.assertEqual(self.page("/publications").urls.count(url), 1)
        self.change_state("people", "lee", "withdraw")
        self.assertEqual(self.visitor.get("/people/lee").status_code, 404)
        detail = self.page(url)
        self.assertIn("Y. Lee", detail.html)
        self.assertNotIn("/people/lee", detail.urls)
        self.assertIn("/people/lin", detail.urls)

    def test_paper_withdrawal_and_version_restore_update_all_references(self):
        self.save("research", "optics", {"title": "光学", "body": "研究方法", "summary": "研究问题"}, new=True)
        self.save("people", "author", {"name": "示例作者", "role": "教师", "membership": "current"}, new=True)
        paper = self.paper(author_name=["An Author"], author_member=["author"], directions=["optics"])
        self.save("publications", "optics-study", paper, new=True)
        self.save("site", "lab", self.site(featured_papers=["optics-study"]))
        self.save("news", "optics-update", {
            "title": "一次进展", "body": "独立新闻正文", "date": "2025-02-01", "papers": ["optics-study"],
        }, new=True)
        url = "/publications/optics-study"
        referrers = ("/", "/people/author", "/publications", "/news/optics-update")
        for path in referrers:
            self.assertIn(url, self.page(path).urls, path)
        self.save("publications", "optics-study", {**paper, "title": "Revised optics study"})
        editor_path = "/admin/publications/optics-study/edit"
        oldest_version = self.page(editor_path, client=self.editor).inputs["version_id"][-1]
        self.change_state("publications", "optics-study", "withdraw")
        self.assertEqual(self.visitor.get(url).status_code, 404)
        for path in referrers:
            self.assertNotIn(url, self.page(path).urls, path)
        self.assertIn("独立新闻正文", self.page("/news/optics-update").html)
        self.assertNotIn(url, self.page("/sitemap.xml").html)
        self.change_state("publications", "optics-study", "version", version_id=oldest_version)
        self.assertEqual(self.visitor.get(url).status_code, 404)
        restored = self.page("/admin/publications/optics-study/preview/content", client=self.editor)
        self.assertIn(paper["title"], restored.html)
        self.assertNotIn("Revised optics study", restored.html)
        self.save("publications", "optics-study", paper)
        for path in referrers:
            self.assertIn(url, self.page(path).urls, path)

    def test_news_sorting_trash_and_restore(self):
        recent = {"title": "示例新进展", "date": "2026-05-02", "body": "近期简讯。"}
        older = {"title": "示例旧进展", "date": "2025-05-01", "body": "较早的事件。"}
        self.save("news", "recent-event", recent, new=True)
        self.save("news", "older-event", older, new=True)
        url = "/news/recent-event"
        for path in ("/", "/news"):
            links = self.page(path).urls
            self.assertLess(links.index(url), links.index("/news/older-event"), path)
        year_links = self.page("/news?year=2025").urls
        self.assertTrue(any(href.startswith("/news/older-event") for href in year_links))
        self.assertFalse(any(href.startswith(url) for href in year_links))
        self.change_state("news", "recent-event", "trash")
        self.assertEqual(self.visitor.get(url).status_code, 404)
        self.assertNotIn(url, self.page("/news").urls)
        self.assertIn("/admin/news/recent-event/edit", self.page(
            "/admin/news/?q=recent-event&status=trash", client=self.editor).urls)
        self.change_state("news", "recent-event", "restore")
        self.assertEqual(self.visitor.get(url).status_code, 404)
        self.assertIn(recent["body"], self.page("/admin/news/recent-event/preview/content", client=self.editor).html)
        self.save("news", "recent-event", recent)
        self.assertEqual(self.page("/news").urls.count(url), 1)
        self.assertIn(recent["body"], self.page(url).html)

    def test_search_filters_and_return_to_second_page(self):
        for n in range(21):
            self.save("publications", f"slice-{n:02d}", self.paper(
                title=f"Study slice {n:02d}", venue="Example Journal",
                author_name=["External Researcher"]), new=True)
        self.save("publications", "other-year", self.paper(
            title="Earlier study", author_name=["External Researcher"], year="2024"), new=True)
        for query in ("slice+10", "example+jOURNAL", "external+RESEARCHER"):
            self.assertTrue(any(url.startswith("/publications/slice-10?")
                                for url in self.page("/publications?q=" + query).urls))
        query = "external rESEARCHER"
        filtered = self.page("/publications?q=external+rESEARCHER&year=2025")
        self.assertNotIn("共 21 篇论文", filtered.html)
        def detail_links(page):
            return [link for link in page.urls if re.fullmatch(r"/publications/slice-\d+", urlsplit(link).path)]

        first_page = detail_links(filtered)
        self.assertEqual(len(first_page), 20)
        next_page = next(link["href"] for link in filtered.links if link.get("rel") == "next")
        second_page = self.page(next_page)
        last_paper = detail_links(second_page)
        self.assertEqual(len(last_paper), 1)
        self.assertEqual(urlsplit(last_paper[0]).path, "/publications/slice-20")
        self.assertNotIn("Earlier study", second_page.html)
        self.assertIn(next_page, self.page(last_paper[0]).urls)
        self.assertEqual(parse_qs(urlsplit(next_page).query), {"q": [query], "year": ["2025"], "page": ["2"]})
        empty = self.page("/publications?q=slice&year=2024")
        self.assertIn("没有符合当前筛选条件的论文。", empty.html)
        self.assertIn("清除筛选", empty.html)

    def test_conflicting_editor_sessions_preserve_inputs_and_public_version(self):
        second = self.app.test_client()
        self.login(second)
        path = "/admin/news/meeting/edit"
        initial = {"title": "原始会议标题", "date": "2026-04-01", "body": "会议简讯。"}
        fresh = self.page("/admin/news/new", client=self.editor)
        fields = {**initial, "slug": "meeting"}
        first = self.submit("/admin/news/new", fields, "publish", form=fresh)
        self.assertEqual(first.status_code, 303)
        repeated = self.submit("/admin/news/new", fields, "publish", form=fresh)
        self.assertIn(repeated.status_code, (303, 409))
        form_b = self.page(path, client=second)
        self.save("news", "meeting", {**initial, "title": "第一位操作员的修改"})
        failed = self.submit(path, {**initial, "title": "第二位操作员的修改"}, "publish", form=form_b, client=second)
        self.assertEqual(failed.status_code, 409)
        self.assertIn("第二位操作员的修改", Page(failed).value("title"))
        self.assertIn("第一位操作员的修改", self.page("/news/meeting").html)
        self.assertNotIn("第二位操作员的修改", self.page("/news/meeting").html)
        self.assertEqual(self.page("/news").urls.count("/news/meeting"), 1)

    def test_recruitment_respects_lab_timezone_and_inclusive_deadline(self):
        self.save("site", "lab", self.site())
        self.save("join", "visiting", {
            "title": "短期交流", "audience": "研究生", "body": "参与组会", "materials": "一页研究计划",
            "email": "apply@example.org", "start_date": "2030-06-02", "end_date": "2030-06-03",
        }, new=True)
        cases = [
            ("2030-06-01T15:59:59", "即将开放", False), ("2030-06-01T16:00:00", "开放", True),
            ("2030-06-03T15:59:59", "开放", True), ("2030-06-03T16:00:00", "已截止", False),
        ]
        for utc_time, label, is_open in cases:
            with self.subTest(utc_time=utc_time), patch("labsite.views.datetime") as clock:
                instant = datetime.fromisoformat(utc_time).replace(tzinfo=timezone.utc)
                clock.now.side_effect = lambda tz: instant.astimezone(tz)
                join = self.page("/join")
                self.assertIn(f">{label}</span>", join.html)
                self.assertIn("正在招募" if is_open else "暂无开放机会", join.html)
                self.assertEqual("mailto:apply@example.org" in join.urls, is_open)
                self.assertIn("mailto:general@example.org", join.urls)
                detail = self.page("/join/visiting")
                self.assertIn(f">{label}</span>", detail.html)
                self.assertIn("一页研究计划", detail.html)
                self.assertEqual("mailto:apply@example.org" in detail.urls, is_open)


if __name__ == "__main__":
    unittest.main()
