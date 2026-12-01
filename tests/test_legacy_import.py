"""Regression coverage for replacing the demo with an isolated bilingual instance."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from labsite import create_app, i18n, store
from labsite.bootstrap import seed_demo, seed_legacy


class LegacyImport(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.app = create_app({"TESTING": True, "SECRET_KEY": "legacy-import-test",
                               "DATABASE": str(Path(directory.name) / "lab.sqlite3")})
        context = self.app.app_context()
        context.push()
        self.addCleanup(context.pop)

    def test_failed_publish_rolls_back_records_slugs_and_versions(self):
        rows = {"courses": [{"slug": "first", "data": {"title": "第一门课程"}},
                            {"slug": "unfinished", "data": {}}]}
        with patch("labsite.bootstrap.legacy_records", return_value=rows):
            with self.assertRaisesRegex(ValueError, "courses/unfinished"):
                seed_legacy()
        for table in ("records", "slug_names", "versions"):
            self.assertEqual(store.get_db().execute(f"SELECT count(*) FROM {table}").fetchone()[0], 0)
        self.assertTrue(seed_legacy())

    def test_legacy_and_demo_are_isolated_and_edits_survive_reimport(self):
        self.assertTrue(seed_legacy())
        expected = {"site": 1, "research": 3, "people": 26, "publications": 86, "work": 3,
                    "projects": 10, "courses": 4, "news": 1, "join": 3}
        for kind, count in expected.items():
            self.assertEqual(len(store.records(kind, public=True)), count)
        item = store.records("courses", public=True)[0]
        edited = {**item["data"], "title": "操作员修改的课程名"}
        store.save_record("courses", item["slug"], edited, "publish", item["revision"])
        self.assertFalse(seed_legacy())
        self.assertEqual(store.get_record("courses", item["slug"], public=True)["data"], edited)
        with self.assertRaises(ValueError):
            seed_demo()

    def test_existing_editor_content_blocks_initial_import(self):
        store.save_record("news", "existing", {"title": "原有草稿"}, "draft", 0)
        with self.assertRaisesRegex(ValueError, "已有编辑内容"):
            seed_legacy()
        self.assertEqual(len(store.records("news")), 1)
        self.assertEqual(store.records("courses"), [])

    def test_concurrent_demo_and_legacy_imports_do_not_mix(self):
        gate = Barrier(2)

        def attempt(operation):
            with self.app.app_context():
                gate.wait(timeout=5)
                try:
                    return operation()
                except ValueError:
                    return False

        with ThreadPoolExecutor(max_workers=2) as executor:
            self.assertCountEqual(executor.map(attempt, (seed_legacy, seed_demo)), [True, False])
        db = store.get_db()
        markers = [row[0] for row in db.execute("SELECT name FROM imports")]
        self.assertEqual(len(markers), 1)
        actor = "legacy-import" if markers[0] == "legacy-pku-v1" else "demo-import"
        self.assertEqual({row[0] for row in db.execute("SELECT DISTINCT updated_by FROM records")}, {actor})

    def test_language_switch_preserves_query_and_original_record(self):
        record = {"kind": "people", "data": {"name": "成员", "i18n": {"en": {"name": "Member"}}}}
        with self.app.test_request_context("/people?topic=a&topic=b&lang=zh"):
            target = urlsplit(i18n.switch_language_url("en"))
            self.assertEqual(target.path, "/people")
            self.assertEqual(parse_qs(target.query), {"topic": ["a", "b"], "lang": ["en"]})
            self.assertEqual(i18n.localized(record, "en")["data"]["name"], "Member")
            self.assertEqual(record["data"]["name"], "成员")
        client = self.app.test_client()
        self.assertEqual(client.get("/?lang=en").headers["Content-Language"], "en")
        self.assertEqual(client.get("/research", follow_redirects=True).headers["Content-Language"], "en")
        self.assertEqual(client.get("/?lang=zh").headers["Content-Language"], "zh-CN")
        self.assertEqual(client.get("/research", follow_redirects=True).headers["Content-Language"], "zh-CN")
