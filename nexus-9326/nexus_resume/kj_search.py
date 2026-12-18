"""Topic search for Korea Journal since its 2020 open access transition.

Use OpenAlex to locate an issue, then bind an article and its PDF to one DOI
on the publisher's issue page. Never fetch arbitrary links from either source.
"""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import urlencode

from .korean_papers import _HOST, _POLICY
from .public_papers import _text, _validate_query
from .research_protocol import public_text
from .vision_papers import _cache_write, _cached, _download, _MAX_PDF, _pages

_DOI = r"10\.25024/kj\.(20[2-9][0-9])\.([1-9][0-9]{1,2})\.([1-4])\.([1-9][0-9]{0,3})"
_SELECTED = {}


def _entry(doi, article_no, title, author, last):
    match = re.fullmatch(_DOI, doi)
    if not match or not re.fullmatch(r"[1-9][0-9]{0,7}", article_no):
        raise ValueError("Unexpected publisher identity")
    year, vol, issue, first = map(int, match.groups())
    if (vol != year - 1960 or type(last) is not int or not 1 <= last - first <= 99
            or not title or not author or len(author) > 400 or len(title) > 600 or "@" in title + author):
        raise ValueError("Unexpected journal metadata")
    base = f"https://{_HOST}/kj"
    return dict(id="open-kj-" + article_no, source="Korea Journal · OpenAlex / AccessON",
                title=title, author=author, year=year, first_page=first, last_page=last, doi=doi,
                url="https://doi.org/" + doi, article_url=f"{base}/v.{vol}/{issue}/{first}/{article_no}",
                pdf_url=f"{base}/assets/pdf/{article_no}/journal-{vol}-{issue}-{first}.pdf",
                policy_url=_POLICY, license_at_publication="CC BY-ND" if year >= 2023 else "CC BY-NC-ND",
                copyright="The Academy of Korean Studies")


def _issue(row):
    if not isinstance(row, dict) or row.get("is_retracted"):
        return None
    doi = str(row.get("doi")).casefold().removeprefix("https://doi.org/")
    match = re.fullmatch(_DOI, doi)
    if not match:
        return None
    year, vol, issue, first = match.groups()
    if int(year) - 1960 != int(vol):
        return None
    return f"/kj/v.{vol}/{issue}/{year}", doi, vol, issue, first


def _resolve(source, issue, row):
    _, doi, vol, number, first = issue
    match = re.search(rf'href="/kj/assets/pdf/([1-9][0-9]{{0,7}})/journal-{vol}-{number}-{first}\.pdf"', source)
    if not match:
        return None
    article_no = match[1]
    block = source[match.end():match.end()+6000].split('/kj/assets/pdf/', 1)[0]
    if f'href="https://doi.org/{doi}"' not in block:
        return None
    name = re.search(rf'href="/kj/v\.{vol}/{number}/{first}/{article_no}"[^>]*>(.*?)</a>', block, re.S)
    byline = re.search(rf'<span>\s*([^<]*?)\s*pp\.\s*{first}\s*[-–]\s*([1-9][0-9]{{0,3}})', block, re.S)
    if not name or not byline:
        return None
    title = _text(" ".join(name[1].split()), 600)
    author = _text(" ".join(byline[1].split()), 400)
    if not author:
        author = ", ".join(_text(k["author"]["display_name"], 100) for k in row.get("authorships", [])[:4])
    if re.match(r"\[?(?:book review|retraction|retracted|erratum)\b", title, re.I):
        return None
    return _entry(doi, article_no, title, author, int(byline[2]))


def search_journal(query: str, *, online: bool) -> list[dict]:
    """Find up to three publisher-confirmed articles via short English keywords."""
    _validate_query(query, online=online)
    public_text(query, limit=200)
    params = dict(search=query, filter="locations.source.issn:0023-3900,from_publication_date:2020-01-01",
                  per_page=12, select="doi,is_retracted,authorships")
    body = _download("api.openalex.org", "/works?" + urlencode(params), 1024 * 1024, online=online)
    data = json.loads(body)
    if not isinstance(data, dict) or not isinstance(data.get("results"), list):
        raise ValueError("Invalid metadata search response")
    eligible = [(row, info) for row in data["results"][:12] if (info := _issue(row))]
    paths = list(dict.fromkeys(info[0] for _, info in eligible))[:3]

    def page(path):
        try:
            return _download(_HOST, path, 2 * 1024 * 1024, online=online).decode("utf8")
        except (OSError, ValueError):
            return ""

    with ThreadPoolExecutor(max_workers=3) as pool:
        issues = dict(zip(paths, pool.map(page, paths)))
    if paths and not any(issues.values()):
        raise OSError("Cannot verify Korea Journal issues")
    hits = {}
    for row, info in eligible:
        try:
            candidate = _resolve(issues.get(info[0], ""), info, row)
        except (ValueError, TypeError, KeyError):
            continue
        if candidate:
            hits[candidate["id"]] = candidate
        if len(hits) == 3:
            break
    _SELECTED.update({k: dict(v) for k, v in hits.items()})
    return list(hits.values())


def fetch_journal(paper_id: str, folder: Path, *, online: bool) -> dict:
    """Read a selected paper. Verify the cached digest and page count on every replay."""
    if not isinstance(paper_id, str) or not re.fullmatch(r"open-kj-[1-9][0-9]{0,7}", paper_id):
        raise ValueError("Invalid Korea Journal record ID")
    folder = Path(folder)
    pdf = folder / f"{paper_id}.pdf"
    receipt = folder / f"{paper_id}.json"
    if any(path.is_symlink() for path in (folder, pdf, receipt)):
        raise ValueError("Linked files forbidden")
    local = pdf.exists() or receipt.exists()
    if local:
        if not receipt.is_file() or receipt.stat().st_size > 16384:
            raise ValueError("Missing or invalid paper receipt")
        try:
            doc = json.loads(receipt.read_bytes())
            record = doc["paper"]
            expected = _entry(record["doi"], paper_id[8:], record["title"], record["author"], record["last_page"])
            checksum = doc["sha256"]
        except (TypeError, KeyError, RecursionError, ValueError) as exc:
            raise ValueError("Invalid journal receipt") from exc
        if record != expected:
            raise ValueError("Paper receipt changed")
        if paper_id in _SELECTED and record != _SELECTED[paper_id]:
            raise ValueError("Publisher and cache disagree")
        raw = _cached(pdf)
        if sha256(raw).hexdigest() != checksum:
            raise ValueError("Changed PDF")
    else:
        if online is not True or paper_id not in _SELECTED:
            raise PermissionError("Choose an online publisher-confirmed paper or verified local record")
        record = _SELECTED[paper_id]
        raw = _download(_HOST, record["pdf_url"].removeprefix(f"https://{_HOST}"), _MAX_PDF, online=online)
    pages = _pages(raw)
    if (len(pages) != record["last_page"] - record["first_page"] + 1
            or not re.search(re.escape(record["doi"]) + r"(?!\d)", pages[0], re.I)
            or any("@" in p for p in pages)):
        raise ValueError("PDF identity, contact redaction or page coverage failure")
    digest = sha256(raw).hexdigest()
    if not local:
        folder.mkdir(parents=True, exist_ok=True)
        _cache_write(pdf, raw)
        _cache_write(receipt, json.dumps(dict(paper=record, sha256=digest)).encode("utf8"))
    return dict(record, paragraphs=pages, sha256=digest, page_sha256=[sha256(p.encode()).hexdigest() for p in pages])
