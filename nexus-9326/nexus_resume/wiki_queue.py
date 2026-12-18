"""Bounded, restartable workers. Only checksummed task results are reused; PDFs stay private."""
from concurrent.futures import CancelledError, ThreadPoolExecutor, as_completed
from pathlib import Path
import time
from threading import Event
from uuid import uuid4

from . import ROOT
from .research_protocol import digest, read, require, save
from .wiki_provider import provider_id, usage
from .wiki_corpus import read_work, taxonomy, vocabulary, verify_reader


def memorized(key, create, verify):
    folder=ROOT/".local"/"wiki-tasks"
    folder.mkdir(exist_ok=True,parents=True)
    path=folder/(digest(key)+".json")
    require(not path.is_symlink(),"Invalid job receipt")
    if path.is_file():
        hit=read(path)
        require(digest(hit["value"])==hit["digest"],"Changed task receipt")
        verify(hit["value"])
        return hit["value"]
    value=create()
    verify(value)
    temp=folder/(uuid4().hex+".tmp")
    save(temp,dict(value=value,digest=digest(value)))
    temp.replace(path)
    return value


def director(model,topic,network,*,on_tool=None):
    titles=[n["title"][:160] for n in network["nodes"]]
    def verify(state):
        vocabulary(state["results"])
        ctx=state["contexts"][0]
        require(ctx["role"]=="master" and ctx["answer_sha256"]==digest(state["answer"]) and
                ctx["handoff_sha256"]==digest(dict(topic=topic,titles=titles)) and
                any(c["tool"]=="set_ontology" and c["ok"] and c["receipt"]==digest(state["results"])
                    for c in state["calls"]),"Plan changed")
    return memorized(["master1",provider_id(model),topic,titles],
                     lambda:taxonomy(model,topic,network,on_tool=on_tool),verify)


class Cancelled(CancelledError):
    """A user stopped this run. Do not retry it or publish a partial wiki."""


def check_stop(stop_event):
    if stop_event is not None and stop_event.is_set():
        raise Cancelled("사용자가 연구를 중단했습니다.")


def pool(model,items,worker,label,threads=4,*,on_result=None,stop_event=None):
    """Retry local format errors once. Stop dispatch on provider/permission errors."""
    check_stop(stop_event)
    stop=Event()
    def run(key):
        for attempt in range(2):
            check_stop(stop_event)
            if stop.is_set():
                return None,"중단 · 다음 판본에서 재개"
            try:
                return worker(key),""
            except PermissionError:
                stop.set()
                return None,"비용·권한 한도에 도달"
            except (ValueError,TypeError,KeyError,OSError) as exc:
                if attempt:
                    return None,"근거 또는 응답 검증 실패 · "+type(exc).__name__
            except Exception as exc:
                kind=type(exc).__name__
                if kind in ("RateLimitError","APITimeoutError","InternalServerError","OpenAIAPIError") and not attempt:
                    if stop_event is None:
                        time.sleep(12)
                    else:
                        stop_event.wait(12)
                    continue
                if kind in ("RateLimitError","APITimeoutError","APIConnectionError","AuthenticationError",
                            "PermissionDeniedError","InternalServerError"):
                    stop.set()
                elif kind not in ("BadRequestError","OpenAIAPIError","APIStatusError","LengthFinishReasonError"):
                    raise
                return None,"모델 호출 실패 · "+kind
    local=provider_id(model).startswith("local:")
    out={}
    with ThreadPoolExecutor(max_workers=1 if local else threads) as executor:
        jobs={executor.submit(run,k):k for k in items}
        for f in as_completed(jobs):
            check_stop(stop_event)
            key=jobs[f]
            out[key]=f.result()
            if on_result is not None:
                on_result(key,*out[key],len(out))
                check_stop(stop_event)
            else:
                print(f"[{label} {len(out)}/{len(items)}]",key,out[key][1] or "OK",flush=True)
    return out


def process(model,topic,ontology,node,doc):
    name=provider_id(model)
    limit=14000 if name.startswith("local:") else 164000
    def check(row):
        verify_reader(dict(topic=topic,ontology=ontology),node,row["note"],row["receipt"],doc)
    key=["read1",name,topic,ontology,node["id"],doc["sha256"],digest(doc["paragraphs"]),limit]
    return memorized(key,lambda:read_work(model,topic,ontology,node,doc,limit),check)


def warm():
    """Populate verified read receipts only, for a standalone approved batch on a verified wiki."""
    import argparse
    from .wiki import verify
    from .wiki_provider import provider,add_provider_args
    from .wiki_growth import _validate
    from .wiki_harvest import acquire,verify_work
    parser=argparse.ArgumentParser()
    parser.add_argument("--resume",type=Path,required=True)
    parser.add_argument("--public-search",action="store_true")
    parser.add_argument("--cached-only",action="store_true")
    parser.add_argument("--catalogue-only",action="store_true")
    parser.add_argument("--compare-index",action="store_true")
    parser.add_argument("--neighbors",type=int,default=0)
    add_provider_args(parser)
    args=parser.parse_args()
    verify(args.resume)
    s=read(args.resume/"study.json")
    _validate(s["seed"],s["topic"])
    model=provider(args)
    require(model is not None,"Select a provider")
    try:
        ontology=director(model,s["topic"],s["graph"])["results"]
        print(ontology,flush=True)
        nodes={n["id"]:n for n in s["graph"]["nodes"]}
        if args.catalogue_only:
            from .wiki_sources import candidates
            available=candidates(s["graph"])
            nodes={uid:n for uid,n in nodes.items() if uid in available}
        docs={}
        def job(uid):
            n=nodes[uid]
            doc=acquire(n,online=not args.cached_only)
            verify_work(n,doc)
            docs[uid]=doc
            return process(model,s["topic"],ontology,n,doc)
        result=pool(model,nodes,job,"독해")
        print("독해 완료",sum(bool(x[0]) for x in result.values()))
        if args.compare_index:
            from .wiki_connections import candidates,compare
            notes={k:result[k][0]["note"] for k in nodes if result[k][0]}
            plan=candidates(dict(graph=s["graph"],readings=list(notes.values())),args.neighbors)
            def pair(key):
                a,b=key
                return compare(model,s["topic"],notes[a],notes[b],docs,plan[key])
            pool(model,plan,pair,"비교",threads=6)
    finally:
        print(usage(model),flush=True)


if __name__=="__main__":
    warm()
