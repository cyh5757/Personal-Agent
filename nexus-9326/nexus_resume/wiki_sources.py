"""Resolve a graph work to a verified edition. Never follow a URL from a graph.

The candidate IDs are planning hints. Once fetched, retain doc["id"] for
wiki_read.fetch. AccessON assigns its article number on the publisher issue page.
"""
from hashlib import sha256
import json
from pathlib import Path
import re
import unicodedata

from . import kj_search as journal, vision_papers as arxiv, wiki_read
from .korean_papers import search_korean
from .public_papers import _doi, _text
from .research_protocol import digest, require, save
from .wiki_pdf import _local

_KOREAN = {r["doi"]: r for r in search_korean("윤동주")}
_PREFIX = "10.48550/arxiv."
_WORK = re.compile(r"W[1-9][0-9]{0,16}")
_JOURNAL_ID = re.compile(r"open-kj-[1-9][0-9]{0,7}")
_ACL_DOI = "10.18653/v1/"
_ACL_ID = re.compile(r"(?:[a-z][0-9]{2}-[0-9]{4}|20[0-9]{2}\.[a-z0-9][a-z0-9-]{0,64}\.[0-9]{1,5})")


def _acl_record(doi, title, authors):
    key = doi.removeprefix(_ACL_DOI)
    require(doi.startswith(_ACL_DOI) and _ACL_ID.fullmatch(key), "Invalid Anthology DOI")
    require(isinstance(title, str) and title and isinstance(authors, list) and 1 <= len(authors) <= 10
            and all(isinstance(n, str) and n and _text(n, 90) == n for n in authors)
            and "@" not in title + "".join(authors) and _text(title, 300) == title,
            "Invalid Anthology record")
    code = key.upper() if key[0].isalpha() else key
    year = int(key[:4]) if key[0].isdigit() else int(key[1:3]) + (1900 if int(key[1:3]) >= 60 else 2000)
    base = "https://aclanthology.org/" + code
    return dict(id="acl-" + key, title=title, author=", ".join(authors), authors=authors, year=year,
                doi=doi, url=base + "/", pdf_url=base + ".pdf", source="ACL Anthology · OpenAlex")


def _fold(text):
    return "".join(c for c in unicodedata.normalize("NFKD", text.casefold()) if c.isalnum())


def _acl_pages(raw, record):
    pages = arxiv._pages(raw)
    # Braced lists such as {name@dept,coauthor@lab}.university.edu.
    pages = [re.sub(r"\{[^{}]{0,240}@[^{}]{1,360}\}\.[\w.-]+\.[a-z]{2,}", "[contact redacted]", p,
                    flags=re.I) for p in pages]
    front = pages[0][:3000]
    header = re.split(r"\n\s*Abstract\b", front, maxsplit=1, flags=re.I)[0]
    _, match, byline = _fold(header).partition(_fold(record["title"]))
    require(match, "Missing Anthology title on first page")
    # OpenAlex often omits middle initials. Match given and family names in the byline.
    for author in record["authors"]:
        parts = author.split()
        first, last = _fold(parts[0]), _fold(parts[-1])
        require(first and last and (_fold(author) in byline or
                len(parts) > 1 and re.search(re.escape(first) + r"[a-z]{0,3}" + re.escape(last), byline)),
                "Missing Anthology author on first page")
    require(not any(re.search(r"@\s*[\w.-]+\.[a-z]{2,}", p, re.I) for p in pages),
            "Unredacted contact in paper")
    span = re.search(r"\bpages\s+(\d{1,6})\s*[-–—]\s*(\d{1,6})", front[:600], re.I)
    start = int(span[1]) if span and int(span[2]) - int(span[1]) + 1 == len(pages) else 1
    return dict(record, sha256=sha256(raw).hexdigest(), paragraphs=pages, first_page=start,
                last_page=start + len(pages) - 1, page_sha256=[sha256(p.encode()).hexdigest() for p in pages])


def fetch_acl(uid: str, folder: Path) -> dict:
    """Reopen a locally verified ACL edition. No network lookup is performed."""
    require(isinstance(uid, str) and uid.startswith("acl-") and _ACL_ID.fullmatch(uid[4:]),
            "Invalid Anthology identifier")
    pdf = _local(Path(folder) / (uid + ".pdf"))
    receipt = _local(Path(folder) / (uid + ".json"))
    require(receipt.is_file() and receipt.stat().st_size <= 16384, "Missing Anthology receipt")
    try:
        stored = json.loads(receipt.read_bytes())
        record = stored["paper"]
        expected = _acl_record(_ACL_DOI + uid[4:], record["title"], record["authors"])
        raw = arxiv._cached(pdf)
        require(record == expected and stored["digest"] == digest(record)
                and sha256(raw).hexdigest() == stored["sha256"], "Anthology receipt or PDF changed")
    except (KeyError, TypeError, RecursionError) as exc:
        raise ValueError("Invalid Anthology receipt") from exc
    return _acl_pages(raw, expected)


def _fetch_acl(record, online):
    uid = record["id"]
    folder = wiki_read.CACHE
    pdf = _local(folder / (uid + ".pdf"))
    receipt = _local(folder / (uid + ".json"))
    expected = _acl_record(record["doi"], record["title"], record["authors"])
    if pdf.exists() or receipt.exists():
        doc = fetch_acl(uid, folder)
        require(all(doc[k] == v for k, v in expected.items()), "Anthology and index disagree")
        return doc
    if online is not True:
        raise OSError("No verified Anthology PDF cached for this DOI")
    raw = arxiv._download("aclanthology.org", expected["pdf_url"].removeprefix("https://aclanthology.org"),
                          arxiv._MAX_PDF, online=online)
    doc = _acl_pages(raw, expected)
    folder.mkdir(parents=True, exist_ok=True)
    arxiv._cache_write(pdf, raw)
    save(receipt, dict(paper=expected, digest=digest(expected), sha256=doc["sha256"]))
    return doc


def _descriptor(node):
    if not isinstance(node, dict) or node.get("is_retracted"):
        return None
    work = node.get("id")
    title = _text(node.get("title"), 300)
    if not (isinstance(work, str) and _WORK.fullmatch(work) and title):
        return None
    if re.match(r"\[?(?:retracted|retraction|erratum)\b", title, re.I):
        return None
    doi = _doi(node.get("doi")) or ""
    if node.get("doi") and not doi:
        return None
    authors = node.get("authors")
    names = [_text(n, 90) for n in authors[:10]] if isinstance(authors, list) else []
    author = ", ".join(filter(None, names))
    if "@" in author + title:
        return None
    if doi.startswith(_ACL_DOI):
        try:
            return dict(_acl_record(doi, title, names), linked_work=work, kind="acl")
        except ValueError:
            return None
    if doi in _KOREAN:
        return dict(_KOREAN[doi], linked_work=work, kind="kj")
    issue = journal._issue({"doi": doi})
    if issue:
        return dict(id="kj-doi-" + doi.split("kj.")[1].replace(".", "-"), kind="open-kj",
                    linked_work=work, title=title, author=author, year=int(doi.split(".")[2]),
                    doi=doi, url="https://doi.org/" + doi, source="Korea Journal · OpenAlex / AccessON")

    key = node.get("arxiv_id")
    if doi.startswith(_PREFIX):
        supplied = doi[len(_PREFIX):]
        if key and (not isinstance(key, str) or key.lower() != supplied):
            return None
        key = key or supplied
    # The verified local pin can also resolve old OpenAlex snapshots lacking locations.
    if doi == "10.1109/cvpr.2016.90" and title.casefold() == arxiv._TITLE.casefold():
        if key and key != arxiv._RESNET:
            return None
        key = arxiv._RESNET
    if not isinstance(key, str) or not re.fullmatch(arxiv._ARXIV, key, re.ASCII):
        return None
    year = node.get("year")
    if type(year) is not int or not 1000 <= year <= 9999:
        # arXiv identifiers encode the year and month of first submission.
        yy = int(key.split("/")[-1][:2])
        year = (1900 if yy >= 91 else 2000) + yy
    return dict(arxiv._entry(key, title, year, "OpenAlex / arXiv"), id="arxiv-" + key, kind="arxiv",
                arxiv_id=key, linked_work=work, author=author, doi=_PREFIX + key.lower())


def candidates(graph: dict) -> dict:
    """Plan across every hop without network calls, file access or cache mutations."""
    out = {}
    for node in graph["nodes"]:
        record = _descriptor(node)
        if record:
            out[record["linked_work"]] = record
    return out


def _cached_journal_id(doi):
    """Locate a previous issue resolution. fetch_journal rechecks identity and bytes."""
    folder = wiki_read.CACHE
    require(not folder.is_symlink(), "Linked journal cache")
    for receipt in sorted(folder.glob("open-kj-*.json")):
        if (not _JOURNAL_ID.fullmatch(receipt.stem) or receipt.is_symlink()
                or not receipt.is_file() or receipt.stat().st_size > 16384):
            continue
        try:
            paper = json.loads(receipt.read_bytes())["paper"]
            if paper["doi"] == doi and paper["id"] == receipt.stem:
                return receipt.stem
        except (TypeError, ValueError, KeyError, RecursionError):
            continue
    return None


def _journal_id(record, online):
    doi = record["doi"]
    found = _cached_journal_id(doi)
    if found:
        return found
    if online is not True:
        raise OSError("No verified AccessON article cached for this DOI")
    row = dict(doi=doi, authorships=[dict(author=dict(display_name=record["author"]))])
    info = journal._issue(row)
    # Both the host and the issue path are derived from fixed policy and numeric DOI fields.
    raw = journal._download(journal._HOST, info[0], 2 * 1024 * 1024, online=online)
    hit = journal._resolve(raw.decode("utf8"), info, row)
    require(hit and hit["doi"] == doi, "Missing publisher-confirmed article and PDF")
    journal._SELECTED[hit["id"]] = hit
    return hit["id"]


def fetch_work(node: dict, *, online: bool) -> dict:
    """Use the same full-text checks and durable receipts as the offline reviewer."""
    record = _descriptor(node)
    require(record, "No supported public full text for this work")
    uid = record["id"]
    if record["kind"] == "acl":
        return _fetch_acl(record, online)
    if record["kind"] == "open-kj":
        uid = _journal_id(record, online)
    elif record["kind"] == "arxiv" and online is True:
        key = record["arxiv_id"]
        # A resolved OpenAlex work is already a discovery. No title-based substitution.
        arxiv._candidates[key] = arxiv._entry(key, record["title"], record["year"], record["source"])
    doc = wiki_read.fetch(uid, online=online is True)
    require(doc["id"] == uid and _doi(doc.get("doi")) == record["doi"], "Full text identity changed")
    return doc
