"""Regression checks for the migrated publication archive and its shareable filters."""

from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from labsite import create_app, store
from labsite.bootstrap import seed_legacy


class ArchiveHTML(HTMLParser):
    def __init__(self, response):
        super().__init__()
        self.body = response.get_data(as_text=True)
        self.anchors = []
        self.selected = {}
        self.cards = 0
        self.select = None
        self.search_form = None
        self.in_search = False
        self.fields = {}
        self.select_names = set()
        self.year_buttons = []
        self.older_years = {}
        self.details = None
        self.feed(self.body)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and "href" in attrs:
            self.anchors.append(attrs)
        if tag == "form" and attrs.get("id") == "paper-search":
            self.search_form = attrs
            self.in_search = True
        if self.in_search and tag == "input" and "name" in attrs:
            self.fields[attrs["name"]] = attrs.get("value", "")
        if self.in_search and tag == "details":
            self.details = attrs
        if self.in_search and tag == "button" and attrs.get("name") == "year":
            self.year_buttons.append(attrs)
            if "data-paper-year" in attrs and self.details is not None:
                self.older_years[attrs["value"]] = self.details
        if tag == "select":
            self.select = attrs.get("name")
            if self.in_search:
                self.select_names.add(self.select)
        if tag == "option" and self.select and "selected" in attrs:
            self.selected[self.select] = attrs["value"]
        if tag == "article" and "paper-row" in attrs.get("class", "").split():
            self.cards += 1

    def handle_endtag(self, tag):
        if tag == "select":
            self.select = None
        if tag == "details":
            self.details = None
        if tag == "form":
            self.in_search = False

    def link(self, **attrs):
        return next(a["href"] for a in self.anchors if attrs.items() <= a.items())

    def year_submission(self, year):
        button, = (b for b in self.year_buttons
                   if b.get("type", "submit") == "submit" and b.get("value") == year
                   and "data-paper-year" in b)
        return {**self.fields, **self.selected, button["name"]: button["value"]}


class PublicationMigration(unittest.TestCase):
    def test_source_selection_figures_and_original_signatures(self):
        rows = json.loads((ROOT / "content/legacy/papers.json").read_text(encoding="utf-8"))
        papers = {r["slug"]: r["data"] for r in rows}
        self.assertEqual(len(rows), len(papers))
        self.assertEqual(Counter(p["year"] for p in papers.values()),
                         {2021: 7, 2022: 16, 2023: 16, 2024: 24, 2025: 18, 2026: 5})
        self.assertEqual(Counter(p["topic"] for p in papers.values()), {
            "Retinal Encoding/Decoding": 18, "Spiking Neural Networks": 42,
            "Neuromorphic camera": 23, "Others": 3,
        })
        self.assertTrue(all(p.get("image_url") for p in papers.values()))
        for slug in ("j-34", "j-52"):
            paper = papers[slug]
            figure_doi = paper["doi"] + ".g001"
            self.assertEqual(paper["image_url"], "https://journals.plos.org/ploscompbiol/article/figure/image"
                             f"?size=medium&id={figure_doi}")
            resources = {link["label"]: link["url"] for link in paper["links"]}
            self.assertEqual(resources["Fig. 1"], "https://doi.org/" + figure_doi)
            self.assertEqual(resources["CC BY 4.0"], "https://creativecommons.org/licenses/by/4.0/")
            self.assertIn("CC BY 4.0", paper["image_caption"])
            self.assertIn("CC BY 4.0", paper["i18n"]["en"]["image_caption"])
        self.assertTrue(all(p["venue_short"] and p["links"] and p["authors"] for p in papers.values()))
        self.assertTrue(any("†" in a["name"] for p in papers.values() for a in p["authors"]))
        self.assertEqual([a["name"] for a in papers["c-4"]["authors"]],
                         ["Wenhan Zhang", "Zihan Huang", "Tong Bu", "Tiejun Huang", "Zhaofei Yu*"])
        self.assertEqual(papers["c-4"]["authors"][-1]["member"], "zhaofei-yu")
        self.assertEqual(papers["c-4"]["doi"], "10.1609/aaai.v40i3.37206")
        for slug, year, volume_issue, article in (("j-34", 2023, "19(4)", "1011019"),
                                                  ("j-52", 2021, "17(11)", "1009640")):
            self.assertEqual(papers[slug]["year"], year)
            self.assertTrue(papers[slug]["venue"].endswith(f"{year}, {volume_issue}: e{article}."))
            self.assertEqual(papers[slug]["doi"], "10.1371/journal.pcbi." + article)
        self.assertEqual(papers["c-16"]["venue_short"], "ICCV")
        self.assertTrue(papers["c-57"]["title"].endswith("Adversarial Training"))
        self.assertEqual([a["name"] for a in papers["c-57"]["authors"][-2:]],
                         ["Tiejun Huang", "Jian K. Liu"])


class PublicationArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        cls.app = create_app({"TESTING": True, "SECRET_KEY": "publication-test",
                              "DATABASE": str(Path(directory.name) / "papers.sqlite3")})
        with cls.app.app_context():
            seed_legacy()

    def setUp(self):
        self.visitor = self.app.test_client()

    def get(self, path, **params):
        response = self.visitor.get(path, query_string=params or None)
        self.assertEqual(response.status_code, 200)
        return ArchiveHTML(response)

    def test_four_filters_legacy_search_alias_and_resource_access(self):
        filters = {"venue": "aaai", "topic": "Spiking Neural Networks", "year": "2026"}
        page = self.get("/publications", search="zHANG multi-threshold", lang="en", **filters)
        self.assertEqual(page.cards, 1)
        self.assertEqual(page.selected, {"venue": "AAAI", "topic": filters["topic"]})
        self.assertEqual([b["value"] for b in page.year_buttons if b.get("aria-pressed") == "true"],
                         ["2026"])
        self.assertNotIn("1 publication", page.body)
        self.assertIn("https://github.com/faizwh/H-MT", [a["href"] for a in page.anchors])
        self.assertIn("brain-inspired-lab.github.io/images/", page.link(**{"data-paper-figure": None}))
        detail_url = next(a["href"] for a in page.anchors if urlsplit(a["href"]).path == "/publications/c-4")
        detail = self.get(detail_url)
        self.assertIn("Wenhan Zhang", detail.body)
        self.assertIn("Zhaofei Yu*", detail.body)
        member = next(a["href"] for a in detail.anchors if urlsplit(a["href"]).path == "/people/zhaofei-yu")
        self.assertIn("Generalized Threshold Optimization", self.get(member).body)
        clear_url = page.link(**{"data-clear-papers": None})
        self.assertEqual(parse_qs(urlsplit(clear_url).query), {"lang": ["en"]})
        cleared = self.get(clear_url)
        self.assertEqual(cleared.cards, 20)
        self.assertNotIn("86 publications", cleared.body)
        empty = self.get("/publications", q="no such publication", lang="zh", **filters)
        self.assertEqual(empty.cards, 0)
        self.assertIn("没有符合当前筛选条件的论文", empty.body)

    def test_search_member_names_and_short_titles_in_either_language(self):
        for language in ("en", "zh"):
            with self.subTest(language=language):
                page = self.get("/publications", q="余肇飞 H-MT", lang=language)
                self.assertEqual(page.cards, 1)
                self.assertIn("Generalized Threshold Optimization", page.body)

    def test_editorial_venue_suffix_is_a_filterable_distinction(self):
        for language in ("en", "zh"):
            with self.subTest(language=language):
                paper = self.get("/publications/c-4", lang=language)
                url = paper.link(**{"class": "paper-distinction"})
                page = self.get(url)
                self.assertEqual(page.cards, 2)
                badges = [link for link in page.anchors if link.get("class") == "paper-distinction"]
                self.assertEqual([link["href"] for link in badges], [url, url])
                self.assertNotIn("(Oral)", paper.body)
                without = self.get("/publications/j-3", lang=language)
                self.assertFalse(any(a.get("class") == "paper-distinction" for a in without.anchors))

    def test_resource_icons_follow_the_destination_and_keep_editor_captions(self):
        links = [
            ("website", "Project website", "https://example.org/", "paper-icons.svg#website"),
            ("huggingface", "Model weights", "https://huggingface.co/example/model", "paper-icons.svg#huggingface"),
            ("github", "代码", "https://github.com/example/code", "profile-links.svg#github"),
            ("document", "Preprint", "https://example.org/paper.pdf", "paper-icons.svg#document"),
            ("link", "Supplement", "https://github.com.example.org/appendix", "paper-icons.svg#link"),
        ]
        record = {"title": "Output resources fixture", "year": 2024, "venue": "Test conference",
                  "authors": [{"name": "Test author"}], "stage": "已发表",
                  "links": [{"label": label, "url": url} for _, label, url, _ in links]}
        with self.app.app_context():
            store.save_record("publications", "resources-fixture", record, "publish", 0, actor="test")
        try:
            for path, params in (("/publications/resources-fixture", {}), ("/publications", {"q": "resources fixture"})):
                page = self.get(path, lang="en", **params)
                for kind, label, url, symbol in links:
                    with self.subTest(path=path, resource=kind):
                        self.assertIn(url, [a["href"] for a in page.anchors if a.get("data-paper-resource") == kind])
                        self.assertIn(symbol, page.body)
                        self.assertIn(label if label != "代码" else "Code", page.body)
        finally:
            with self.app.app_context():
                store.save_record("publications", "resources-fixture", {}, "withdraw", 1, actor="test")

    def test_explicit_award_suffixes_get_their_own_icon_and_filter(self):
        for label in ("Best Paper", "Best Student Paper", "Honorable Mention"):
            kind = label.lower().replace(" ", "-")
            slug = "distinction-" + kind
            record = {"title": "Award fixture", "year": 2024, "venue": f"Test Conference ({label} Award)",
                      "authors": [{"name": "Test author"}], "stage": "已发表"}
            with self.app.app_context():
                store.save_record("publications", slug, record, "publish", 0, actor="test")
            try:
                for lang in ("zh", "en"):
                    with self.subTest(award=label, lang=lang):
                        detail = self.get("/publications/" + slug, lang=lang)
                        archive = self.get(detail.link(**{"data-distinction": kind}))
                        self.assertEqual(archive.cards, 1)
                        self.assertIn("paper-icons.svg#" + kind, archive.body)
                        self.assertIn("paper-icons.svg#" + kind, detail.body)
            finally:
                with self.app.app_context():
                    store.save_record("publications", slug, {}, "withdraw", 1, actor="test")

    def test_return_to_filtered_second_page_in_both_languages(self):
        filters = {"q": '"Zhaofei Yu"', "year": "2026", "venue": "ICLR",
                   "topic": "Spiking Neural Networks"}
        with patch("labsite.views.PAGE_SIZE", 1):
            for language in ("en", "zh"):
                with self.subTest(language=language):
                    page = self.get("/publications", lang=language, **filters)
                    second = page.link(rel="next")
                    self.assertEqual(parse_qs(urlsplit(second).query), {
                        key: [str(value)] for key, value in {**filters, "lang": language, "page": 2}.items()
                    })
                    page_two = self.get(second)
                    self.assertEqual(page_two.cards, 1)
                    detail = next(a["href"] for a in page_two.anchors
                                  if urlsplit(a["href"]).path.startswith("/publications/"))
                    self.assertEqual(self.get(detail).link(**{"class": "back-link"}), second)

    def test_year_submissions_keep_other_filters_and_start_on_first_page(self):
        filters = {"q": '"Zhaofei Yu"', "venue": "ICLR", "topic": "Spiking Neural Networks"}
        with patch("labsite.views.PAGE_SIZE", 1):
            for language in ("en", "zh"):
                with self.subTest(language=language):
                    page = self.get("/publications", page=2, lang=language, **filters)
                    self.assertEqual(page.search_form["method"].lower(), "get")
                    self.assertNotIn("year", page.select_names)
                    self.assertNotIn("year", page.fields)
                    self.assertEqual([b["value"] for b in page.year_buttons if "data-paper-year" in b],
                                     ["", "2026", "2025", "2024", "2023", "2022", "2021"])
                    for year in ("2026", ""):
                        page = self.get(urlsplit(page.search_form["action"]).path,
                                        **page.year_submission(year))
                        self.assertEqual(page.cards, 1)
                        self.assertEqual([b["value"] for b in page.year_buttons
                                          if b.get("aria-pressed") == "true"], [year])
                        self.assertEqual([b["value"] for b in page.year_buttons
                                          if "data-paper-year" not in b], [year])
                        detail = next(a["href"] for a in page.anchors
                                      if urlsplit(a["href"]).path.startswith("/publications/"))
                        expected = {**filters, "lang": language}
                        if year:
                            expected["year"] = year
                        self.assertEqual(parse_qs(urlsplit(detail).query),
                                         {k: [v] for k, v in expected.items()})

    def test_replacement_figures_keep_attribution_on_public_pages(self):
        for slug in ("j-34", "j-52"):
            with self.app.app_context():
                paper = store.get_record("publications", slug, public=True)["data"]
            for language in ("zh", "en"):
                with self.subTest(slug=slug, language=language):
                    caption = (paper["image_caption"] if language == "zh"
                               else paper["i18n"]["en"]["image_caption"])
                    pages = (self.get("/publications", q=paper["doi"], lang=language),
                             self.get(f"/publications/{slug}", lang=language))
                    for page in pages:
                        self.assertEqual(page.link(**{"data-paper-figure": None}), paper["image_url"])
                        self.assertIn(caption, page.body)
                        self.assertIn("https://doi.org/" + paper["doi"] + ".g001",
                                      [a["href"] for a in page.anchors])

    def test_filter_keys_survive_translated_metadata(self):
        data = {"title": "双语测试", "authors": [{"name": "Author"}], "year": 2030,
                "venue": "专刊", "venue_short": "专刊", "stage": "预印本", "topic": "神经计算",
                "i18n": {"en": {"title": "Bilingual sample", "venue": "Special issue",
                                "venue_short": "Special issue", "topic": "Neural computing"}}}
        with self.app.app_context():
            store.save_record("publications", "bilingual-fixture", data, "publish",
                              expected_revision=0, actor="test")
        try:
            for language, title in (("zh", "双语测试"), ("en", "Bilingual sample")):
                page = self.get("/publications", venue="专刊", topic="神经计算",
                                q="Special issue", lang=language)
                self.assertEqual(page.cards, 1)
                self.assertIn(title, page.body)
                self.assertEqual(page.selected, {"venue": "专刊", "topic": "神经计算"})
                self.assertIn("2021", page.older_years)
                self.assertNotIn("open", page.older_years["2021"])
                older = self.get("/publications", year="2021", lang=language)
                self.assertIn("open", older.older_years["2021"])
                self.assertEqual([b["value"] for b in older.year_buttons
                                  if b.get("aria-pressed") == "true"], ["2021"])
        finally:
            with self.app.app_context():
                store.save_record("publications", "bilingual-fixture", {}, "withdraw",
                                  expected_revision=1, actor="test")


if __name__ == "__main__":
    unittest.main()
