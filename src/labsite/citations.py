"""Export editorial publication metadata as a UTF-8 BibTeX entry."""

import re
from urllib.parse import quote

from .schema import normalize_doi


JOURNAL_NAMES = {"patterns", "patterns (cell press)", "neural computation", "neural networks",
                 "tpami", "nature", "nature communications", "science advances"}
CONFERENCE_NAMES = {"aaai", "acm mm", "cvpr", "eccv", "iccv", "iclr", "icml", "ijcai", "neurips"}
VENUE_YEAR = re.compile(r"^(?P<name>.+?)[.,]\s*(?P<year>(?:19|20)\d{2})\b(?P<details>.*)$")
VOLUME_LOCATOR = re.compile(r"(?P<volume>\d+)(?:\((?P<issue>[^()]+)\))?\s*:\s*(?P<locator>[\w–—-]+)")
PAGE_RANGE = re.compile(r"(\d+)\s*[-–—]+\s*(\d+)")
PAPER_LABELS = {"原文", "论文", "预印本", "出版社", "全文", "paper", "full text", "pdf", "preprint", "arxiv"}
TEX_ESCAPE = str.maketrans({
    "\\": r"{\textbackslash}", "{": r"{\textbraceleft}", "}": r"{\textbraceright}",
    "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
    "~": r"{\textasciitilde}", "^": r"{\textasciicircum}",
})


def _text(value):
    return " ".join(str(value).split()).translate(TEX_ESCAPE)


def _venue_fields(data):
    venue = " ".join(data.get("venue", "").split())
    source = VENUE_YEAR.fullmatch(venue)
    name = source["name"] if source else venue
    tail = source["details"].strip(" .,;:") if source else ""
    volume = VOLUME_LOCATOR.fullmatch(tail)
    if data.get("stage") == "预印本":
        return "misc", {"howpublished": _text(venue)}
    if re.search(r"\b(?:conference|symposium|workshop)\b", name, re.I) or name.casefold() in CONFERENCE_NAMES:
        fields = {"booktitle": _text(name)}
        pages = PAGE_RANGE.fullmatch(re.sub(r"^pp?\.\s*", "", tail, flags=re.I))
        if pages:
            fields["pages"] = "--".join(pages.groups())
        elif tail:
            fields["note"] = _text(tail.strip("()"))
        return "inproceedings", fields
    if volume or re.search(r"\b(?:journal|transactions)\b", name, re.I) or name.casefold() in JOURNAL_NAMES:
        fields = {"journal": _text(name)}
        if volume:
            locator = volume["locator"]
            fields.update(volume=volume["volume"], number=_text(volume["issue"] or ""))
            pages = PAGE_RANGE.fullmatch(locator)
            if pages:
                fields["pages"] = "--".join(pages.groups())
            else:
                # A lone locator is printed verbatim by standard BibTeX styles.
                fields["pages"] = _text(locator)
        elif tail:
            fields["note"] = _text(tail)
        return "article", fields
    return "misc", {"howpublished": _text(venue)}


def bibtex_entry(record, resources):
    data = record["data"]
    kind, venue = _venue_fields(data)
    names = [re.sub(r"[\s*†‡]+$", "", author["name"]) for author in data.get("authors", [])]
    fields = {"author": " and ".join(_text(name) for name in names if name),
              "title": "{" + _text(data["title"]) + "}",
              **venue, "year": str(data["year"])}
    doi = normalize_doi(data.get("doi"))
    article_url = next((item["url"] for item in resources if item["label"].strip().casefold() in PAPER_LABELS), "")
    if doi:
        fields["doi"] = quote(doi, safe="/():;._-")
        article_url = article_url or "https://doi.org/" + fields["doi"]
    if article_url:
        fields["url"] = quote(article_url, safe=":/?#[]@!$&'()*+,;=%~-._")
    slug = record["slug"]
    key = slug if slug.isascii() else "u:" + slug.encode("punycode").decode("ascii")
    values = [f"  {field} = {{{value}}}" for field, value in fields.items() if value]
    return f"@{kind}{{brainlab:{key},\n" + ",\n".join(values) + "\n}\n"
