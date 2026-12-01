from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest

from flask import Flask

from labsite import store


def paper(title="Sample publication", **fields):
    return {
        "title": title, "authors": [{"name": "A. Writer"}], "year": 2026,
        "venue": "Example Proceedings", "stage": "预印本", **fields,
    }


class StoreTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.app = Flask(__name__)
        self.app.config["DATABASE"] = Path(temp.name) / "db" / "lab.sqlite"
        store.init_app(self.app)
        context = self.app.app_context()
        context.push()
        self.addCleanup(context.pop)
        store.init_db()

    def concurrent(self, functions):
        gate = Barrier(len(functions))

        def run(fn):
            with self.app.app_context():
                gate.wait(timeout=5)
                try:
                    return fn()
                except store.StoreError as exc:
                    return exc

        with ThreadPoolExecutor(max_workers=len(functions)) as executor:
            return list(executor.map(run, functions))

    def test_incomplete_drafts_and_unsuccessful_publication(self):
        for kind in store.KINDS:
            with self.subTest(kind=kind):
                slug = "lab" if kind == "site" else "sample"
                draft = store.save_record(kind, slug, {}, "draft", 0, "editor")
                self.assertEqual(draft["updated_by"], "editor")
                self.assertEqual(store.records(kind, public=True), [])
                with self.assertRaises(store.ValidationError):
                    store.save_record(kind, slug, {}, "publish", draft["revision"])
                self.assertEqual(store.get_record(kind, slug), draft)
                self.assertEqual(len(store.versions(kind, slug)), 1)

    def test_draft_history_and_public_revision_are_independent(self):
        first = store.save_record("publications", "paper", paper("First"), "publish", 0)
        original = store.get_record("publications", "paper", public=True)
        self.assertEqual(first["data"]["authors"], [{"name": "A. Writer", "member": ""}])
        version_id = store.versions("publications", "paper")[0]["id"]
        draft = store.save_record("publications", "paper", paper("Second"), "draft", 1)
        self.assertTrue(draft["has_draft"])
        self.assertEqual(original, store.get_record("publications", "paper", public=True))
        with self.assertRaises(store.ValidationError):
            store.save_record("publications", "paper", paper("Bad", directions=["missing"]), "publish", 2)
        self.assertEqual(store.get_record("publications", "paper"), draft)
        second = store.save_record("publications", "paper", draft["data"], "publish", 2)
        restored = store.save_record("publications", "paper", {"version_id": version_id}, "version", 3)
        self.assertEqual(restored["data"]["title"], "First")
        self.assertEqual(store.get_record("publications", "paper", True)["data"]["title"], "Second")
        self.assertEqual(first["published_at"], second["published_at"])
        history = store.versions("publications", "paper")
        self.assertEqual([v["revision"] for v in history], [4, 3, 2, 1])
        self.assertEqual([v["action"] for v in history], ["version", "publish", "draft", "publish"])

    def test_recycle_withdraw_restore_and_fixed_public_address(self):
        name = "实验室动态"
        item = {"title": "首次发布", "body": "动态正文", "date": "2026-03-10"}
        first = store.save_record("news", name, item, "publish", 0)
        history_id = store.versions("news", name)[0]["id"]
        store.save_record("news", name, {}, "withdraw", 1)
        self.assertIsNone(store.get_record("news", name, True))
        store.save_record("news", name, {"version_id": history_id}, "version", 2)
        self.assertEqual(store.records("news", True), [])
        with self.assertRaises(store.ValidationError):
            store.save_record("news", name, {**item, "slug": "new-address"}, "draft", 3)
        store.save_record("news", name, item, "publish", 3)
        store.save_record("news", name, {}, "trash", 4)
        self.assertEqual(store.get_record("news", name)["status"], "trash")
        with self.assertRaises(store.ValidationError):
            store.save_record("news", name, item, "publish", 5)
        restored = store.save_record("news", name, {}, "restore", 5)
        self.assertEqual(restored["status"], "draft")
        self.assertEqual(store.records("news", True), [])
        final = store.save_record("news", name, restored["data"], "publish", 6)
        self.assertEqual(final["published_at"], first["published_at"])
        self.assertEqual([r["slug"] for r in store.records("news", True)], [name])

    def test_prepublication_slug_change_keeps_authorship_and_relationship(self):
        person = {"name": "Sample Person", "role": "教师", "membership": "current"}
        store.save_record("people", "early", person, "draft", 0)
        authors = [{"name": "External Author", "member": ""}, {"name": "S. Person", "member": "early"}]
        store.save_record("publications", "paper", paper(authors=authors), "publish", 0)
        store.save_record("people", "early", {**person, "slug": "final"}, "draft", 1)
        self.assertIsNone(store.get_record("people", "early"))
        with self.assertRaises(store.ValidationError):
            store.save_record("people", "early", person, "draft", 0)
        store.save_record("people", "final", person, "publish", 2)
        store.save_record("people", "final", {}, "withdraw", 3)
        authors[1] = {"name": "S. Person", "member": "final"}
        self.assertEqual(store.get_record("publications", "paper", True)["data"]["authors"], authors)
        self.assertIsNone(store.get_record("people", "final", True))

    def test_publish_retry_after_a_slug_changes(self):
        person = {"name": "Example Teacher", "role": "教师", "membership": "current"}
        store.save_record("people", "original", person, "draft", 0)
        submission = {**person, "slug": "stable"}
        first = store.save_record("people", "original", submission, "publish", 1)
        self.assertEqual(store.save_record("people", "original", submission, "publish", 1), first)
        linked = paper(authors=[{"name": "E. Teacher", "member": "original"}])
        published = store.save_record("publications", "paper", linked, "publish", 0)
        self.assertEqual(published["data"]["authors"][0]["member"], "stable")
        self.assertEqual(store.save_record("publications", "paper", linked, "publish", 0), published)

    def test_doi_covers_public_and_draft_snapshots(self):
        store.save_record("publications", "paper", paper(doi="  https://doi.org/10.1234/ONE "), "publish", 0)
        store.save_record("publications", "paper", paper(doi="doi:10.1234/Two"), "draft", 1)
        for doi in ("10.1234/one", "https://dx.doi.org/10.1234/TWO"):
            with self.subTest(doi=doi), self.assertRaises(store.DuplicateDOIError) as caught:
                store.save_record("publications", "other", paper(doi=doi), "draft", 0)
            self.assertEqual(caught.exception.slug, "paper")
        self.assertIsNone(store.get_record("publications", "other"))
        store.save_record("publications", "other", paper(), "publish", 0)
        old_version = store.versions("publications", "paper")[0]["id"]
        with self.assertRaises(store.ValidationError):
            store.save_record("publications", "other", {"version_id": old_version}, "version", 1)

    def test_concurrent_edits_and_repeat_publish(self):
        store.save_record("publications", "paper", paper(), "draft", 0)
        def publish(title):
            return lambda: store.save_record("publications", "paper", paper(title), "publish", 1)
        results = self.concurrent([publish("A"), publish("B")])
        self.assertEqual(sum(isinstance(result, store.ConflictError) for result in results), 1)
        winning = store.get_record("publications", "paper", True)
        self.assertEqual(winning["revision"], 2)
        self.assertIn(winning["data"]["title"], ("A", "B"))
        replay = publish(winning["data"]["title"])()
        self.assertEqual(replay["revision"], 2)
        self.assertEqual(len(store.versions("publications", "paper")), 2)
        store.save_record("publications", "paper", paper("Later draft"), "draft", 2)
        with self.assertRaises(store.ConflictError):
            publish(winning["data"]["title"])()

    def test_two_writers_cannot_reserve_same_doi(self):
        def create(slug):
            return lambda: store.save_record("publications", slug, paper(doi="10.1234/ID"), "publish", 0)
        results = self.concurrent([create("a"), create("b")])
        self.assertEqual(sum(isinstance(result, store.DuplicateDOIError) for result in results), 1)
        self.assertEqual(len(store.records("publications")), 1)

    def test_recruitment_can_reuse_the_published_site_email(self):
        opening = {"title": "示例岗位", "audience": "研究生", "body": "示例说明", "materials": "简历"}
        with self.assertRaises(store.ValidationError) as caught:
            store.save_record("join", "opening", opening, "publish", 0)
        self.assertEqual(caught.exception.field, "email")
        site = {"name": "示例", "unit": "示例单位", "headline": "研究主张", "intro": "介绍",
                "email": "contact@example.org", "timezone": "Asia/Shanghai"}
        store.save_record("site", "lab", site, "publish", 0)
        join = store.save_record("join", "opening", opening, "publish", 0)
        self.assertNotIn("email", join["data"])

    def test_media_must_exist_and_preview_links_use_safe_schemes(self):
        picture = "/media/86d0d65f-32bb-4c90-9e1e-f8e795781869"
        with self.assertRaises(store.ValidationError):
            store.save_record("people", "with-photo", {"image": picture}, "draft", 0)
        db = store.get_db()
        db.execute("CREATE TABLE assets (id TEXT PRIMARY KEY)")
        db.execute("INSERT INTO assets VALUES (?)", (picture[7:],))
        store.save_record("people", "with-photo", {"image": picture}, "draft", 0)
        with self.assertRaises(store.ValidationError) as caught:
            store.save_record("people", "with-photo", {"website": "javascript:noop()"}, "draft", 1)
        self.assertEqual(caught.exception.field, "website")
