"""Additional trusted public editions for scholarly work.

Only a typed repository path or a reviewed, hash-pinned public edition is
downloaded. Titles, author names and publication identifiers are cross-checked
against the local work; retrieval failures remain gaps. Never redirect to a
host supplied by a PDF or article. The local cache stores redacted text only.
"""
from hashlib import sha256
from html.parser import HTMLParser
from http.client import HTTPSConnection, HTTPException
from importlib.util import find_spec
import json
import os
from pathlib import Path
import re
import ssl
import subprocess
import sys
from urllib.parse import urlsplit
from uuid import uuid4

from . import vision_papers as papers, wiki_read
from .public_papers import _doi, _text
from .research_protocol import digest, require, public_text
from .wiki_pdf import _local
from .wiki_sources import _fold, _WORK

# Secondary sources that need a manually verified mapping (older DOI-less
# papers, archival/author copies and records missing their repository ID).
# A different PDF requires a new inspection. No private or paid links.
_COPIES = {
    "W2064675550": ("Stanford · 공개 수업 자료", "https://web.stanford.edu/class/psych209/Readings/HochreiterSchmidthuber97LSTM.pdf",
                    "b0231300e5e7dc9adb1ad9c7c5b31f1e9c4ba1713a1d4fa55bdbdd75fd571052"),
    "W2113459411": ("ACL Anthology", "https://aclanthology.org/P11-1015.pdf",
                    "319e8ed97b9255ca3e929c268ff9ee7515fd0d0a218f89c40b2446325f74d1be"),
    "W3030406438": ("ACL Anthology", "https://aclanthology.org/2020.lrec-1.220.pdf",
                    "f432849725049a33bb2b57db4b2e359ec5daea34005c3de2ed658bfd3de75186"),
    "W7160133748": ("ACL Anthology", "https://aclanthology.org/2026.lrec-1.8.pdf",
                    "1e1af8aa6b6ab27930ac9e133b94ad1dcb067f67f668cf70dbf5a6b83fdc6979"),
    "W1746111881": ("ACL Anthology", "https://aclanthology.org/Q15-1021.pdf",
                    "41ce6b830d2ed7dd817584c63e92b7ff4fc24deb099db816cc9e4238b78c2bd2"),
    "W1988541692": ("Woodward · 저자 공개본", "https://static1.squarespace.com/static/54023011e4b00d99c7bb97f9/t/547b5b1fe4b0464e56d755b4/1417370399799/PoS1997.pdf",
                    "d59e1e3d31d95818013d520d12c79d19fdcb57f9c729a2db4698d8e1143401dd"),
    "W1983870751": ("CSULB · 공개 수업 자료", "https://home.csulb.edu/~cwallis/382/readings/690/recieved/hempel.studies.logic.explanation.1948.pdf",
                    "bc4c1fdb24a9e1ac075f602becdebced3f04135bd804d7322072f7ef21ff96b7"),
    "W243674950": ("Philomatica · 공개 소장본", "https://philomatica.org/wp-content/uploads/2023/03/friedman1974.pdf",
                   "bdbdf51bd816596cf5f95d3cbff8fb56ca8135b58026a957cb358ac641b08b36"),
    "W2122710056": ("UBC · 저자 공개본", "https://www.cs.ubc.ca/~rensink/publications/download/VisCog_00.02.pdf",
                    "20823c9e8bfe3df92e0c0031e06248af3d7103024e8edf0cf127b4f9fcdd3716"),
    "W2282821441": ("arXiv · 공개본", "https://arxiv.org/pdf/1602.04938",
                    "365079753571d7d14180e9796cf5d8ae53c5ef157f0a585ef8030b2a126eeccb"),
    "W3138698537": ("J-STAGE · 일본어 해설", "https://www.jstage.jst.go.jp/article/jnlp/28/1/28_292/_pdf",
                    "5ec141a01a8d9f62c80402657690ecc61a74995a82762e33bf97cb1e0df40d3d"),
    "W7152006522": ("HAL · 박사 학위 논문", "https://theses.hal.science/tel-04929211v1/file/TheseDEF_Duc_Hau_NGUYEN.pdf",
                    "8ad28c258dfe00a709f6531b42d69f632316e43dc0ac16c69d625640d75de0ca"),
}
# When a repository does not use stable PDF bytes, verify its article DOI
# in the actual body in addition to the index, title and authors.
_PMC = {"10.1093/jamia/ocu041": "PMC4457113"}
# Institutional landing pages can identify an archived paper even when a
# server declines automatic access. Do not follow redirects or bypass 403s.
_INSTITUTIONS = {
    "W3176701039": ("Dartmouth", "https://digitalcommons.dartmouth.edu/cgi/viewcontent.cgi?article=1231&context=senior_theses"),
    "W1562333460": ("Bryn Mawr", "https://repository.brynmawr.edu/cgi/viewcontent.cgi?article=1015&context=philosophy_pubs"),
    "W1986919454": ("Bryn Mawr", "https://repository.brynmawr.edu/cgi/viewcontent.cgi?article=1016&context=philosophy_pubs"),
}
_TYPED = [
    ("PubMed Central", r"pmc\.ncbi\.nlm\.nih\.gov/articles/PMC[1-9][0-9]{0,8}/"),
    ("ACL Anthology", r"aclanthology\.org/(?:[A-Z][0-9]{2}-[0-9]{4}|20[0-9]{2}\.[a-z0-9-]{1,65}\.[0-9]{1,5})\.pdf"),
    ("NeurIPS", r"proceedings\.neurips\.cc/paper_files/paper/20[0-9]{2}/file/[a-f0-9]{32}-Paper(?:-Conference)?\.pdf"),
    ("PMLR", r"proceedings\.mlr\.press/v[0-9]{1,4}/([a-z0-9_-]{1,60})/\1\.pdf"),
    ("CVF", r"openaccess\.thecvf\.com/content(?:/|_)(?:CVPR|ICCV|WACV)_?20\d\d/papers/[a-zA-Z0-9_-]{1,240}\.pdf"),
    ("arXiv · 공개본", r"arxiv\.org/pdf/[0-9]{2}(?:0[1-9]|1[0-2])\.[0-9]{4,5}"),
]
_BLANK = "[Blank PDF page]"
_MAX = 36*1024*1024
_PMC_BODY = 'class="body main-article-body"'
_UID = re.compile(r"public-(W[1-9][0-9]{0,16})")
_MAIL = re.compile(r"(?:\[[^\[\]]{1,600}\]|\{[^{}]{1,600}\}|[\w.+-]+)\s*@\s*[\w.-]+\.[A-Za-z]{2,}"
                   r"|\{[^{}]{0,240}@[^{}]{1,360}\}\.[\w.-]+\.[a-z]{2,}", re.I)


def _typed(url):
    if isinstance(url, str) and url.startswith("https://"):
        for kind, pattern in _TYPED:
            if re.fullmatch(pattern, url[8:], re.ASCII):
                return kind
    return None


def _check(node):
    require(isinstance(node, dict) and isinstance(node.get("id"), str) and _WORK.fullmatch(node["id"])
            and not node.get("is_retracted") and type(node.get("year")) is int
            and (not node.get("doi") or _doi(node["doi"]))
            and isinstance(node.get("authors"), list) and 1 <= len(node["authors"]) <= 10
            and all(isinstance(name, str) and name and name == _text(name, 100) for name in node["authors"])
            and node.get("title") and _text(node["title"], 400) == node["title"]
            and not re.match(r"\[?(?:retracted|retraction|erratum)\b", node["title"], re.I),
            "Invalid public paper identity")
    public_text(node["title"]+" "+", ".join(node["authors"]), limit=1600)


def _preprint(node):
    """A title search is a discovery hint, never sufficient for binding.

    Only a single matching arXiv record within two years can proceed to
    marker, full-title and byline checks against the actual first page.
    """
    title = node["title"]
    found = set()
    for row in papers._catalog(title[:240], True):
        if not isinstance(row, dict) or row.get("is_retracted"):
            continue
        key = papers._identifier(row)
        if (key and _fold(title) == _fold(_text(row.get("display_name"), 400))
                and type(row.get("publication_year")) is int
                and abs(row["publication_year"] - node["year"]) <= 2):
            found.add("https://arxiv.org/pdf/"+key)
    if len(found) == 1:
        url = next(iter(found))
        return url if _typed(url) else None


def _locations(node, *, online):
    """Ask only about the exact work, with a minimal public response."""
    if online is not True:
        raise PermissionError("Public discovery not approved")
    w = node["id"]
    if w in _COPIES:
        yield _COPIES[w][1]
        return
    if _doi(node.get("doi")) in _PMC:
        yield "https://pmc.ncbi.nlm.nih.gov/articles/"+_PMC[_doi(node["doi"])] + "/"
        return
    if w in _INSTITUTIONS:
        yield _INSTITUTIONS[w][1]
        return
    row = json.loads(papers._download("api.openalex.org",
        "/works/"+w+"?select=id,doi,display_name,locations,is_retracted,ids", 1024*1024, online=True))
    require(isinstance(row,dict) and row.get("id") == "https://openalex.org/"+w and not row.get("is_retracted")
            and _doi(row.get("doi")) == _doi(node.get("doi"))
            and _fold(_text(row.get("display_name"), 400)) == _fold(node["title"])
            and isinstance(row.get("locations"),list),
            "Catalogue work changed")
    found = set()
    if isinstance(row.get("ids"),dict):
        pmc = re.fullmatch(r"https?://(?:www\.)?ncbi\.nlm\.nih\.gov/pmc/articles/(?:PMC)?([1-9][0-9]{0,8})/?",
                           str(row["ids"].get("pmcid")))
        if pmc and node.get("doi"):
            url = "https://pmc.ncbi.nlm.nih.gov/articles/PMC"+pmc[1]+"/"
            found.add(url)
            yield url
    for loc in (row.get("locations") or [])[:100]:
        if not isinstance(loc,dict):
            continue
        for url in (loc.get("pdf_url"), loc.get("landing_page_url")):
            if isinstance(url, str):
                url = url.replace("http://", "https://", 1)
                m = re.fullmatch(r"https://arxiv\.org/abs/([0-9]{4}\.[0-9]{4,5})", url)
                if m:
                    url = "https://arxiv.org/pdf/"+m[1]
                if _typed(url) and url not in found:
                    found.add(url)
                    yield url
                    if len(found) >= 4:
                        return
    if node.get("year", 0) >= 1991:
        match = _preprint(node)
        if match and match not in found:
            yield match


def _repository(work, url):
    if work in _INSTITUTIONS:
        name, expected = _INSTITUTIONS[work]
        return name if url == expected else None
    if work in _COPIES:
        name, expected, _ = _COPIES[work]
        return name if url == expected else None
    return _typed(url)


def _download(work, url, *, online):
    if online is not True or not _repository(work,url):
        raise PermissionError("Unapproved repository or missing public search approval")
    import certifi
    parts = urlsplit(url)
    maximum = _MAX if work in _COPIES else papers._MAX_PDF
    conn = HTTPSConnection(parts.hostname, timeout=28, context=ssl.create_default_context(cafile=certifi.where()))
    try:
        path = parts.path + (("?" + parts.query) if parts.query else "")
        conn.request("GET", path, headers={"User-Agent":"NexusResume/1.0"})
        with conn.getresponse() as response:
            if response.status != 200:
                raise OSError(f"Repository HTTP {response.status}")
            require(response.length is None or response.length <= maximum, "Oversized publication")
            raw = response.read(maximum+1)
            require(0 < len(raw) <= maximum and not response.length, "Oversized or incomplete publication")
            return raw
    except HTTPException as exc:
        raise OSError("Public repository protocol error") from exc
    finally:
        conn.close()


class _Body(HTMLParser):
    """Preserve article body, table values and references but omit page chrome."""
    def __init__(self):
        super().__init__()
        self.skip = 0
        self.out = []
        self.line = []

    def handle_data(self, data):
        if not self.skip:
            self.line.append(data)

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "button", "nav"):
            self.skip += 1
        elif tag in ("td", "th", "br"):
            self.line.append(" ")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "button", "nav"):
            self.skip = max(0, self.skip-1)
        elif tag in ("h2","h3","h4","p","tr","li","article","section","div","figcaption"):
            line = " ".join("".join(self.line).split())
            if line:
                self.out.append(line)
            self.line = []


def _article(raw, node):
    head, boundary, body = raw.decode("utf8").partition(_PMC_BODY)
    doi = _doi(node.get("doi"))
    require(boundary and "</article>" in body and doi and doi in head.casefold()
            and _fold(node["title"]) in _fold(head.split("<h1>")[-1].split("</h1>")[0])
            and _fold(node["authors"][0].split()[-1]) in _fold(head.split("<h1>")[-1]),
            "Missing matching article DOI, author, title or full text")
    parser = _Body()
    parser.feed("<div "+_PMC_BODY+body.split("</article>",1)[0]+"</article>")
    parser.close()
    require(len(parser.out) >= 20 and "ref-list" in body and "abstract" in body[:1000]
            and len("".join(parser.out)) > 5000, "Incomplete article")
    return parser.out


# Separate parser for the large thesis and for Japanese PDFs with a CMap
# that the primary parser cannot decode. These exceptions apply only to
# reviewed PDF checksums, not arbitrary network responses.
_EXTRA_PARSER = r"""
import io, json, logging, sys
sys.path.insert(0,sys.argv[1])
logging.disable(logging.CRITICAL)
raw = sys.stdin.buffer.read()
pages = []
if sys.argv[2] == "pypdf":
    from pypdf import PdfReader
    pdf = PdfReader(io.BytesIO(raw))
    if pdf.is_encrypted or not 1 <= len(pdf.pages) <= 200:
        sys.exit(1)
    for index, p in enumerate(pdf.pages, 1):
        s = p.extract_text() or ""
        if not s.strip():
            content = p.get_contents()
            if content is None or all(op in (b"g",b"G") for _,op in content.operations):
                s = "[Blank PDF page]"
            elif index == 166 and len(pdf.pages) == 166:
                # Sole pinned thesis. Its final scanned reproduction approval
                # form carries signatures and contains no scholarly argument.
                s = "[Administrative reproduction form, signatures excluded]"
        pages.append(s)
else:
    import pypdfium2 as pdfium
    pdf = pdfium.PdfDocument(raw)
    if not 1 <= len(pdf) <= 100:
        sys.exit(1)
    for i in range(len(pdf)):
        page = pdf[i]
        text = page.get_textpage()
        pages.append(text.get_text_bounded())
        text.close()
        page.close()
    pdf.close()
if not all(0 < len(p.strip()) <= 60000 for p in pages) or sum(map(len,pages)) > 1000000:
    sys.exit(1)
sys.stdout.buffer.write(json.dumps(pages,ensure_ascii=False).encode("utf8"))
"""


def _extra(raw, reader):
    spec = find_spec(reader)
    require(spec and spec.origin, "Install "+reader+" to read this edition")
    env = {k:os.environ[k] for k in ("SYSTEMROOT","WINDIR") if k in os.environ}
    try:
        proc = subprocess.run([sys.executable, "-I", "-B", "-c", _EXTRA_PARSER,
                              str(Path(spec.origin).resolve().parent.parent), reader], env=env, timeout=45,
                              input=raw, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    except subprocess.TimeoutExpired as exc:
        raise ValueError("PDF parser timeout") from exc
    require(not proc.returncode, "Primary page text missing")
    return json.loads(proc.stdout)


def _extract(node, url, raw):
    w = node["id"]
    signature = sha256(raw).hexdigest()
    edition = _repository(w,url)
    if w in _COPIES:
        edition, pinned, hash_value = _COPIES[w]
        require(url == pinned and signature == hash_value, "Archival edition changed")
    require(edition, "Unsupported repository")
    article = edition == "PubMed Central"
    if article:
        units = _article(raw, node)
    elif w in {"W7152006522", "W3138698537"}:
        units = _extra(raw, "pypdf" if w == "W7152006522" else "pypdfium2")
    else:
        units = papers._pages(raw)
    units = [" ".join(_MAIL.sub("[contact redacted]", p).split()) for p in units]
    require(all(units) and not any(_MAIL.search(p) for p in units), "Missing page or private data")
    start = 1
    if not article:
        front = " ".join(units[:2] if w == "W7152006522" else units[:1])[:4000]
        header = _fold(re.split(r"\babstract\b", front, maxsplit=1, flags=re.I)[0])
        names = [_fold(n.split()[-1]) for n in node["authors"]]
        if w == "W3138698537":
            names = ["小林悟郎"]
        require(_fold(node["title"]) in header and all(name and name in header for name in names),
                "Public copy title or author mismatch")
        if url.startswith("https://arxiv.org/pdf/"):
            marker = re.search(r"\barXiv:\s*([0-9]{4}\.[0-9]{4,5})v[0-9]+\b", units[0], re.I)
            require(marker and marker[1] == url.rsplit("/",1)[1], "Wrong arXiv preprint")
        span = re.search(r"\b(?:pages|pp\.)\s*(\d{1,6})\s*[-–—]\s*(\d{1,6})", front, re.I)
        if span and int(span[2])-int(span[1])+1 == len(units):
            start = int(span[1])
        if w == "W3138698537":
            start = 292
        if w == "W2064675550":
            start = 1735
        if w == "W2122710056":
            start = 17
    # Physical PDF page labels where front matter or a cover changes pagination.
    doc = dict(id="public-"+w, linked_work=w, title=node["title"], author=", ".join(node["authors"]),
               year=node["year"], source=edition, edition=edition, url=url, doi=_doi(node.get("doi")) or "",
               paragraphs=units, first_page=start, page_sha256=[sha256(p.encode()).hexdigest() for p in units],
               blank_pages=[i for i,p in enumerate(units, start) if p == _BLANK],
               sha256=digest(units) if article else signature)
    if not article:
        doc["pdf_url"] = url
    return doc


def verify_public(node, doc):
    _check(node)
    w = node["id"]
    require(doc["id"] == "public-"+w and doc["linked_work"] == w and doc["year"] == node["year"]
            and doc["title"] == node["title"] and doc["author"] == ", ".join(node["authors"])
            and doc["doi"] == (_doi(node.get("doi")) or ""), "Public copy and work differ")
    return True


def _path(uid):
    require(isinstance(uid,str) and _UID.fullmatch(uid), "Bad publication ID")
    return _local(wiki_read.CACHE / (uid + ".json"))


def fetch_public(uid):
    path = _path(uid)
    require(path.is_file() and path.stat().st_size <= 6*1024*1024, "Missing or oversized publication cache")
    try:
        stored = json.loads(path.read_bytes())
        doc = stored["doc"]
        work = uid[7:]
        require(doc["id"] == uid and doc["linked_work"] == work and digest(doc) == stored["digest"],
                "Corrupt public text")
        if work in _COPIES:
            require((doc["edition"],doc["url"],doc["sha256"]) == _COPIES[work], "Wrong archival edition")
        else:
            require(doc["edition"] and _repository(work,doc["url"]) == doc["edition"], "Unsupported cached host")
        require(doc["edition"] == doc["source"] and
                (doc.get("pdf_url") == doc["url"] if doc["edition"] != "PubMed Central"
                 else not doc.get("pdf_url") and doc["sha256"] == digest(doc["paragraphs"])),
                "Incorrect source URL")
        units = doc["paragraphs"]
        require(isinstance(units,list) and 1 <= len(units) <= 2000 and
                all(isinstance(p,str) and p.strip() for p in units) and
                doc["page_sha256"] == [sha256(p.encode()).hexdigest() for p in units],
                "Incorrect page checksums")
        return doc
    except (KeyError, TypeError, RecursionError) as exc:
        raise ValueError("Invalid public copy receipt") from exc


def _cache(node, url, raw):
    """Bind downloaded bytes before admitting any text to future model calls."""
    _check(node)
    doc = _extract(node,url,raw)
    verify_public(node,doc)
    path = _path(doc["id"])
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        require(fetch_public(doc["id"]) == doc, "Existing public text differs")
    else:
        tmp = path.with_suffix("."+uuid4().hex+".tmp")
        with tmp.open("x", encoding="utf8") as stream:
            json.dump(dict(doc=doc,digest=digest(doc)),stream,ensure_ascii=False)
        tmp.rename(path)
    return doc


def resolve_public(node, *, online):
    _check(node)
    uid = "public-"+node["id"]
    if _path(uid).exists():
        doc = fetch_public(uid)
        verify_public(node,doc)
        return doc
    if online is not True:
        raise OSError("Public edition not yet cached")
    error = ValueError("No verified repository for this work")
    for url in _locations(node,online=online):
        try:
            return _cache(node, url, _download(node["id"],url,online=online))
        except PermissionError:
            raise
        except (ValueError, OSError) as exc:
            error = exc
    raise error

