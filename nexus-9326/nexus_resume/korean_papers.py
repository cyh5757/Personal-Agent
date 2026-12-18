"""Curated Korea Journal literary studies, read from publisher PDFs page by page.

The catalog is limited to two Yun Dong-ju studies. The publisher retains the
copyright; full-text pages are for local analysis, not public report exports.
"""
from hashlib import sha256
from pathlib import Path
import re

from .vision_papers import _cached, _cache_write, _download, _MAX_PDF, _pages

_HOST = "www.accesson.kr"
_SOURCE = "Korea Journal · The Academy of Korean Studies / AccessON"
_POLICY = f"https://{_HOST}/kj/menu/396/401/"
_PAPERS = {
    "kj-2020-242": dict(
        title="The Poet’s Ethics and Persona as Practitioner: The Korean Poetic Response to Colonialism in the 1930s",
        author="Jinhee KIM", year=2020, first_page=242, last_page=271, doi="10.25024/kj.2020.60.2.242",
        path="/kj/assets/pdf/8526/journal-60-2-242.pdf", article="/kj/v.60/2/242/8526",
        digest="5193df8d7fd5f32ae0e4f8c41937ce5b491ea51ea3c3d9fb63ed361e412b4d75",
        keywords=("김진희", "정지용", "백석", "식민지", "시인의윤리", "저항시", "colonialism", "persona")),
    "kj-2022-183": dict(
        title="Understanding Yun Dong-ju through Husserl’s Phenomenology: Toward Hope in a Pandemic Situation",
        author="Woosok CHOI and Sungchun LEE", year=2022, first_page=183, last_page=207,
        doi="10.25024/kj.2022.62.2.183", path="/kj/assets/pdf/28111/journal-62-2-183.pdf",
        article="/kj/v.62/2/183/28111",
        digest="b4758a282ee27a1c42396bc0ff9d2fe70c41bad34ace63aaf8afa956fb7f2019",
        keywords=("후설", "현상학", "팬데믹", "자아성찰", "자기성찰", "husserl", "phenomenology")),
}


def _record(uid):
    item = _PAPERS[uid]
    return dict(id=uid, source=_SOURCE, url="https://doi.org/" + item["doi"],
                pdf_url=f"https://{_HOST}{item['path']}",
                article_url=f"https://{_HOST}{item['article']}", policy_url=_POLICY,
                license_at_publication="CC BY-NC-ND", copyright="The Academy of Korean Studies",
                **{key: item[key] for key in ("title", "author", "year", "doi", "first_page", "last_page")})


def search_korean(query: str) -> list[dict]:
    """Search the local two-paper catalog. No query is transmitted."""
    if not isinstance(query, str) or not query.strip() or len(query) > 1200:
        raise ValueError("Expected a short public topic")
    normalized = re.sub(r"[\s._’'–-]", "", query.casefold())
    poet = any(name in normalized for name in ("윤동주", "yundongju", "yoondongju", "yuntongju", "尹東柱"))
    hits = []
    for uid, row in _PAPERS.items():
        keywords = row["keywords"] + (row["author"], row["title"], row["doi"], uid)
        score = sum(re.sub(r"[\s._’'–-]", "", key.casefold()) in normalized for key in keywords)
        if poet or score:
            hits.append((-score, uid))
    return [_record(uid) for _, uid in sorted(hits)]


def fetch_korean(paper_id: str, folder: Path, *, online: bool) -> dict:
    """Return paragraphs indexed by PDF page, with the printed page range bound to the DOI."""
    if not isinstance(paper_id, str) or paper_id not in _PAPERS:
        raise ValueError("Unknown Korea Journal paper ID")
    item = _PAPERS[paper_id]
    folder = Path(folder)
    path = folder / f"{paper_id}.pdf"
    if folder.is_symlink() or path.is_symlink():
        raise ValueError("Linked paper files not permitted")
    local = path.exists()
    if not local and online is not True:
        raise PermissionError("No verified local Korea Journal PDF")
    raw = _cached(path) if local else _download(_HOST, item["path"], _MAX_PDF, online=online)
    digest = sha256(raw).hexdigest()
    if digest != item["digest"]:
        raise ValueError("Korea Journal PDF checksum mismatch")
    pages = _pages(raw)
    if (len(pages) != item["last_page"] - item["first_page"] + 1 or item["doi"] not in pages[0]
            or item["author"] not in pages[0] or any("@" in page for page in pages)):
        raise ValueError("Incomplete paper, unredacted contact, or DOI mismatch")
    if not local:
        folder.mkdir(parents=True, exist_ok=True)
        _cache_write(path, raw)
    return dict(_record(paper_id), sha256=digest, paragraphs=pages,
                page_sha256=[sha256(page.encode()).hexdigest() for page in pages])
