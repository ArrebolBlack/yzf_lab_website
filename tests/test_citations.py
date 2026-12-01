"""Check downloadable citations through the public archive and its publication snapshots."""

from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from labsite import create_app, store
from labsite.bootstrap import seed_legacy
from labsite.views import publication_resources


class CitationDownloads(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        cls.app = create_app({"TESTING": True, "SECRET_KEY": "citation-test",
                              "DATABASE": str(Path(directory.name) / "papers.sqlite3")})
        with cls.app.app_context():
            seed_legacy()

    def setUp(self):
        self.visitor = self.app.test_client()

    def download(self, slug, lang="zh"):
        response = self.visitor.get(f"/publications/{slug}/citation.bib", query_string={"lang": lang})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "application/x-bibtex")
        self.assertIn("attachment", response.headers["Content-Disposition"])
        self.assertIn(".bib", response.headers["Content-Disposition"])
        return response.get_data().decode("utf-8")

    def test_all_migrated_papers_have_distinct_downloadable_entries(self):
        with self.app.app_context():
            records = store.records("publications", public=True)
        self.assertEqual(len(records), 86)
        keys = set()
        for record in records:
            with self.subTest(slug=record["slug"]):
                entry = self.download(record["slug"]).strip()
                match = re.match(r"@\w+\s*\{\s*([^\s,{}]+)\s*,", entry)
                self.assertIsNotNone(match)
                self.assertNotIn(match[1], keys)
                keys.add(match[1])
                self.assertTrue(entry.endswith("}"))
                self.assertEqual(entry.count("{"), entry.count("}"))
                self.assertRegex(entry, rf"\byear\s*=\s*[{{\x22]?{record['data']['year']}\b")

    def test_published_metadata_and_signature_order(self):
        conference = self.download("c-4")
        self.assertEqual(conference, self.download("c-4", "en"))
        self.assertRegex(conference, r"(?i)^@inproceedings\s*\{")
        self.assertRegex(conference, r"(?i)\bbooktitle\s*=")
        self.assertIn("Wenhan Zhang and Zihan Huang and Tong Bu and Tiejun Huang and Zhaofei Yu", conference)
        self.assertNotIn("Yu*", conference)
        self.assertRegex(conference, r"title\s*=\s*\{\{Generalized Threshold Optimization")
        self.assertIn("10.1609/aaai.v40i3.37206", conference.lower())
        journal = self.download("j-3")
        self.assertRegex(journal, r"(?i)^@article\s*\{")
        self.assertRegex(journal, r"journal\s*=\s*\{IEEE Transactions on Pattern Analysis and Machine Intelligence\}")
        for name, value in (("volume", "48"), ("number", "1"), ("pages", "624--638")):
            self.assertRegex(journal, rf"\b{name}\s*=\s*\{{{value}\}}")
        self.assertNotIn("Zheng*", journal)
        no_doi = self.download("c-3")
        self.assertNotRegex(no_doi, r"\bdoi\s*=")
        self.assertIn("openreview.net/forum?id=LjugJFmItY", no_doi)

    def test_no_script_links_survive_filters_and_language_switch(self):
        download_path = "/publications/c-4/citation.bib"
        for lang in ("zh", "en"):
            for path, query in (("/publications", {"year": "2026", "venue": "AAAI", "q": "multi-threshold"}),
                                ("/publications/c-4", {})):
                with self.subTest(path=path, lang=lang):
                    result = self.visitor.get(path, query_string={**query, "lang": lang})
                    self.assertEqual(result.status_code, 200)
                    anchors = re.findall(r'<a\b[^>]*?\bhref="([^"]+)"', result.get_data(as_text=True))
                    self.assertIn(download_path, [urlsplit(link).path for link in anchors])

    def test_equivalent_article_links_collapse_but_supplements_and_preprints_survive(self):
        for slug in ("j-3", "j-9"):
            with self.app.app_context():
                paper = store.get_record("publications", slug, public=True)
            links = publication_resources(paper)
            self.assertIn("原文", [item["label"] for item in links])
            self.assertNotIn("DOI", [item["label"] for item in links])
            detail = self.visitor.get(f"/publications/{slug}").get_data(as_text=True)
            self.assertIn("DOI " + paper["data"]["doi"], detail)
        example = {"data": {"doi": "10.1234/Test", "links": [
            {"label": "预印本", "url": "https://arxiv.org/abs/example"},
            {"label": "Fig. 1", "url": "https://doi.org/10.1234/test.fig1"}]}}
        self.assertEqual([item["label"] for item in publication_resources(example)], ["预印本", "Fig. 1", "DOI"])

    def test_private_edits_do_not_change_download_until_published(self):
        slug = "citation-visibility-test"
        path = f"/publications/{slug}/citation.bib"
        data = {"title": "公开的原题", "year": 2030, "authors": [{"name": "Outside Author†"}],
                "stage": "已发表", "venue": "Unclassified venue", "i18n": {"en": {"title": "Display translation"}}}
        with self.app.app_context():
            store.save_record("publications", slug, data, "draft", 0)
            self.assertEqual(self.visitor.get(path).status_code, 404)
            store.save_record("publications", slug, data, "publish", 1)
            published = self.download(slug)
            self.assertEqual(self.download(slug, "en"), published)
            self.assertRegex(published, r"(?i)^@misc\s*\{")
            self.assertIn("Unclassified venue", published)
            self.assertIn("公开的原题", published)
            self.assertNotIn("†", published)
            store.save_record("publications", slug, {**data, "title": "尚未公开的新题名"}, "draft", 2)
            self.assertEqual(self.download(slug), published)
            store.save_record("publications", slug, {}, "withdraw", 3)
            self.assertEqual(self.visitor.get(path).status_code, 404)
