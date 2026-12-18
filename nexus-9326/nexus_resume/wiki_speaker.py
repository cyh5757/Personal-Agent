"""Blind, independent coding of explicit acts in named citations. Never vote on global truth."""
from .research_protocol import digest,require
from .wiki_connections import _address, _units, _passages, point, mentions, RULES
from .wiki_corpus import schema
from .wiki_provider import structured, provider_id
from .wiki_queue import memorized

KINDS=("supports","refutes","reports","complements","extends","qualifies","unresolved")


def _prompt(a,b,docs):
    src=docs[a["linked_work"]]
    hits=_address(_units(src),b)
    if not hits:
        return
    unit,_,body=hits[0]
    target=_passages(b,docs[b["linked_work"]])
    target["passages"]=target["passages"][:2]
    return dict(source=dict(title=a["title"],author=a["author"][:190],page=unit,text=body),target=target)


def tasks(s,notes,docs):
    for i,row in enumerate(s["relations"]):
        if row["cited"] and not row["accepted"] and "coding" not in row and not any(
                key in row for key in ("hold","convergence","act_reviews")):
            a,b=(notes[row[k]]["note"] for k in ("source","target"))
            if _prompt(a,b,docs):
                yield i


def _result(row,a,b,docs,refs,coding):
    x,y=[z["answer"] for z in coding]
    for ans in (x,y):
        require(ans["act"] in KINDS and all(isinstance(ans[k],str) and 2<=len(ans[k])<=750
                for k in ("reason","source_claim","target_claim","limit")) and
                type(ans["target_id"]) is int and ans["target_id"] in (0,1),"Invalid attribution")
    if x["act"]!=y["act"] or x["act"]=="unresolved" or x["target_id"]!=y["target_id"]:
        return dict(row,coding=coding)
    passage=refs["source"]
    other=refs["target"]["passages"][x["target_id"]]
    require(mentions(passage["text"],b) and row["cited"],"No named passage")
    pts=dict(source=point(docs[a["linked_work"]],passage["page"],passage["text"],x["source_claim"]),
             target=point(docs[b["linked_work"]],other["page"],other["text"],x["target_claim"]))
    return dict(row,kind=x["act"],accepted=True,named=True,source_point=0,target_point=x["target_id"],
                decision=dict(accepted=True,reason=y["reason"],challenge=y["limit"]),
                expanded_points=pts,rationale=x["reason"],review=y["reason"],
                previous=row,coding=coding,speaker_agreement=True)


def classify(model,row,a,b,docs):
    refs=_prompt(a,b,docs)
    fields=schema(act=dict(type="string",enum=list(KINDS)),target_id="integer",
                  source_claim="string",target_claim="string",reason="string",limit="string")
    def run():
        coding=[]
        for role,instruction in (("speaker","Identify the grammatical subject and object of the citation."),
                                 ("attribution","Inspect whose voice makes the claim and the inference at issue.")):
            from .wiki_roles import ACT
            prompt=ACT+instruction
            answer,receipt=structured(model,role,prompt,refs,fields,max_tokens=500)
            coding.append(dict(answer=answer,context=receipt))
        return coding
    def verify(coding):
        _result(row,a,b,docs,refs,coding)
        verify_coding(coding,refs)
    key=["speaker2",provider_id(model),refs]
    return _result(row,a,b,docs,refs,memorized(key,run,verify))


def verify_coding(coding,refs):
    require(len(coding)==2,"Missing second attribution")
    for entry,role in zip(coding,("speaker","attribution")):
        c=entry["context"]
        require(c["role"]==role and c["answer_sha256"]==digest(entry["answer"]) and
                (refs is None or digest(refs)==c["handoff_sha256"]),"Changed attribution")
    require(coding[0]["context"]["handoff_sha256"]==coding[1]["context"]["handoff_sha256"],
            "Inconsistent speaker evidence")


def verify_speaker(r,a,b,docs):
    coding=r["coding"]
    refs=_prompt(a,b,docs) if docs else None
    verify_coding(coding,refs)
    x,y=[z["answer"] for z in coding]
    agrees=x["act"]==y["act"]!="unresolved" and x["target_id"]==y["target_id"]
    require(r["cited"] and agrees==r.get("speaker_agreement",False),"Unsupported attribution decision")
    if agrees:
        require(r["accepted"] and r["named"] and r["kind"]==x["act"] and r["kind"] in KINDS and
                r["rationale"]==x["reason"] and r["review"]==y["reason"] and
                r["expanded_points"]["source"]["claim"]==x["source_claim"] and
                r["expanded_points"]["target"]["claim"]==x["target_claim"] and
                r["decision"]==dict(accepted=True,reason=y["reason"],challenge=y["limit"]) and
                not r["previous"]["accepted"] and "coding" not in r["previous"],"Changed speaker interpretation")
        if docs:
            require(_result(r["previous"],a,b,docs,refs,coding)==r,"Speaker source changed")
        return r["previous"]
    return r
