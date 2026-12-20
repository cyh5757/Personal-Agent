"""Read-only bibliography joins. No title similarity, no inference of stance."""
from collections import defaultdict, OrderedDict
from itertools import combinations
from threading import RLock
import re

from .wiki_harness import _document

ARX = r"\d{2}(?:0[1-9]|1[0-2])\.\d{4,5}"
IDENT = re.compile(r"(?:arxiv\s*[:.]\s*|abs/|pdf/)("+ARX+r")(?:v\d+)?(?!\d)|\b(10\.\d{4,9}/[-._;()/:a-z0-9]+)", re.I)
HEADER = re.compile(r"(?im)^[ \t]*(?:\d+\.?\s*)?(?:references|bibliography|참고\s*문헌)[ \t]*\r?$")
END = re.compile(r"(?im)^[ \t]*(?:appendi[xc]\w*|supplementary material|acknowledg[e]?ments|부록)\b")
PDF = re.compile(r"https://(?:arxiv\.org/pdf/[\w./-]+|aclanthology\.org/[\w.-]+\.pdf)$")


def canonical(value):
    value = value.lower().rstrip(".,;:)")
    if value.startswith("10.48550/arxiv."):
        value = value.removeprefix("10.48550/arxiv.")
    return ("arxiv:" if re.fullmatch(ARX, value) else "doi:") + value


def references(doc):
    """Only page-local identifier occurrences after a bibliography heading."""
    started = False
    refs = {}
    url = doc.get("pdf_url", "")
    for page, text in enumerate(doc["paragraphs"], 1):
        if not started:
            start = HEADER.search(text)
            if not start:
                continue
            started = True
            text = text[start.end():]
        end = END.search(text)
        text = " ".join(text[:end.start() if end else None].split())
        for m in IDENT.finditer(text):
            uid = canonical(m[1] or m[2])
            if uid in refs:
                continue
            prefix = re.sub(r"(?i)(arxiv preprint|corr,?|https?://(?:arxiv|doi)\.org/)\s*$", "",
                            text[max(0, m.start()-220):m.start()]).rstrip(". ,")
            title = prefix.rsplit(". ", 1)[-1].strip()
            refs[uid] = dict(page=page, url=f"{url}#page={page}" if PDF.fullmatch(url) else "",
                             excerpt=text[max(0, m.start()-135):m.end()], title=title if len(title)>12 else "")
        if end:
            break
    return refs if started else None


_index = OrderedDict()
_lock = RLock()


def _cached(uid, sha, source):
    key = uid, sha
    with _lock:
        if key in _index:
            _index.move_to_end(key)
            return _index[key]
    result = references(source.load())
    with _lock:
        _index[key] = result
        if len(_index) > 600:
            _index.popitem(last=False)
    return result


class Edition:
    """The cache key only covers a verified work + edition, never an entire study."""
    def __init__(self, study, node, note):
        self.study, self.node, self.note = study, node, note

    def load(self):
        doc = _document(self.study, self.node, False)
        if doc.get("sha256") != self.note["sha256"]:
            raise ValueError("Edition mismatch")
        return doc


def inspect(studies, deep=False):
    nodes, books, origins, catalog = {}, {}, defaultdict(set), defaultdict(set)
    roots = list(dict.fromkeys(s["graph"]["seed"] for s in studies))
    for i, s in enumerate(studies):
        for n in s["graph"].get("nodes",[]):
            u = n["id"]
            nodes.setdefault(u,n)
            origins[u].add(i)
            if n.get("arxiv_id"):
                catalog[canonical(n["arxiv_id"].split("v")[0])].add(u)
            if n.get("doi"):
                catalog[canonical(n["doi"])].add(u)
        for note in s.get("readings",[]):
            u = note["linked_work"]
            if (u not in roots and not deep) or u in books or not note.get("sha256"):
                continue
            try:
                refs = _cached(u, note["sha256"], Edition(s,nodes[u],note))
                if refs is not None:
                    books[u] = refs
            except (ValueError, TypeError, KeyError, OSError):
                continue
    cited = {}
    for u, book in books.items():
        for key, proof in book.items():
            targets = catalog.get(key, ())
            if len(targets) == 1:
                v, = targets
                if v != u:
                    cited.setdefault((u,v), dict(source=u,target=v,kind="cites",identifier=key,evidence=proof))
    pairs = []
    for a,b in combinations(roots,2):
        left, right = books.get(a,{}), books.get(b,{})
        shared = [dict(id=k,title=left[k]["title"] or right[k]["title"] or k,left=left[k],right=right[k])
                  for k in sorted(left.keys() & right.keys())]
        direct, paths = [], []
        indexed = [dict(source=e["source"],target=e["target"]) for s in studies
                   for e in s["graph"].get("edges",[]) if e["kind"]=="cites"
                   and {e["source"],e["target"]}=={a,b}]
        for x,y in ((a,b),(b,a)):
            if (x,y) in cited:
                direct.append(cited[x,y])
            for m in books:
                if (x,m) in cited and (m,y) in cited:
                    paths.append([cited[x,m],cited[m,y]])
        pairs.append(dict(source=a,target=b,shared=shared,direct=direct,paths=paths,indexed=indexed[:1],
                          checked=int(a in books)+int(b in books),kind="bridge"))
    cross = [e for (x,y),e in cited.items() if origins[x].isdisjoint(origins[y])]
    return dict(bridges=pairs,cross=cross,deep=deep,checked=len(books))
