"""Escalate ambiguous relationships once with wider context and fresh workers."""
from .wiki_connections import (TYPES, RULES, evidence, _review_input, _expand, _decision, verify_comparison)
from .wiki_corpus import schema
from .wiki_logic import mentions
from .wiki_provider import structured,provider_id
from .wiki_queue import memorized
from .wiki_read import _units
from .research_protocol import digest


def priority(s):
    root=s["graph"]["seed"]
    def order(i):
        r=s["relations"][i]
        return (r["kind"]!="refutes",root not in (r["source"],r["target"]),
                not r["named"],r["kind"]=="unresolved",not r["cited"],i)
    return sorted((i for i,r in enumerate(s["relations"]) if not r["accepted"] and
                   "previous" not in r and (r["cited"] or r["kind"]!="unresolved")),key=order)


def expanded(topic,a,b,docs,cited):
    refs=evidence(topic,a,b,docs,cited)
    for key,n in (("source",a),("target",b)):
        units=_units(docs[n["linked_work"]])
        for ref in refs[key]["passages"]:
            text=units[str(ref["page"])]
            offset=text.index(ref["text"])
            ref["text"]=text[max(0,offset-600):offset+len(ref["text"])+1150]
        refs[key]["introduction"]=next(iter(units.values()))[:1900]
    return refs


from .wiki_roles import CONTEXT, SKEPTIC


def refine(model,topic,previous,a,b,docs):
    cited=previous["cited"]
    refs=expanded(topic,a,b,docs,cited)
    def run():
        fields=schema(kind=dict(type="string",enum=list(TYPES)),left="integer",right="integer",
                      source_claim="string",target_claim="string",rationale="string")
        p,organizer=structured(model,"organizer",CONTEXT,refs,fields,max_tokens=720)
        request=_review_input(refs,p)
        decision,referee=structured(model,"referee",SKEPTIC,request,
                  schema(accepted="boolean",reason="string",challenge="string"),max_tokens=450)
        named=mentions(request["source"]["passages"][0]["text"],b)
        accepted,reason=_decision(p,decision,cited,named)
        return dict(source=a["linked_work"],target=b["linked_work"],basis=previous["basis"],
                    previous=previous,cited=cited,named=named,kind=p["kind"],
                    source_point=p["left"] if p["left"]<100 else 0,target_point=p["right"],
                    expanded_points=_expand(p,request,docs,a,b),proposal=p,rationale=p["rationale"],
                    organizer=organizer,referee=referee,decision=decision,review=reason,accepted=accepted)
    key=["wider1",provider_id(model),refs,digest(previous),digest([CONTEXT,SKEPTIC])]
    return memorized(key,run,lambda r:verify_comparison(topic,r,a,b,previous["basis"],docs))
