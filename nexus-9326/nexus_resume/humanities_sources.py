"""Curated access to public JASNA Persuasions On-Line research articles.

Article paragraphs are for local reading. Cite the source URL and paragraph
number in exports. Do not copy the cache into distributable research packages.
"""
from hashlib import sha256
from html.parser import HTMLParser
from http.client import HTTPSConnection, HTTPException
import json
from pathlib import Path
import re

_HOST = "www.jasna.org"
_BASE = "/publications-2/persuasions-online/"
_LIMIT = 512 * 1024
# Article IDs are identifiers, never caller-supplied request paths.
_CATALOG = {
    "freund": ("volume-45-no-1", "Corresponding Fictions: Elizabeth Bennet’s Letters",
               "Mia Barzilay Freund", 2024,
               "letter writing reading rereading epistolary elizabeth bennet darcy gardiner correspondence"),
    "makin": ("volume-45-no-1", "The Friendship of Marriage: Aristotle, Wollstonecraft, and "
              "Charity Itself in Austen’s Pride and Prejudice", "Mark Makin", 2024,
              "letter reading rereading elizabeth bennet darcy judgment charity self examination ethics "
              "gratitude friendship marriage aristotle wollstonecraft religion"),
    "hall": ("volume-44-no-1", "Entail, Elopement, and Marriage Law in Pride and Prejudice",
             "Lynda Hall", 2023, "marriage law entail inheritance elopement lydia wickham property legal"),
    "wells": ("volume-44-no-1", "Pride and Prejudice through American Eyes", "Juliette Wells", 2023,
              "america american reception readership history adaptation publication"),
    "white-smith": ("vol37no1", "Discerning Voice through Austen Said: Free Indirect Discourse, Coding, "
                    "and Interpretive (Un)Certainty", "Laura Mooneyham White and Carmen Smith", 2016,
                    "free indirect discourse voice narration narrator coding digital humanities distant"),
}
# Snapshot of normalized body paragraphs. A new edition requires explicit review.
_BODY_HASH = {
    "freund": "e4826814342ad50027267e9e7322a9362b11fb6be109dfdffe8aebdafbe54071",
    "makin": "55ca405b0a326419f08d25c99cca25823ffeed2a53a58fa761a274ef6e20a9e2",
    "hall": "ed1330327229b49e3f1699ac5a0e7e8ac0288b02106ad52d0cfe94421c164d33",
    "wells": "6482254d7aca3937785240d1e1ec363cc09fc26375316c1102813cf99628eadf",
    "white-smith": "c3a2b0a971ec373bd4cf0446dc8031fe03892183a78879d24ab654c75555de06",
}
_KOREAN = {
    "오스틴": "austen", "오스텐": "austen", "오만과편견": "pride prejudice",
    "엘리자베스": "elizabeth", "엘리자벳": "elizabeth", "다아시": "darcy", "다시씨": "darcy",
    "편지": "letter", "서간": "epistolary", "재독": "rereading", "다시읽": "rereading",
    "자기인식": "self examination", "자기성찰": "self examination", "판단": "judgment",
    "우정": "friendship", "결혼": "marriage", "상속": "inheritance", "미국": "american",
    "자유간접": "free indirect discourse", "화자": "narrator", "디지털인문": "digital humanities",
}


def _metadata(key):
    if type(key) is not str or key not in _CATALOG:
        raise ValueError("Choose a catalogued humanities paper ID")
    volume, title, author, year, _ = _CATALOG[key]
    return dict(id=key, title=title, author=author, year=year,
                url=f"https://{_HOST}{_BASE}{volume}/{key}/", source="JASNA Persuasions On-Line")


def search_humanities(query: str) -> list[dict]:
    """Rank by English/Korean topic, work and author across the curated journal shelf."""
    if type(query) is not str or not query.strip() or len(query) > 1200:
        raise ValueError("Expected short humanities keywords")
    text = "".join(query.split())
    words = set(re.findall("[a-z]+", query.casefold())) - {"and"}
    for keyword, translations in _KOREAN.items():
        if keyword in text:
            words.update(translations.split())
    if "letters" in words:
        words.add("letter")
    if "judgement" in words:
        words.add("judgment")
    common = len(words & {"austen", "pride", "prejudice"})
    ranked = []
    for key, (_, title, author, _, topics) in _CATALOG.items():
        tags = set(topics.split()) | set(re.findall("[a-z]+", author.casefold()))
        score = (len(words & tags) * 3 + len(words & tags & set(re.findall("[a-z]+", title.casefold()))))
        if common or score:
            ranked.append((score, _metadata(key)))
    return [record for _, record in sorted(ranked, key=lambda pair: -pair[0])]


def _clean(text):
    return " ".join(text.split())


class _Article(HTMLParser):
    """Read prose and block quotations in the journal's article text container."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.authors = []
        self.paragraphs = []
        self.depth = 0
        self.stop = False
        self.skip = None
        self.field = None
        self.buffer = []

    def handle_starttag(self, tag, attrs):
        if self.stop or self.skip:
            return
        classes = (dict(attrs).get("class") or "").split()
        if tag in ("script", "style", "sup", "noscript"):
            self.skip = tag
        elif tag == "h2" and "publication-article-title" in classes:
            self.field, self.buffer = "title", []
        elif tag == "span" and "author-name" in classes:
            self.field, self.buffer = "author", []
        elif tag == "div" and (self.depth or "publication-article-text" in classes):
            self.depth += 1
        elif self.depth:
            if "notes-title" in classes:
                self.stop = True
            elif tag == "p":
                self.field, self.buffer = "paragraph", []
            elif tag == "br":
                self.buffer.append(" ")

    def handle_data(self, data):
        if self.stop or self.skip:
            return
        if self.depth and _clean(data).casefold() in {"notes", "works cited", "bibliography", "references"}:
            self.stop = True
        elif self.field:
            self.buffer.append(data)

    def handle_endtag(self, tag):
        if self.skip or self.stop:
            if self.skip == tag:
                self.skip = None
            return
        if tag == "div" and self.depth:
            self.depth -= 1
            if not self.depth:
                self.stop = True
            return
        if (tag, self.field) not in {("h2", "title"), ("span", "author"), ("p", "paragraph")}:
            return
        text = _clean("".join(self.buffer))
        if self.field == "title":
            self.title = text
        elif self.field == "author":
            self.authors.append(text)
        elif text:
            self.paragraphs.append(text)
        self.field, self.buffer = None, []


def _download(key):
    meta = _metadata(key)
    conn = HTTPSConnection(_HOST, timeout=15)
    try:
        conn.request("GET", meta["url"].removeprefix(f"https://{_HOST}"),
                     headers={"Accept": "text/html", "User-Agent": "NexusResume/1.0"})
        with conn.getresponse() as response:
            if response.status != 200 or response.headers.get_content_type() != "text/html":
                raise OSError("JASNA article not available as HTML")
            raw = response.read(_LIMIT + 1)
            if len(raw) > _LIMIT or response.length:
                raise ValueError("Oversized or incomplete article")
    except HTTPException as exc:
        raise OSError("JASNA transport failed") from exc
    finally:
        conn.close()
    doc = _Article()
    doc.feed(raw.decode("utf-8-sig"))
    doc.close()
    if (not doc.stop or doc.title != meta["title"] or " and ".join(doc.authors) != meta["author"]):
        raise ValueError(f"Unexpected JASNA article identity or layout ({key})")
    return doc.paragraphs


def _record(key, paragraphs):
    if not isinstance(paragraphs, list) or not 5 <= len(paragraphs) <= 500 or any(
            not isinstance(p, str) or not p or p != _clean(p) or len(p) > 15000 or "@" in p
            or "mailto:" in p.casefold() for p in paragraphs):
        raise ValueError("Incomplete or unsuitable article text")
    body = "\n\n".join(paragraphs).encode()
    if not 3000 <= len(body) <= _LIMIT:
        raise ValueError("Article size out of bounds")
    digest = sha256(body).hexdigest()
    if digest != _BODY_HASH[key]:
        raise ValueError("Unexpected article revision or changed cache")
    return dict(_metadata(key), sha256=digest, paragraphs=paragraphs)


def fetch_humanities(paper_id: str, folder: Path, *, online: bool) -> dict:
    """Use a validated local copy or explicitly authorized journal read."""
    _metadata(paper_id)
    folder = Path(folder)
    target = folder / f"{paper_id}.json"
    if folder.is_symlink() or target.is_symlink():
        raise ValueError("Linked cache paths are forbidden")
    if target.exists():
        if not target.is_file() or target.stat().st_size > _LIMIT:
            raise ValueError("Invalid cache entry")
        data = json.loads(target.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or data != _record(paper_id, data.get("paragraphs")):
            raise ValueError("Cached humanities paper changed")
        return data
    if online is not True:
        raise PermissionError("Reading a new paper requires public network approval")
    record = _record(paper_id, _download(paper_id))
    folder.mkdir(parents=True, exist_ok=True)
    with target.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(record, out, ensure_ascii=False, indent=2)
    return record
