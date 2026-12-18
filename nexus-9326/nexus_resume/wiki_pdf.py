"""Explicit local PDF import. Cache only redacted text, never raw files or their paths."""
from hashlib import sha256
import json
from pathlib import Path
import re
import stat
from urllib.parse import quote

from .public_papers import _doi, _text
from .research_protocol import digest, require, save
from .vision_papers import _cached, _pages


_UID = re.compile(r"upload-[a-f0-9]{64}")
_SECRETS = re.compile(
    r"(?i)\b(?:sk-[a-z0-9_-]{12,}|gh[pousr]_[a-z0-9_]{20,}|AKIA[A-Z0-9]{16})"
    r"|\bbearer\s+\S{8}|(?:api[_ -]?key|token|password|passwd|secret|authorization|x-amz-signature)"
    r"['\"]?\s*[:=]\s*\S+|-----BEGIN [\w ]*PRIVATE KEY-----|(?<![a-z])[a-z]:[\\/]|file://"
    r"|(?:^|\s)(?:\\\\|~/|/(?:home|users|root|mnt|media|private|tmp|var|etc|volumes)/)")
_MAIL = re.compile(r"[\w.+-]+\s*@\s*[\w.-]+\.\w+")


class MissingIdentifier(ValueError):
    pass


class UnsafePDF(ValueError):
    def __init__(self, page):
        super().__init__("Public papers only. Remove credentials or private paths first.")
        self.page = page


def _local(path):
    path = Path(path)
    require(".." not in path.parts and not str(path).startswith(("//", "\\\\"))
            and ":" not in str(path)[len(path.drive):], "Expected a local file path")
    path = path.absolute()
    for entry in (path, *path.parents):
        try:
            info = entry.lstat()
        except FileNotFoundError:
            continue
        require(not (stat.S_ISLNK(info.st_mode)
                     or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT),
                "Linked paths are not allowed")
    return path


def _identity(front):
    markers = set(re.findall(r"\barXiv:\s*([0-9]{2}(?:0[1-9]|1[0-2])\.[0-9]{4,5})(?:v[1-9][0-9]*)?\b",
                             front, re.I | re.ASCII))
    if markers:
        require(len(markers) == 1, "Ambiguous arXiv identifiers on the first PDF page")
        return markers.pop()
    dois = set()
    for token in re.findall(r"\b10\.\d{4,9}/[-._;()/:a-z0-9+]+", front, re.I | re.ASCII):
        value = token.rstrip(".,;")
        if value.endswith(")") and value.count(")") > value.count("("):
            value = value[:-1]
        if _doi(value):
            dois.add(_doi(value))
    if dois:
        require(len(dois) == 1, "Ambiguous DOIs on the first PDF page")
        return dois.pop()
    raise MissingIdentifier("Expected a DOI or arXiv identifier on the first PDF page")


def _safe_pages(path):
    path = _local(path)
    require(path.suffix.lower() == ".pdf", "Choose a local PDF file")
    raw = _cached(path)
    require(raw.startswith(b"%PDF-"), "Expected a PDF document")
    pages = []
    for number, page in enumerate(_pages(raw), 1):
        # A wrapped https scheme in a bibliography can resemble a Windows drive.
        page = re.sub(r"(?i)\bhttp[ \t]*\r?\n[ \t]*s://(?=[a-z0-9])", "https://", page)
        page = _MAIL.sub("[contact redacted]", page)
        if _SECRETS.search(page):
            raise UnsafePDF(number)
        pages.append(page)
    require(pages, "Unreadable or oversized PDF")
    return sha256(raw).hexdigest(), pages


def _inspect(path):
    checksum, pages = _safe_pages(path)
    return checksum, pages, _identity(pages[0])


def match_public_pdf(path, download, check_stop):
    """Match an unstamped PDF to an indexed edition, comparing every redacted page."""
    from . import citations
    from .research_protocol import public_text
    from .vision_papers import _MAX_PDF
    _, pages = _safe_pages(path)
    try:
        _identity(pages[0])
    except MissingIdentifier:
        pass
    else:
        raise ValueError("Unexpected PDF identifier")
    lead = pages[0].splitlines()[0].strip()
    require("[contact redacted]" not in lead and len(lead) <= 320, "No verified edition")
    words = citations._title(public_text(lead, limit=320)).split()[:4]
    require(len(words)>=3 and len(" ".join(words))>=12 and len(pages[0])>=300, "No verified edition")
    check_stop()
    rows, _ = citations._list("title.search:"+" ".join(words), 8, online=True)
    matches = {}
    for row in rows:
        node = citations._node(row)
        uid = node and node.get("arxiv_id")
        if node and not uid and node["doi"].startswith("10.48550/arxiv."):
            uid = node["doi"].split("/",1)[1].removeprefix("arxiv.")
        if uid and re.fullmatch(r"[0-9]{2}(?:0[1-9]|1[0-2])\.[0-9]{4,5}",uid):
            matches[node["id"]] = uid
    require(0<len(matches)<=2, "No verified edition")
    def normalize(text):
        return " ".join(text.split())
    check = [normalize(p) for p in pages]
    candidate = path.with_name("verified-arxiv.pdf")
    found = []
    for uid in matches.values():
        for version in ("v1",""):
            check_stop()
            try:
                raw = download("arxiv.org", "/pdf/"+uid+version, _MAX_PDF, online=True)
                require(0<len(raw)<=_MAX_PDF, "Invalid arXiv PDF")
                candidate.write_bytes(raw)
                _, public, ident = _inspect(candidate)
            except (ValueError, OSError):
                continue
            marker = re.compile(r"\barXiv:\s*"+re.escape(uid)+(version or r"v[1-9]\d*")
                                +r"\s*(?:\[[\w.-]+\]\s*)?(?:\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4})?\s*$",re.I)
            if ident!=uid or len(public)!=len(pages) or not marker.search(public[0]):
                continue
            public[0] = marker.sub("", public[0])
            if [normalize(p) for p in public] == check:
                found.append((uid, raw))
                break
    require(len(found)==1, "No verified edition")
    check_stop()
    return found[0]


def identify_pdf(path: Path) -> str:
    """Only this public identifier may be used to look up the seed work."""
    return _inspect(path)[2]


def _metadata(raw_hash, identifier, node):
    require(isinstance(node, dict) and re.fullmatch(r"W[1-9]\d{0,16}", str(node.get("id"))),
            "Expected an indexed seed work")
    doi = _doi(node.get("doi")) or ""
    is_arxiv = not identifier.startswith("10.")
    if is_arxiv:
        require(doi == "10.48550/arxiv." + identifier or node.get("arxiv_id") == identifier,
                "The arXiv record does not match the seed")
    else:
        require(identifier == doi, "The DOI does not match the seed")
    title = _text(node.get("title"), 400)
    authors = node.get("authors", [])
    require(isinstance(authors, list), "Invalid author metadata")
    author = ", ".join(_text(name, 90) for name in authors[:10])
    require(title and not _MAIL.search(title + " " + author) and not _SECRETS.search(title + " " + author),
            "Invalid public metadata")
    year = node.get("year")
    require(year is None or type(year) is int and 1000 <= year <= 9999, "Invalid year")
    url = ("https://arxiv.org/abs/" + identifier if is_arxiv else "https://doi.org/" + quote(doi, safe="/"))
    return dict(id="upload-" + raw_hash, linked_work=node["id"], title=title, author=author, year=year,
                source="사용자 제공 공개 논문 PDF · OpenAlex", doi=doi, url=url,
                pdf_url="https://arxiv.org/pdf/" + identifier if is_arxiv else url)


def ingest_pdf(path: Path, graph: dict, folder: Path, *, approved: bool) -> dict:
    """Bind page-one identity to the selected seed before writing any local receipt."""
    if approved is not True:
        raise PermissionError("Explicit approval for this public PDF is required")
    raw_hash, pages, identifier = _inspect(path)
    matches = [n for n in graph.get("nodes", []) if n.get("id") == graph.get("seed")]
    require(len(matches) == 1, "A unique seed work is required")
    meta = _metadata(raw_hash, identifier, matches[0])
    doc = dict(meta, sha256=raw_hash, first_page=1, paragraphs=pages)
    return store_pdf(doc, folder)


def store_pdf(doc, folder):
    meta = {k:v for k,v in doc.items() if k not in ("sha256", "first_page", "paragraphs")}
    require(_UID.fullmatch(meta["id"]) and meta["id"] == "upload-" + doc["sha256"], "Invalid PDF identity")
    target = _local(Path(folder) / (meta["id"] + ".json"))
    if target.exists():
        require(fetch_pdf(meta["id"], folder) == doc, "Cached PDF metadata changed")
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        save(target, dict(doc=doc, digest=digest(doc)))
    return meta


def fetch_pdf(uid: str, folder: Path) -> dict:
    """Offline only. Recheck content and identity without reading any embedded URLs."""
    require(isinstance(uid, str) and _UID.fullmatch(uid), "Invalid local paper identifier")
    path = _local(Path(folder) / (uid + ".json"))
    require(path.is_file() and path.stat().st_size <= 4 * 1024 * 1024, "Missing or oversized local paper")
    stored = json.loads(path.read_bytes())
    doc = stored["doc"]
    require(stored["digest"] == digest(doc) and doc["id"] == uid and doc["sha256"] == uid[7:]
            and doc["first_page"] == 1, "Changed PDF text or evidence")
    pages = doc["paragraphs"]
    require(isinstance(pages, list) and 1 <= len(pages) <= 100 and all(
        isinstance(p, str) and p.strip() and not _SECRETS.search(p) and not _MAIL.search(p) for p in pages),
        "Invalid PDF pages")
    identifier = _identity(pages[0])
    if identifier.startswith("10."):
        url = "https://doi.org/" + quote(identifier, safe="/")
        require(identifier == doc["doi"] and doc["url"] == doc["pdf_url"] == url, "Changed DOI")
    else:
        require(doc["url"] == "https://arxiv.org/abs/" + identifier
                and doc["pdf_url"] == "https://arxiv.org/pdf/" + identifier, "Changed arXiv record")
    return doc
