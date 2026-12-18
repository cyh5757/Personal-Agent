"""Read-only, anonymous literature discovery. Returned text is untrusted metadata.

Only public keywords go to the two indexes. No paper URLs, PDFs, credentials,
or instructions found in a response are followed.
"""
from html import unescape
from http.client import HTTPSConnection, HTTPException
import json
from math import log10
import re
from urllib.parse import quote, urlencode


_HOSTS = {"Crossref": "api.crossref.org", "OpenAlex": "api.openalex.org"}
_BYTES = 1_048_576
_ROWS = 50
_TYPES = {"journal-article", "proceedings-article", "posted-content",
          "article", "conference-paper", "preprint", "review"}
_STOP = set("and the in of is to on a an with for from by using".split())


def _fetch(source, query, *, online, datasets=False):
    _validate_query(query, online=online)
    if datasets:
        if source != "OpenAlex":
            raise ValueError("Unsupported dataset index")
        params = {"search": query, "filter": "type:dataset", "per_page": 20,
                  "select": "doi,display_name,type,is_retracted,primary_location,abstract_inverted_index"}
    elif source == "Crossref":
        params = {"query.title": query, "rows": _ROWS,
                  "select": "DOI,title,author,published,type,abstract,is-referenced-by-count"}
    else:
        params = {"search": query, "per_page": _ROWS,
                  "select": "doi,display_name,publication_year,authorships,"
                            "abstract_inverted_index,type,is_retracted,cited_by_count"}
    # HTTPSConnection verifies TLS and does not follow redirects or read .netrc.
    conn = HTTPSConnection(_HOSTS[source], timeout=10)
    try:
        conn.request("GET", "/works?" + urlencode(params),
                     headers={"Accept": "application/json", "User-Agent": "NexusResume/1.0"})
        response = conn.getresponse()
        if response.status != 200:
            raise OSError(f"{source} returned HTTP {response.status}")
        data = response.read(_BYTES + 1)
        if len(data) > _BYTES:
            raise OSError("Catalog metadata exceeds response limit")
    finally:
        conn.close()
    body = json.loads(data.decode("utf-8"))
    rows = body["message"]["items"] if source == "Crossref" else body["results"]
    if not isinstance(rows, list):
        raise ValueError("Invalid catalog search response")
    return rows[:_ROWS]


def _text(value, limit):
    if not isinstance(value, str):
        return ""
    plain = re.sub(r"<[^>]{0,300}>", " ", unescape(value[:2048]))
    return " ".join("".join(c for c in plain if c.isprintable() or c.isspace()).split())[:limit]


def _excerpt(index):
    # OpenAlex gives word positions. Only return a contiguous prefix, never
    # guess missing words or allocate based on an untrusted position.
    if not isinstance(index, dict):
        return ""
    words = [""] * 24
    for word, positions in index.items():
        if isinstance(positions, list):
            for i in positions:
                if type(i) is int and 0 <= i < len(words):
                    words[i] = word
    if "" in words:
        words = words[:words.index("")]
    return " ".join(words)


def _record(source, item, doi):
    if source == "Crossref":
        title = item["title"][0]
        year = item.get("published", {}).get("date-parts", [[None]])[0][0]
        names = [a.get("name") or f"{a.get('given', '')} {a.get('family', '')}"
                 for a in item.get("author", [])[:10]]
        text = item.get("abstract")
        cites = item.get("is-referenced-by-count")
    else:
        title = item["display_name"]
        year = item.get("publication_year")
        names = [a["author"].get("display_name") for a in item.get("authorships", [])[:10]]
        text = _excerpt(item.get("abstract_inverted_index"))
        cites = item.get("cited_by_count")
    abstract = " ".join(_text(text, 260).split()[:24])
    return dict(id=doi, title=_text(title, 320), url="https://doi.org/" + quote(doi, safe="/"),
                year=year if type(year) is int and 1000 <= year <= 9999 else None,
                authors=[name for raw in names if (name := _text(raw, 96))], source=source,
                type=item["type"], citations=cites if type(cites) is int and cites >= 0 else None,
                abstract=abstract, evidence="abstract_excerpt" if abstract else "metadata")


def _terms(text):
    return set(re.findall(r"[^\W_]+", text.casefold())) - _STOP


def _validate_query(query, *, online):
    if online is not True:
        raise PermissionError("Public metadata search requires online approval")
    if (not isinstance(query, str) or not 1 <= len(query) <= 240 or not query.isprintable()
            or re.search(r"@|://|\bsk-[a-zA-Z0-9_-]{12,}", query) or not _terms(query)):
        raise ValueError("Supply short public topic keywords only (maximum 240 characters)")


def _doi(value):
    if isinstance(value, str):
        doi = value.lower().removeprefix("https://doi.org/")
        if re.fullmatch(r"10\.[0-9]{4,9}/[a-z0-9_.;()/:+-]{1,200}", doi):
            return doi
    return None


def search_papers(query: str, *, online: bool) -> list[dict]:
    """Return up to eight DOI candidates. An outage of both indexes raises OSError."""
    _validate_query(query, online=online)
    terms = _terms(query)
    ranked = {}
    excluded = set()
    unavailable = []
    for source in _HOSTS:
        try:
            rows = _fetch(source, query, online=online)
        except (HTTPException, OSError, KeyError, ValueError, TypeError, RecursionError):
            unavailable.append(source)
            continue
        for rank, item in enumerate(rows):
            try:
                doi = _doi(item.get("DOI") or item.get("doi"))
                if not doi:
                    continue
                if item.get("is_retracted"):
                    excluded.add(doi)
                    continue
                if item.get("type") not in _TYPES:
                    continue
                paper = _record(source, item, doi)
            except (KeyError, IndexError, AttributeError, TypeError):
                continue
            if re.match(r"(retracted|retraction)\b", paper["title"], re.I):
                excluded.add(doi)
                continue
            hits = terms & _terms(paper["title"])
            if len(hits) < min(2, len(terms)):
                continue
            # Prefer title matches. The abstract excerpt, index rank and a capped
            # citation signal break near ties. None establishes scientific validity.
            extra = (terms - hits) & _terms(paper["abstract"])
            score = ((len(hits) + 0.5 * len(extra)) / len(terms)
                     + 0.15 * log10(1 + min(10000, paper["citations"] or 0)) + 0.08 / (rank + 1))
            if doi not in ranked or score > ranked[doi][0]:
                ranked[doi] = (score, paper)
    if len(unavailable) == len(_HOSTS):
        raise OSError("Crossref and OpenAlex are unavailable")
    matches = sorted((row for doi, row in ranked.items() if doi not in excluded),
                     key=lambda row: (-row[0], row[1]["id"]))
    # Reserve one slot for a widely cited work with a close title. Its wording
    # can predate the current terminology. Collapse duplicate preprint titles.
    close = [row for row in matches if len(terms & _terms(row[1]["title"])) * 2 >= len(terms)]
    if close:
        anchor = max(close, key=lambda row: row[1]["citations"] or 0)
        if anchor not in matches[:2] and anchor[1]["citations"]:
            matches.remove(anchor)
            matches.insert(2, anchor)
    titles = {}
    for _, paper in matches:
        titles.setdefault(paper["title"].casefold(), dict(paper, unavailable_sources=unavailable))
        if len(titles) == 8:
            break
    return list(titles.values())
