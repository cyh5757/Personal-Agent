"""Discover arXiv papers via OpenAlex, then verify and read local PDF pages.

Catalog links are identifiers, never request destinations. Only search hits, a
known pinned paper and previously validated local papers can be opened. Paper
text is untrusted data; do not execute code in it or publish the complete text.
"""
from hashlib import sha256
from http.client import HTTPSConnection, HTTPException
from importlib.util import find_spec
import json
import os
from pathlib import Path
import re
import ssl
import subprocess
import sys
from urllib.parse import urlencode

from .public_papers import _text, _validate_query
from .research_protocol import public_text

_MAX_PDF = 16 * 1024 * 1024
_MAX_SEARCH = 1024 * 1024
_ARXIV = (r"(?:\d{2}(?:0[1-9]|1[0-2])\.\d{4,5}|"
          r"[a-z][a-z-]{0,20}(?:\.[A-Za-z-]{1,12})?/\d{2}(?:0[1-9]|1[0-2])\d{3})")
_RESNET = "1512.03385"
_TITLE = "Deep Residual Learning for Image Recognition"
_PIN = "1e0651b6810ecba34a3dbc5b5b0209226f889004607c1f203540a48d64e5a93a"
# This is a process-local search cache, not an authorization between users.
# The calling graph must also bind any choice to its own search receipts.
_candidates = {}


def _download(host, path, maximum, *, online):
    if online is not True:
        raise PermissionError("Online public paper access not authorized")
    if host not in {"arxiv.org", "api.openalex.org", "www.accesson.kr", "aclanthology.org"}:
        raise PermissionError("Unapproved source")
    import certifi

    conn = HTTPSConnection(host, timeout=18, context=ssl.create_default_context(cafile=certifi.where()))
    try:
        conn.request("GET", path, headers={"User-Agent": "NexusResume/1.0"})
        with conn.getresponse() as response:
            if response.status != 200:
                raise OSError(f"Paper source HTTP {response.status}")
            if response.length is not None and response.length > maximum:
                raise ValueError("Oversized response")
            content = response.read(maximum + 1)
            if len(content) > maximum or response.length:
                raise ValueError("Oversized or incomplete response")
            return content
    except HTTPException as exc:
        raise OSError("Paper source protocol error") from exc
    finally:
        conn.close()


def _catalog(query, online):
    params = {"search": query, "filter": "locations.source.id:s4306400194",
              "per_page": 15, "select": "display_name,locations,is_retracted,publication_year"}
    exact = re.fullmatch(rf"(?:arxiv:\s*)?({_ARXIV})", query.strip(), re.I | re.ASCII)
    if exact:
        del params["search"]
        params["filter"] = "doi:10.48550/arxiv." + exact[1]
    raw = _download("api.openalex.org", "/works?" + urlencode(params), _MAX_SEARCH, online=online)
    rows = json.loads(raw)["results"]
    if not isinstance(rows, list):
        raise ValueError("Invalid OpenAlex response")
    if exact:
        return [r for r in rows[:15] if isinstance(r, dict) and _identifier(r) == exact[1]]
    return rows[:15]


def _identifier(row):
    locations = row.get("locations")
    if isinstance(locations, list):
        for place in locations:
            if not isinstance(place, dict):
                continue
            for key in ("landing_page_url", "pdf_url"):
                url = place.get(key)
                if isinstance(url, str):
                    match = re.fullmatch(rf"https?://(?:www\.)?arxiv\.org/(?:abs|pdf)/({_ARXIV})"
                                         r"(?:v[1-9][0-9]*)?(?:\.pdf)?", url, re.ASCII)
                    if match:
                        return match[1]
    return None


def _entry(uid, title, year, source):
    return dict(id=uid, title=title, year=year, url=f"https://arxiv.org/abs/{uid}",
                pdf_url=f"https://arxiv.org/pdf/{uid}", source=source)


def search_fulltext(query: str, *, online: bool) -> list[dict]:
    """Find up to eight candidates with validated arXiv locations, never arbitrary URLs."""
    _validate_query(query, online=online)
    public_text(query, limit=240)
    # Canonical title query also supports common aliases not present in the title.
    related = bool(re.search(r"res[- ]?net|residual (?:learning|network)|잔차(?:\s*학습|\s*연결|\s*신경망)?"
                             r"|레즈넷|레스넷|1512\.03385", query, re.I))
    search = _TITLE if related and not query.isascii() else query
    down = False
    try:
        rows = _catalog(search, online)
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as exc:
        if not related:
            raise OSError("Paper index unavailable") from exc
        rows, down = [], True
    entries, excluded = {}, set()
    for row in rows:
        if not isinstance(row, dict):
            continue
        uid = _identifier(row)
        if not uid:
            continue
        title = _text(row.get("display_name"), 300)
        if row.get("is_retracted") or re.match(r"retract(?:ed|ion)\b", title, re.I):
            excluded.add(uid)
        elif title and type(row.get("publication_year")) is int:
            entries.setdefault(uid, _entry(uid, title, row["publication_year"], "OpenAlex / arXiv"))
    if related and _RESNET not in excluded:
        item = entries.pop(_RESNET, None)
        pinned = _entry(_RESNET, _TITLE, 2015, "OpenAlex / arXiv" if item else "arXiv (pinned)")
        if down:
            pinned["unavailable_sources"] = ["OpenAlex"]
        entries = {_RESNET: pinned, **entries}
    for uid in excluded:
        entries.pop(uid, None)
    result = list(entries.values())[:8]
    for uid in excluded:
        _candidates.pop(uid, None)
    _candidates.update({item["id"]: dict(item) for item in result})
    return result


# A separate, isolated interpreter bounds parser runtime. Only the trusted pypdf
# package path is passed in. Inputs are bytes on stdin, never scripts or paths.
_PARSER = r"""
import io, json, logging, sys
sys.path.insert(0, sys.argv[1])
from pypdf import PdfReader
logging.disable(logging.CRITICAL)
pdf = PdfReader(io.BytesIO(sys.stdin.buffer.read()))
if pdf.is_encrypted or not 1 <= len(pdf.pages) <= 100:
    sys.exit(1)
pages = []
total = 0
for page in pdf.pages:
    text = page.extract_text() or ""
    total += len(text)
    if len(text) > 60000 or total > 600000:
        sys.exit(1)
    pages.append(text)
sys.stdout.buffer.write(json.dumps(pages, ensure_ascii=False).encode("utf8"))
"""
_MAIL = re.compile(r"(?:\{[^{}]{1,600}\}|[\w.+-]+)\s*@\s*[\w.-]+\.[A-Za-z]{2,}")


def _pages(raw):
    if not raw.startswith(b"%PDF-") or len(raw) > _MAX_PDF:
        raise ValueError("Expected a bounded PDF")
    spec = find_spec("pypdf")
    if spec is None or not spec.origin:
        raise ImportError("Install pypdf to read paper PDFs")
    env = {k: os.environ[k] for k in ("SYSTEMROOT", "WINDIR") if k in os.environ}
    try:
        process = subprocess.run([sys.executable, "-I", "-B", "-c", _PARSER,
                                  str(Path(spec.origin).resolve().parent.parent)],
                                 input=raw, env=env, timeout=30, stdout=subprocess.PIPE,
                                 stderr=subprocess.DEVNULL, shell=False)
    except subprocess.TimeoutExpired as exc:
        raise ValueError("PDF parser timeout") from exc
    if process.returncode:
        raise ValueError("Unreadable or oversized PDF")
    pages = json.loads(process.stdout)
    ligatures = str.maketrans({"ﬁ": "fi", "ﬂ": "fl", "ﬀ": "ff", "ﬃ": "ffi", "ﬄ": "ffl"})
    cleaned = [_MAIL.sub("[contact redacted]", page.translate(ligatures)).strip() for page in pages]
    if not all(cleaned):
        raise ValueError("Missing page text; cannot claim full-text coverage")
    return cleaned


def _cached(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > _MAX_PDF:
        raise ValueError("Invalid cached paper")
    return path.read_bytes()


def _cache_write(path, content):
    with path.open("xb") as stream:
        stream.write(content)


def fetch_paper(paper_id: str, folder: Path, *, online: bool) -> dict:
    """Read every page of a validated arXiv PDF, online or from its pinned cache."""
    if not isinstance(paper_id, str) or not re.fullmatch(_ARXIV, paper_id, re.ASCII):
        raise ValueError("Invalid arXiv ID")
    folder = Path(folder)
    # Old arXiv identifiers contain one category separator, never a subdirectory.
    basename = paper_id.replace("/", "_")
    path = folder / (basename + ".pdf")
    sidecar = folder / (basename + ".json")
    if folder.is_symlink() or path.is_symlink() or sidecar.is_symlink():
        raise ValueError("Linked paper files not permitted")
    expected = None
    candidate = _candidates.get(paper_id)
    if paper_id == _RESNET:
        expected = _PIN
        # Keep evidence receipts stable if the remote index later goes down.
        candidate = _entry(_RESNET, _TITLE, 2015, "arXiv (pinned)")
    elif sidecar.exists():
        if not sidecar.is_file() or sidecar.stat().st_size > 8192:
            raise ValueError("Invalid cached receipt")
        info = json.loads(sidecar.read_text("utf8"))
        if (info.get("id") != paper_id or not re.fullmatch("[a-f0-9]{64}", str(info.get("sha256")))
                or not _text(info.get("title"), 300) or type(info.get("year")) is not int):
            raise ValueError("Invalid cached identity")
        expected = info["sha256"]
        candidate = _entry(paper_id, _text(info["title"], 300), info["year"], "OpenAlex / arXiv")
    if not candidate:
        raise PermissionError("Paper ID was not discovered")
    local = path.exists()
    if local and expected is None:
        raise ValueError("Unbound cached paper")
    if not local and (online is not True or paper_id not in _candidates and paper_id != _RESNET):
        raise PermissionError("No verified local PDF or no current discovery")
    raw = _cached(path) if local else _download("arxiv.org", "/pdf/" + paper_id, _MAX_PDF, online=online)
    digest = sha256(raw).hexdigest()
    if expected is not None and expected != digest:
        raise ValueError("Paper checksum mismatch")
    pages = _pages(raw)
    marker = re.search(rf"arXiv:\s*({_ARXIV})v(\d+)\b", pages[0], re.I | re.ASCII)
    if not marker or marker[1].casefold() != paper_id.casefold():
        raise ValueError("PDF does not identify the selected arXiv record")
    if not local:
        folder.mkdir(parents=True, exist_ok=True)
        _cache_write(path, raw)
        if expected is None:
            _cache_write(sidecar, json.dumps(dict(candidate, sha256=digest)).encode())
    return dict(candidate, sha256=digest, version=int(marker[2]), pages=pages,
                page_sha256=[sha256(p.encode()).hexdigest() for p in pages])
