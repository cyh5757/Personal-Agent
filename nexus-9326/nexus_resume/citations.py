"""One-hop, evidence-linked OpenAlex work graph. No API keys or arbitrary URLs."""
from datetime import datetime, timezone
from http.client import HTTPSConnection, HTTPException
import json
import re
import unicodedata
from urllib.parse import quote, unquote, urlencode, urlsplit

from .public_papers import _doi, _excerpt, _text
from .research_protocol import public_text

_API = "https://api.openalex.org/works/"
_WEB = "https://openalex.org/"
_LIMIT = 6
_BYTES = 2 * 1024 * 1024
_FIELDS = ("id,title,doi,publication_year,authorships,abstract_inverted_index,locations,"
           "cited_by_count,is_retracted,type,referenced_works,related_works")
_ARXIV = r"(?:[0-9]{2}(?:0[1-9]|1[0-2])\.[0-9]{4,5}|[a-z-]+(?:\.[a-z-]+)?/[0-9]{7})"


def _get(path, *, online):
    if online is not True:
        raise PermissionError("OpenAlex lookup requires public search approval")
    # Direct HTTPS, no proxy environment, browser session, credentials or redirects.
    conn = HTTPSConnection("api.openalex.org", timeout=15)
    try:
        conn.request("GET", path, headers={"Accept": "application/json", "User-Agent": "NEXUS-Resume/1.0"})
        with conn.getresponse() as response:
            if response.status == 404:
                raise ValueError("OpenAlex did not index this work")
            if response.status != 200:
                raise OSError(f"OpenAlex HTTP {response.status}")
            if response.length is not None and response.length > _BYTES:
                raise OSError("Oversized OpenAlex metadata")
            data = response.read(_BYTES + 1)
            if len(data) > _BYTES or response.length:
                raise OSError("Invalid OpenAlex response length")
    except HTTPException as exc:
        raise OSError("OpenAlex transport failure") from exc
    finally:
        conn.close()
    doc = json.loads(data)
    if not isinstance(doc, dict):
        raise ValueError("Invalid OpenAlex response")
    return doc


def _work(value):
    if isinstance(value, str):
        match = re.fullmatch(r"(?:https?://openalex\.org/)?(W[1-9][0-9]{0,16})", value, re.I | re.ASCII)
        if match:
            return match[1].upper()
    return None


def _seed(seed):
    if not isinstance(seed, str) or not seed.strip() or not seed.isprintable() or len(seed) > 512:
        raise ValueError("Expected one public paper identifier or title")
    value = seed.strip()
    if "://" in value:
        parts = urlsplit(value)
        host = parts.netloc.lower()
        path = unquote(parts.path.strip("/"))
        if parts.scheme not in ("http", "https") or not path:
            raise ValueError("Invalid public work URL")
        if host in {"doi.org", "dx.doi.org"} and _doi(path):
            return "doi", _doi(path)
        if host=="aclanthology.org":
            key=path.lower().removesuffix(".pdf")
            if re.fullmatch(r"(?:[a-z][0-9]{2}-[0-9]{4}|20[0-9]{2}\.[a-z0-9][a-z0-9-]{0,64}\.[0-9]{1,5})",key):
                return "doi", "10.18653/v1/"+key
        if host in {"api.openalex.org", "openalex.org"} and _work(path.removeprefix("works/")):
            return "work", _work(path.removeprefix("works/"))
        if host in {"arxiv.org", "www.arxiv.org"}:
            found = re.fullmatch(rf"(?:abs|pdf|html)/({_ARXIV})(?:v[1-9][0-9]*)?(?:\.pdf)?", path, re.I)
            if found:
                return "arxiv", found[1]
        if host in {"www.accesson.kr", "accesson.kr"}:
            from .korean_papers import search_korean
            for p in search_korean("윤동주"):
                if path in {urlsplit(p[k]).path.strip("/") for k in ("article_url", "pdf_url")}:
                    return "doi", p["doi"]
        raise ValueError("Use a DOI, arXiv or OpenAlex paper URL")
    if _work(value):
        return "work", _work(value)
    doi = _doi(re.sub(r"^doi:\s*", "", value, flags=re.I))
    if doi:
        return "doi", doi
    arxiv = re.fullmatch(rf"(?:arxiv:\s*)?({_ARXIV})(?:v[1-9][0-9]*)?", value, re.I)
    if arxiv:
        return "arxiv", arxiv[1]
    if re.match(r"^(?:doi:|arxiv:|10\.[0-9]+/|W[0-9]+[/?.]|[./\\])", value, re.I):
        raise ValueError("Invalid identifier")
    public_text(value, limit=320)
    return "title", value


def _title(value):
    return " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", value).casefold()))


def _count(value):
    return value if type(value) is int and value >= 0 else None


def _node(row):
    if not isinstance(row, dict) or row.get("is_retracted"):
        return None
    key = _work(row.get("id"))
    title = _text(row.get("title") or row.get("display_name"), 400)
    if not key or not title or re.match(r"retract(?:ed|ion)\b", title, re.I):
        return None
    doi = _doi(row.get("doi")) or ""
    year = row.get("publication_year")
    url = "https://doi.org/" + quote(doi, safe="/") if doi else _WEB + key
    authors = []
    for slot in (row.get("authorships") or [])[:10]:
        if isinstance(slot, dict) and isinstance(slot.get("author"), dict):
            name = _text(slot["author"].get("display_name"), 90)
            if name:
                authors.append(name)
    abstract = _text(_excerpt(row.get("abstract_inverted_index")), 240)
    from .vision_papers import _identifier
    arxiv = _identifier(row)
    extra = dict(arxiv_id=arxiv) if arxiv else {}
    return dict(id=key, title=title, year=year if type(year) is int and 1000 <= year <= 9999 else None,
                doi=doi, url=url, authors=authors, abstract=abstract, type=_text(row.get("type"), 50),
                source="OpenAlex", metadata_url=_API + key, openalex_url=_WEB + key,
                cited_by_count=_count(row.get("cited_by_count")),
                evidence="abstract_excerpt" if abstract else "metadata", **extra)


def _list(filter_, number, *, online, sort=None):
    params = dict(filter=filter_, per_page=number, select=_FIELDS)
    if sort:
        params["sort"] = sort
    data = _get("/works?" + urlencode(params), online=online)
    rows = data.get("results")
    if not isinstance(rows, list):
        raise ValueError("Invalid OpenAlex works list")
    return [r for r in rows[:number] if isinstance(r, dict)], _count((data.get("meta") or {}).get("count"))


def _resolve(seed, warnings, *, online):
    kind, value = _seed(seed)
    if kind == "title":
        title = _title(value)
        if not title:
            raise ValueError("Empty paper title")
        rows, _ = _list("title.search:" + title, 10, online=online)
        matches = [row for row in rows if (n := _node(row)) and _title(n["title"]) == title]
        if not matches:
            raise ValueError("No exact title match. Specify a DOI or OpenAlex work ID.")
        if len(matches) > 1:
            warnings.append("동일한 제목이 여러 건입니다. 검색 순위가 가장 높은 일치 항목의 저자와 연도를 확인하세요.")
        return matches[0]
    path = {"work": value, "doi": "https://doi.org/" + quote(value, safe="/"),
            "arxiv": "arxiv:" + value}[kind]
    fields = _FIELDS
    row = _get("/works/" + path + "?" + urlencode(dict(select=fields)), online=online)
    if kind == "work" and _work(row.get("id")) != value or kind == "doi" and _doi(row.get("doi")) != value:
        raise ValueError("Returned a different work")
    if kind == "arxiv":
        if _doi(row.get("doi")) != "10.48550/arxiv." + value.lower() and not any(
                isinstance(place, dict) and re.fullmatch(
                    rf"https?://arxiv\.org/(?:abs|pdf)/{re.escape(value)}(?:v[0-9]+)?(?:\.pdf)?",
                    str(place.get(k)), re.I)
                for place in row.get("locations") or [] for k in ("landing_page_url", "pdf_url")):
            raise ValueError("Unverified arXiv identifier")
        warnings.append("arXiv 사전 공개본과 출판본의 인용 수는 별도로 집계될 수 있습니다.")
    return row


def _links(row, key):
    entries = row.get(key)
    if not isinstance(entries, list):
        return []
    return list(dict.fromkeys(w for item in entries if (w := _work(item)) and w != _work(row["id"])))


def _relevance(center):
    """Prefer a shared subject over citation counts. This never establishes a claim."""
    def words(text):
        return set(re.findall(r"[^\W_]{2,}", text.casefold())) - {
            "the", "by", "of", "in", "to", "for", "from", "and", "with", "an", "as",
            "are", "can", "we", "our", "at", "on", "is", "this", "that", "how", "it"}
    subject = words(center["title"])
    context = words(center.get("abstract", ""))

    def score(node):
        title = words(node["title"])
        more = words(node.get("abstract", ""))
        return (5 * len(subject & title) + 2 * len(subject & (more - title))
                + len(context & title) + int(bool(node.get("arxiv_id"))))
    return score


def discover(seed: str, *, online: bool, include_overlap: bool = False) -> dict:
    """Return a one-hop sample. Every cites edge has evidence on its *source* work."""
    if online is not True:
        raise PermissionError("OpenAlex lookup requires public search approval")
    warnings = []
    row = _resolve(seed, warnings, online=online)
    center = _node(row)
    if not center:
        raise ValueError("The seed is invalid or marked as retracted")
    kind, identifier = _seed(seed)
    if kind == "arxiv":
        center["arxiv_id"] = identifier
    uid = center["id"]
    nodes, edges = {uid: center}, []
    references = _links(row, "referenced_works")
    related = _links(row, "related_works")
    indexed = dict(references=len(references), citing=center["cited_by_count"], related=len(related))
    counts = dict(references=0, citing=0, related=0)
    pool, rows = {}, []
    # Keep the graph bounded while sampling beyond the first few entries in a bibliography.
    scan = 80 if include_overlap else _LIMIT
    ids = list(dict.fromkeys(references[:scan] + related[:min(12, scan)]))
    for pos in range(0, len(ids), 20):
        batch = ids[pos:pos + 20]
        try:
            found, _ = _list("openalex_id:" + "|".join(batch), len(batch), online=online)
            rows.extend(found)
            pool.update({node["id"]: node for r in found if (node := _node(r)) and node["id"] in batch})
        except (ValueError, OSError):
            warnings.append(f"참고문헌 및 관련 논문 {len(batch)}건의 상세 정보를 가져오지 못했습니다.")
    incoming = []
    try:
        incoming, total = _list("cites:" + uid, min(40, scan), online=online, sort="cited_by_count:desc")
        if total is not None:
            indexed["citing"] = total
    except (ValueError, OSError):
        warnings.append("이 논문을 인용한 문헌의 목록 조회에 실패했습니다.")

    seen = set()

    def link(source, target, category):
        kind = "related" if category == "related" else "cites"
        field = "related_works" if category == "related" else "referenced_works"
        if source == target or (source, target, kind) in seen:
            return
        seen.add((source, target, kind))
        edges.append(dict(source=source, target=target, kind=kind,
                          proof=f"{_API}{source}#{field} contains {target}", metadata_url=_API + source))
        counts[category] += 1

    def add(node, category):
        key = node["id"]
        nodes.setdefault(key, node)
        source, target = (key, uid) if category == "citing" else (uid, key)
        link(source, target, category)

    rank = _relevance(center)
    def select(group, category):
        if include_overlap:
            group.sort(key=rank, reverse=True)
        for node in group[:_LIMIT]:
            add(node, category)

    select([pool[key] for key in references[:scan] if key in pool], "references")
    select([n for r in incoming if uid in _links(r, "referenced_works") and (n := _node(r))], "citing")
    select([pool[key] for key in related[:scan] if key in pool], "related")
    peers = []
    if include_overlap:
        # The six-work sample bounds new nodes, not evidence already in the response.
        # A related article may also be the seventh (or later) reference.
        for target in references:
            if target in nodes:
                link(uid, target, "references")
        for other in [*rows, *incoming]:
            node = _node(other)
            if not node or node["id"] == uid or node["id"] not in nodes:
                continue
            for target in _links(other, "referenced_works"):
                if target == uid:
                    link(node["id"], uid, "citing")
                elif target in nodes:
                    peers.append((node["id"], target))
    for category, name in (("references", "참고문헌"), ("citing", "피인용 문헌"), ("related", "관련 논문")):
        n, shown = indexed[category], counts[category]
        if n is None:
            warnings.append(f"{name}의 전체 색인 수를 확인하지 못했습니다.")
        elif n == 0:
            warnings.append(f"OpenAlex에 연결된 {name}이 없습니다. 실제 문헌의 부재를 의미하지 않습니다.")
        elif shown < n:
            warnings.append(f"{name} 색인 {n:,}건 중 {shown}건만 표시합니다.")
    if len(references) < _LIMIT:
        warnings.append("색인에 연결된 참고문헌이 적습니다. 원문 참고문헌 목록과 대조하세요.")
    if related:
        warnings.append("관련 논문은 OpenAlex가 추천한 후보입니다. 인용 여부는 별도 화살표로 표시합니다.")
    # Keep above coverage warnings relative to the seed only.
    for src, dst in peers:
        link(src, dst, "references")
    return dict(seed=uid, nodes=list(nodes.values()), edges=edges, warnings=warnings,
                source="OpenAlex", metadata_url=_API + uid, indexed=indexed, counts=counts,
                limit_per_relation=_LIMIT, retrieved_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
