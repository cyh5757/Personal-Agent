"""Exhaustive candidate scoring followed by evidence-based directed comparisons."""
from collections import Counter, defaultdict
from itertools import combinations
from math import log
import re

from .research_protocol import digest, require
from .wiki_logic import mentions, KINDS
from .wiki_read import _units, guideline
from .wiki_corpus import schema,point
from .wiki_provider import structured,provider_id
from .wiki_queue import memorized

TYPES={**KINDS,"complements":"보완","reports":"문헌 소개"}


def candidates(s,k):
    """Keep every known citation/recommendation, then select k semantic neighbors per work."""
    require(type(k) is int and 0<=k<=12,"Invalid neighbor count")
    works={n["linked_work"]:n for n in s["readings"]}
    direct={(e["source"],e["target"]) for e in s["graph"]["edges"] if e["kind"]=="cites"}
    related={frozenset((e["source"],e["target"])) for e in s["graph"]["edges"] if e["kind"]=="related"}
    terms={uid:set(re.findall(r"[^\W_]{3,}",(n["title"]+" "+n["thesis"]).lower()))-
           {"the","with","for","this","that","from","and","대한","있는","통해","하는","한다"} for uid,n in works.items()}
    freq=Counter(w for words in terms.values() for w in words)
    concepts=Counter(t for n in works.values() for t in n["concepts"])
    ranked=defaultdict(list)
    selected={}
    for a,b in combinations(works,2):
        both=set(works[a]["concepts"]) & set(works[b]["concepts"])
        same=works[a]["category"]==works[b]["category"]
        score=sum(1+log(len(works)/concepts[t]) for t in sorted(both))
        score+=sum(log(len(works)/freq[w]) for w in sorted(terms[a]&terms[b]))*.45+same
        if (b,a) in direct or ((a,b) not in direct and
                (works[b]["year"] or 0) > (works[a]["year"] or 0)):
            a,b=b,a
        key=(a,b)
        if key in direct:
            selected[key]="직접 인용"
        elif frozenset(key) in related:
            selected[key]="관련 문헌 색인"
        elif score>0:
            reason="공통 개념 · "+", ".join(sorted(both)) if both else (
                "동일 범주 · "+works[a]["category"] if same else "제목·논지의 공통 어휘")
            for uid in (a,b):
                ranked[uid].append((-score,key,reason))
    for rows in ranked.values():
        for _,key,basis in sorted(rows)[:k]:
            selected[key]=basis
    return selected


def _address(texts,target):
    """Surface attribution context outside the two main claims. Do not use bibliography rows."""
    last=target["author"].split(",")[0].strip().split()
    if not last:
        return []
    rx=re.compile(r"\b"+re.escape(last[-1])+r"\b",re.I)
    hits=[]
    for u,t in texts.items():
        for m in rx.finditer(t):
            if not mentions(t[m.start():m.end()+90],target):
                continue
            start=max(0,m.start()-325)
            body=t[start:m.end()+495]
            if re.search(r"\b(?:References|Bibliography)\b",t[:m.start()]) or re.search(
                    r"(?i)(?:proceedings of|association for computational linguistics).{0,80}pages [0-9]",body):
                continue
            score=len(re.findall(r"\b(?:we|our|instead|different|unlike|challeng\w*|critic\w*|however|propos\w*|confirm\w*|extend\w*|disagree\w*)\b",body,re.I))
            hits.append((-score,int(u),start,body))
    result=[]
    for _,u,start,body in sorted(hits):
        if not any(u==n and abs(p-start)<490 for n,p,_ in result):
            result.append((u,start,body))
        if len(result)==2:
            break
    return result


def _passages(note,doc,other=None):
    units=_units(doc)
    refs=[]
    for i,p in enumerate(note["points"][:5]):
        t=units[str(p["unit"])]
        offset=p["offset"]
        refs.append(dict(id=i,page=p["unit"],text=t[max(0,offset-126):offset+p["span"]+150]))
    if other:
        for j,(u,off,text) in enumerate(_address(units,other)):
            refs.append(dict(id=100+j,page=u,text=text))
    return dict(title=note["title"],author=note["author"][:190],year=note["year"],passages=refs)


def evidence(topic,a,b,docs,cited):
    return dict(question=topic,indexed_citation=cited,source=_passages(a,docs[a["linked_work"]],b if cited else None),
                target=_passages(b,docs[b["linked_work"]]))


from .wiki_roles import RULES


def _proposal(model,refs):
    fields=schema(kind=dict(type="string",enum=list(TYPES)),left="integer",right="integer",
                  source_claim="string",target_claim="string",rationale="string")
    from .wiki_roles import ORGANIZER as prompt
    answer,ctx=structured(model,"organizer",prompt,refs,fields,max_tokens=600)
    _selection(refs,answer)
    return answer,ctx


def _selection(refs,answer):
    require(answer["kind"] in TYPES and all(isinstance(answer[k],str) and
            2<=len(answer[k].strip())<=900 for k in ("source_claim","target_claim","rationale")),
            "Invalid comparison")
    return [next((p for p in refs[k]["passages"] if p["id"]==answer[idx] and type(answer[idx]) is int),None)
            for k,idx in (("source","left"),("target","right"))]


def _review_input(refs,proposal):
    left,right=_selection(refs,proposal)
    require(left and right,"Missing passage ID")
    return dict(question=refs["question"],source={**refs["source"],"passages":[left]},
                target={**refs["target"],"passages":[right]},indexed_citation=refs["indexed_citation"],proposal=proposal)


def _review(model,request):
    fields=schema(accepted="boolean",reason="string",challenge="string")
    from .wiki_roles import REFEREE as prompt
    return structured(model,"referee",prompt,request,fields,max_tokens=480)




def _decision(proposal,review,cited,named):
    require(type(review["accepted"]) is bool and all(isinstance(review[k],str) and
            2<=len(review[k].strip())<=1000 for k in ("reason","challenge")),"Invalid review")
    if proposal["kind"] in ("refutes","reports") and not (named and cited):
        return False,"해당 대목에서 인용 대상과 인용 방향을 함께 확인하지 못했습니다. "+review["reason"]
    return proposal["kind"]!="unresolved" and review["accepted"],review["reason"]


def _expand(proposal,request,docs,a,b):
    result={}
    for side,note in (("source",a),("target",b)):
        ref=request[side]["passages"][0]
        result[side]=point(docs[note["linked_work"]],ref["page"],ref["text"],proposal[side+"_claim"])
    return result


def compare(model,topic,a,b,docs,basis):
    cited=basis=="직접 인용"
    refs=evidence(topic,a,b,docs,cited)
    from .wiki_roles import ORGANIZER,REFEREE
    key=["link2",provider_id(model),refs,basis,a["sha256"],b["sha256"],digest([ORGANIZER,REFEREE])]
    def create():
        p,organizer=_proposal(model,refs)
        request=_review_input(refs,p)
        review,referee=_review(model,request)
        named=mentions(request["source"]["passages"][0]["text"],b)
        accepted,reason=_decision(p,review,cited,named)
        return dict(source=a["linked_work"],target=b["linked_work"],basis=basis,cited=cited,named=named,
                    kind=p["kind"],source_point=p["left"] if p["left"]<100 else 0,target_point=p["right"],
                    expanded_points=_expand(p,request,docs,a,b),proposal=p,rationale=p["rationale"],
                    organizer=organizer,referee=referee,decision=review,review=reason,accepted=accepted)
    def check(r):
        verify_comparison(topic,r,a,b,basis,docs,refs)
    return memorized(key,create,check)


def verify_comparison(topic,r,a,b,basis,docs=None,refs=None):
    if r.get("hold"):
        from .wiki_harness import hold
        require(hold(r["previous"],r["hold"])==r,"Changed final evidence check")
        r=r["previous"]
    if "convergence" in r:
        from .wiki_convergence import verify
        r=verify(r,a,b,docs)
    if "act_reviews" in r:
        from .wiki_acts import verify
        r=verify(r,a,b,docs)
    if "coding" in r:
        from .wiki_speaker import verify_speaker
        r=verify_speaker(r,a,b,docs)
    p=r["proposal"]
    verdict,reason=_decision(p,r["decision"],r["cited"],r["named"])
    require(r["source"]==a["linked_work"] and r["target"]==b["linked_work"] and
            r["kind"]==p["kind"] and p["kind"] in TYPES and r["rationale"]==p["rationale"] and
            r["basis"]==basis and r["cited"]==(basis=="직접 인용") and type(r["named"]) is bool and
            r["organizer"]["role"]=="organizer" and r["referee"]["role"]=="referee" and
            r["organizer"]["answer_sha256"]==digest(p) and
            r["referee"]["answer_sha256"]==digest(r["decision"]) and
            r["accepted"] is verdict and r["review"]==reason,"Comparison verdict changed")
    for side,note,key in (("source",a,"left"),("target",b,"right")):
        i=p[key]
        require(type(i) is int and (0<=i<min(5,len(note["points"])) or
                side=="source" and r["cited"] and i in (100,101)) and
                r[side+"_point"]==(i if i<100 else 0) and r["expanded_points"][side]["claim"]==p[side+"_claim"],
                "Changed evidence ID")
    if "previous" in r:
        from .wiki_refine import expanded
        old=r["previous"]
        require("previous" not in old and not old["accepted"],"Unexpected review cycle")
        verify_comparison(topic,old,a,b,basis,docs)
        if docs is not None:
            refs=expanded(topic,a,b,docs,r["cited"])
    if docs is not None:
        refs=refs or evidence(topic,a,b,docs,r["cited"])
        request=_review_input(refs,p)
        require(r["organizer"]["handoff_sha256"]==digest(refs) and
                r["referee"]["handoff_sha256"]==digest(request) and
                r["named"]==mentions(request["source"]["passages"][0]["text"],b) and
                r["expanded_points"]==_expand(p,request,docs,a,b),"Original relation evidence changed")
