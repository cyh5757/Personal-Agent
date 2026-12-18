"""Short verbatim excerpts from page-verified local evidence; never request an arbitrary URL."""
from hashlib import sha256
import re

from .research_protocol import digest, require
from .wiki_pdf import _MAIL, _SECRETS
from .wiki_read import _units


def excerpt(doc, point):
    unit = point["unit"]
    page = _units(doc)[str(unit)]
    start, length = point["offset"], point["span"]
    require(sha256(page.encode()).hexdigest() == point["sha256"]
            and 0 <= start < start+length <= len(page), "Changed excerpt location")
    text = page[start:start+length]
    # Boundaries are English / Korean punctuation. Prefer a self-contained finding
    # or explicit contrast over a clipped line, bibliography or figure label.
    cuts = [m.end() for m in re.finditer(r'(?<=[.!?。])\s+(?=[A-Z가-힣“‘])', text)]
    sentences = []
    for a,b in zip([0,*cuts],[*cuts,len(text)]):
        piece = text[a:b].strip()
        if not 28 <= len(piece) <= 330 or not piece.endswith((".","?","!","。")):
            continue
        if not a and start and page[:start].strip()[-1:] not in (".","!","?","。"):
            continue
        if _MAIL.search(piece) or _SECRETS.search(piece) or "redacted]" in piece:
            continue
        words = set(re.findall(r"[\w-]{3,}",piece.casefold()))
        score = len(words & set(re.findall(r"[\w-]{3,}",point["claim"].casefold())))
        score += 6*bool(re.search(r"\b(challenge|disagree|contrary|refute|against|unlike|reject)\b",piece,re.I))
        score += 3*bool(re.search(r"we (?:show|find|argue|propose|observe|demonstrate)|however|results|outperform|improve|suggest|반면|제안",piece,re.I))
        score -= 4*bool(re.search(r"\b(?:table|figure|appendix|section|references)\b",piece,re.I))
        sentences.append((score, piece))
    if sentences:
        value = max(sentences,key=lambda x:x[0])[1]
        clipped = False
    else:
        value = text[:210].strip()
        if not value or _MAIL.search(value) or _SECRETS.search(value) or "redacted]" in value:
            return {}
        clipped = True
    pos = start + text.index(value)
    require(page[pos:pos+len(value)] == value, "Missing literal text")
    result = dict(quote=value, clipped=clipped, position=pos+1)
    if doc.get("pdf_url") and doc["pdf_url"].startswith("https://arxiv.org/pdf/"):
        result["page_url"] = doc["pdf_url"].split("#")[0]+"#page="+str(unit-doc.get("first_page",1)+1)
    return result


def collect(study, docs):
    entries = {}
    def add(uid, point):
        entries[digest(point)] = excerpt(docs[uid], point)
    for note in study["readings"]:
        for point in note["points"]:
            add(note["linked_work"],point)
    for row in study["relations"]:
        for side,point in row["expanded_points"].items():
            add(row[side],point)
    return entries


def project(study, readings, relations, index):
    """Keep a one-to-one binding to the original page hash, offset, span and paraphrase."""
    def decorate(target, source):
        entry = index.get(digest(source),{})
        for key in ("quote","clipped","position","page_url"):
            if key in entry:
                target[key] = entry[key]
    for note,row in zip(readings,study["readings"]):
        for target,src in zip(note["points"],row["points"]):
            decorate(target,src)
    for edge,row in zip(relations,study["relations"]):
        for side,src in row["expanded_points"].items():
            decorate(edge["expanded_points"][side],src)
