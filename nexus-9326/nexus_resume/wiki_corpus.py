"""Whole-edition reading. Number every block before dispatch and retain only verifiable paraphrases."""
from collections import Counter
from hashlib import sha256
import re

from .research_protocol import digest, require
from .research_agent import graph
from .wiki_read import _units, guideline, locator


def taxonomy(model, topic, network, *, on_tool=None):
    """The master defines a common vocabulary before dispatching isolated readers."""
    state=dict(contexts=[],calls=[],plans=[],results={},blocker=None)
    handoff=dict(topic=topic,titles=[n["title"][:160] for n in network["nodes"]])
    def set_ontology(categories:list[str], concepts:list[str], question:str) -> dict:
        """Set 3–8 broad research categories and 6–20 reusable concept terms in Korean. State one comparative question."""
        try:
            vocabulary(dict(categories=categories,concepts=concepts,question=question))
        except (ValueError, TypeError):
            return {"error":"Use distinct short Korean labels, 3 to 8 categories, 6 to 20 concepts, one clear question."}
        state["results"]=dict(categories=categories,concepts=concepts,question=question)
        return state["results"]
    def permissions(s,role):
        if not s["plans"]:
            return {"write_todos"}
        if not s["results"]:
            return {"set_ontology"}
        return {"write_todos"} if len(s["plans"])<2 else set()
    from .wiki_roles import DIRECTOR as prompt
    answer=graph(model,state,"master",handoff,[set_ontology],permissions=permissions,instructions=prompt,on_tool=on_tool)
    state["answer"]=answer
    return state


def vocabulary(v):
    for key,low,high in (("categories",3,8),("concepts",6,20)):
        labels=v[key]
        require(isinstance(labels,list) and low<=len(labels)==len(set(labels))<=high and
                all(isinstance(t,str) and 1<=len(t.strip())<=56 for t in labels),"Invalid ontology labels")
    require(isinstance(v["question"],str) and 4<=len(v["question"])<=500,"Invalid comparison question")


def schema(**fields):
    props={k:dict(type=v) if isinstance(v,str) else v for k,v in fields.items()}
    return dict(type="object",additionalProperties=False,properties=props,required=list(props))


def chunks(doc, limit):
    """Include even reference lists and appendices. Block IDs map to a single source page."""
    out,block,size=[],{},0
    ix=0
    for k,unit in _units(doc).items():
        pos=0
        while pos<len(unit):
            end=min(pos+650,len(unit))
            if end<len(unit):
                split=unit.rfind(" ",pos+325,end)
                if split>pos:
                    end=split+1
            ix+=1
            text=unit[pos:end]
            cost=len(text.encode())+len(text)+32
            if size and size+cost>limit:
                out.append(block)
                block,size={},0
            block[ix]=(int(k),text)
            size+=cost
            pos=end
    if block:
        out.append(block)
    require(out,"Empty publication")
    return out


def point(doc, unit, start_text, claim):
    text=_units(doc)[str(unit)]
    require(start_text and start_text in text,"Missing original text")
    url,label=locator(doc,unit)
    return dict(unit=unit,label=label,url=url,claim=claim,offset=text.index(start_text),
                span=len(start_text),sha256=sha256(text.encode()).hexdigest())


def reading_request(topic,ontology,doc,blocks,i,count):
    from .wiki_roles import READER as prompt
    payload=dict(topic=topic,ontology=ontology,title=doc["title"],part=i+1,parts=count,
                 blocks=[[b,u,t] for b,(u,t) in blocks.items()],format="[block ID,page number,text]")
    fields=schema(category=dict(type="string",enum=ontology["categories"]),
                  concepts=dict(type="array",items=dict(type="string",enum=ontology["concepts"])),
                  method="string",thesis="string",limit="string",block1="integer",claim1="string",
                  block2="integer",claim2="string")
    return prompt,payload,fields




def _claims(doc,blocks,answer,ontology):
    require(answer["category"] in ontology["categories"] and isinstance(answer["concepts"],list)
            and set(answer["concepts"])<=set(ontology["concepts"]) and
            all(isinstance(answer[k],str) and 1<=len(answer[k].strip())<=1000 for k in ("method","thesis","limit")),
            "Unknown vocabulary or reading")
    hits=[]
    for j in ("1","2"):
        bid,claim=answer["block"+j],answer["claim"+j]
        if bid==0 and not claim:
            continue
        require(type(bid) is int and bid in blocks and isinstance(claim,str) and 3<=len(claim)<=840,
                "Unknown evidence block")
        unit,text=blocks[bid]
        hits.append(point(doc,unit,text,claim))
    require(not hits or 1<=len(set(answer["concepts"]))==len(answer["concepts"])<=4,
            "Choose 1–4 distinct concepts for substantive passages")
    return hits


def assemble(node,doc,ontology,parts,answers):
    require(len(answers)==len(parts),"Missing reading chunks")
    points,valid=[],[]
    for block,ans in zip(parts,answers):
        hits=_claims(doc,block,ans,ontology)
        if hits:
            valid.append(ans)
            points.extend(hits)
    require(len(points)>=2 and len({(p["unit"],p["offset"]) for p in points})>=2,
            "Need independent passages")
    main=valid[0]
    category=Counter(a["category"] for a in valid).most_common(1)[0][0]
    concepts=[t for t,_ in Counter(c for a in valid for c in a["concepts"]).most_common(4)]
    return dict(id=doc["id"],linked_work=node["id"],title=doc["title"],year=doc["year"],
                author=doc.get("author") or ", ".join(node["authors"]),url=doc["url"],
                doi=doc.get("doi",""),sha256=doc["sha256"],source=doc["source"],
                edition=doc.get("edition",doc["source"]),length=len(doc["paragraphs"]),chunks=len(parts),
                category=category,concepts=concepts,points=points,method=main["method"],
                thesis=main["thesis"],limit=valid[-1]["limit"])


def read_work(model,topic,ontology,node,doc,limit):
    from .wiki_provider import structured
    parts=chunks(doc,limit)
    receipts=[]
    for i,blocks in enumerate(parts):
        prompt,payload,fields=reading_request(topic,ontology,doc,blocks,i,len(parts))
        answer,receipt=structured(model,"reader",prompt,payload,fields)
        _claims(doc,blocks,answer,ontology)
        receipts.append(dict(answer=answer,context=receipt,input_sha256=digest(payload)))
    note=assemble(node,doc,ontology,parts,[r["answer"] for r in receipts])
    return dict(note=note,receipt=dict(document=doc["id"],result_sha256=digest(note),
                                      limit=limit,parts=receipts))


def verify_reader(s,node,note,receipt,doc=None):
    parts=receipt["parts"]
    require(receipt["document"]==note["id"] and receipt["result_sha256"]==digest(note)
            and 0<len(parts)==note["chunks"] and note["linked_work"]==node["id"] and
            note["category"] in s["ontology"]["categories"] and set(note["concepts"])<=set(s["ontology"]["concepts"])
            and len(note["points"])>=2,"Changed paper reading")
    for row in parts:
        require(row["context"]["role"]=="reader" and row["context"]["answer_sha256"]==digest(row["answer"])
                and row["context"]["handoff_sha256"]==row["input_sha256"],
                "Unverified reading")
    if doc is not None:
        slices=chunks(doc,receipt["limit"])
        for i,blocks in enumerate(slices):
            payload=reading_request(s["topic"],s["ontology"],doc,blocks,i,len(slices))[1]
            require(digest(payload)==parts[i]["input_sha256"],"Changed full text")
        require(assemble(node,doc,s["ontology"],slices,[r["answer"] for r in parts])==note,
                "Source passage or note changed")
