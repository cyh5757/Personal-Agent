"""Iterative scholarly wiki. Each checkpoint is a verifiable, resumable edition."""
from pathlib import Path
from urllib.parse import urlsplit
from typing import TypedDict

from .agent import check_provider
from .citations import _seed
from .research_protocol import digest, now, public_text, read, require, save
from .wiki_network import start, expand, verify_network
from .wiki_scout import choose, options, verify_plan
from .wiki_read import read_article, evidence, fetch, CACHE
from .wiki_sources import fetch_work, candidates
from .wiki_logic import assess, pairs, verify_relation
from .wiki_store import make_pages, write_pages


class Flow(TypedDict):
    phase: str


def _validate(seed,topic):
    public_text(topic)
    _seed(seed)
    if "://" in seed:
        url = urlsplit(seed)
        require(not (url.query or url.fragment), "Use an identifier or a public URL without query or fragment")
        public_text(url.path)
    else:
        public_text(seed,limit=512)


def _limits(depth, reads, branches):
    for name,value,maximum in (("depth",depth,6),("reads",reads,16),("expansions",branches,20)):
        require(type(value) is int and 1<=value<=maximum, f"{name} must be between 1 and {maximum}")


def _summary(s):
    from .wiki_attribution import displayed
    relations = [displayed(r) for r in s["relations"]]
    if s["mode"]=="local":
        return "metadata"
    if not any(s["graph"]["seed"] in (r["source"],r["target"]) for r in relations):
        return "blocked"
    return "reviewed" if not s["pending"] and all(r["accepted"] for r in relations) else "contested"


def _record(s,node,label,detail,*,quiet=False,**extra):
    s["trace"].append(dict(node=node,label=label,detail=detail,at=now(),**extra))
    if not quiet:
        print(f"[LangGraph] {label} · {detail[:105]}",flush=True)
    return {"phase":node}


def _write(s,folder):
    from .wiki import render
    s["finished"]=now()
    s["status"]=_summary(s)
    s["display_revision"]=1
    s["wiki"]=make_pages(s)
    write_pages(folder,s["wiki"])
    save(folder/"study.json",s)
    render(folder)


def _intent(s):
    return dict(seed=s["seed"],topic=s["topic"],created=s["created"],state="active")


def _bound(s,uid,doc):
    if uid==s["graph"]["seed"] and s.get("input_document"):
        upload=s["input_document"]
        require(upload["linked_work"]==uid and upload["id"]=="upload-"+doc["sha256"] and
                upload["id"]==doc["id"] and upload["doi"]==doc["doi"]==s["graph"]["nodes"][0]["doi"],
                "Upload does not identify the seed")
        return
    desc=candidates(s["graph"]).get(uid)
    require(desc and doc["doi"].lower()==desc["doi"].lower() and
            (doc["id"]==desc["id"] or (desc["kind"]=="open-kj" and doc["id"].startswith("open-kj-"))),
            "Reading does not identify the selected work")


def _restore(s):
    """Reacquire only missing public editions when an approved continuation moved machines."""
    nodes={n["id"]:n for n in s["graph"]["nodes"]}
    for n in s["readings"]:
        try:
            doc=fetch(n["id"],online=False)
        except (OSError,ValueError):
            require(not n["id"].startswith("upload-"),"Resume a supplied PDF on the original computer")
            doc=fetch_work(nodes[n["linked_work"]],online=True)
        require(doc["sha256"]==n["sha256"] and doc["id"]==n["id"],"Original publication changed")


def _read(s,model,uid):
    from .wiki import _align
    node = next(n for n in s["graph"]["nodes"] if n["id"]==uid)
    if uid==s["graph"]["seed"] and s.get("input_document"):
        doc=fetch(s["input_document"]["id"],online=False)
    else:
        doc=fetch_work(node,online=True)
    _bound(s,uid,doc)
    require(not any(doc["sha256"]==r["sha256"] or r["linked_work"]==uid or
                    doc.get("doi") and doc["doi"].lower()==r["doi"].lower() for r in s["readings"]),
            "Duplicate article")
    if doc["id"].startswith("arxiv-") and node["authors"]:
        doc=dict(doc, author=", ".join(node["authors"]))
    note,receipt=read_article(model,doc,s["topic"])
    note["linked_work"]=uid
    receipt["result_sha256"]=digest(note)
    s["readers"].append(receipt)
    s["readings"].append(note)
    _align(s)


def _transport_error(exc):
    chain = []
    while exc is not None and len(chain)<8:
        chain.append(type(exc).__name__)
        if isinstance(exc,PermissionError) and str(exc)=="budget exhausted":
            return "누적 비용 한도에 도달해 새 호출을 멈췄습니다."
        exc=exc.__cause__ or exc.__context__
    if "PermissionError" in chain or any(c in chain for c in
        ("APIConnectionError","APITimeoutError","APIStatusError","RateLimitError","AuthenticationError",
         "BadRequestError","InternalServerError","PermissionDeniedError","ServiceUnavailableError")):
        return "모델 호출 또는 승인 확인에 실패해 검증된 작업까지만 남겼습니다."
    return ""


def _process(s,model,folder,pdf):
    from langgraph.graph import StateGraph, START, END
    from langsmith import tracing_context
    from .wiki_pdf import ingest_pdf

    run = s["runs"][-1]
    base = len(s["rounds"])
    def resolve(_):
        if "graph" not in s:
            s["graph"]=start(s["seed"],online=True)
            if pdf is not None and model is not None:
                s["input_document"]=ingest_pdf(pdf,s["graph"],CACHE,approved=True)
        return _record(s,"resolve","출발 논문 확인" if not base else "이전 위키에서 계속",s["graph"]["nodes"][0]["title"])

    def plan(_):
        choices=options(s)
        if run["only_review"]:
            s["stop_reason"]="이전 판본에서 보류한 연결의 원문 재검토를 마쳤습니다."
            return {"phase":"done"}
        if sum(len(r["route"]["read"]) for r in s["rounds"][base:])>=run["max_reads"]:
            s["stop_reason"]="이번 실행의 원문 독해 시도 한도에 도달했습니다."
        elif not choices["follow"] and not choices["read"]:
            s["stop_reason"]="설정한 깊이와 확장 한도 안에서 새로 확인할 후보가 없습니다."
        elif len(s["rounds"])-base >= run["max_reads"]+run["max_expansions"]+2:
            s["stop_reason"]="사용할 수 있는 탐색 회차를 마쳤습니다."
        if s["stop_reason"]:
            return {"phase":"done"}
        try:
            route,agent=choose(s,model,choices)
        except (ValueError,KeyError,TypeError):
            s["stop_reason"]="다음 탐색 계획 형식을 확인하지 못해 이전 근거를 보존했습니다."
            return {"phase":"done"}
        s["rounds"].append(dict(number=len(s["rounds"])+1,choices=choices,route=route,agent=agent,
                                run=len(s["runs"]),at=now()))
        if agent:
            s["master"]=agent["answer"]
            s["plans"].extend(agent["plans"])
            s["calls"].extend(agent["calls"])
        if route["stop"]:
            s["stop_reason"]=route["why"]
        return _record(s,"plan",f"{len(s['rounds'])}차 탐색 계획",route["why"])

    def follow(_):
        nodes=len(s["graph"]["nodes"])
        for uid in s["rounds"][-1]["route"]["follow"]:
            expand(s["graph"],uid,online=True)
        added=len(s["graph"]["nodes"])-nodes
        return _record(s,"citations","인용과 관련 논문 추적",
                       f"새 논문 {added}편 · 현재 {nodes+added}편 · 연결 {len(s['graph']['edges'])}건")

    def analyze(_):
        branch=s["rounds"][-1]
        count=len(s["readings"])
        for uid in branch["route"]["read"]:
            print("[reader]",uid,flush=True)
            try:
                _read(s,model,uid)
                s["gaps"]=[p for p in s["gaps"] if p["id"]!=uid]
            except (ValueError, OSError) as exc:
                if isinstance(exc,PermissionError):
                    raise
                s["gaps"]=[p for p in s["gaps"] if p["id"]!=uid]
                s["gaps"].append(dict(id=uid,reason="원문 접근·판본·근거 확인 실패",error=type(exc).__name__,
                                      round=branch["number"]))
        ag=branch["agent"]
        return _record(s,"read","원문별 독립 독해",f"이번 회차 {len(s['readings'])-count}편 · 누적 {len(s['readings'])}편",
                       plan=ag["plans"][0],tools=[c["tool"] for c in ag["calls"]])

    def challenge(_):
        for a,b in list(pairs(s)):
            print("[논증 검토]",a,b,flush=True)
            try:
                relation=assess(model,s,a,b)
            except (ValueError,OSError) as exc:
                if isinstance(exc,PermissionError):
                    raise
                s["pending"].append(dict(source=a,target=b,reason="원문 대조 또는 응답 형식 확인 실패",round=len(s["rounds"])))
                continue
            s["relations"].append(relation)
            s["pending"]=[p for p in s["pending"] if (p["source"],p["target"])!=(a,b)]
        count=sum(r["accepted"] for r in s["relations"])
        return _record(s,"challenge","논증별 독립 검토",
                       f"동의 {count}건 · 이견과 유보 {len(s['relations'])-count}건 · 미완료 {len(s['pending'])}건")

    def checkpoint(_):
        branch=s["rounds"][-1]
        branch["totals"] = dict(nodes=len(s["graph"]["nodes"]),reads=len(s["readings"]),relations=len(s["relations"]))
        d=folder/"editions"/str(branch["number"]).zfill(3)
        d.mkdir(parents=True,exist_ok=False)
        save(d/"intent.json",_intent(s))
        _record(s,"checkpoint","위키 판본 저장",f"제{branch['number']}판 · 색인, 근거, 반론을 보관합니다.")
        s["stop_reason"]="중간 판본입니다. 다음 탐색은 이 지점에서 계속됩니다."
        _write(s,d)
        s["stop_reason"]=""
        return {"phase":"checkpoint"}

    def reexamine(_):
        from .wiki_recheck import recheck
        attempted=run["rechecks"]
        for i,r in enumerate(s["relations"]):
            if len(attempted)>=run["max_rechecks"]:
                break
            if r["accepted"] or "previous" in r or r["kind"]=="unresolved" or i in attempted:
                continue
            attempted.append(i)
            print("[근거 재검토]",r["source"],r["target"],flush=True)
            try:
                s["relations"][i]=recheck(model,s,r)
            except PermissionError:
                raise
            except (ValueError,KeyError,OSError,TypeError):
                continue
        completed=sum("previous" in s["relations"][i] for i in attempted)
        return _record(s,"recheck","이견이 있는 논증 재검토",
                       f"문맥을 넓혀 {completed}건 재검토 · 최초 이견 보존 · 전체 동의 {sum(r['accepted'] for r in s['relations'])}건")

    def attribution(_):
        from .wiki_attribution import investigate
        works={n["linked_work"]:n for n in s["readings"]}
        for r in s["relations"]:
            if "attribution" in r or len(run["attributed"])>=run["max_rechecks"]:
                continue
            try:
                result=investigate(model,works,r)
            except PermissionError:
                raise
            except (ValueError,OSError,KeyError):
                continue
            if result:
                r["attribution"]=result
                run["attributed"].append([r["source"],r["target"]])
        return _record(s,"attribution","발화 주체 대조",f"직접 반론과 문헌 소개 구분 · 별도 검토 {len(run['attributed'])}건")

    def publish(_):
        _record(s,"publish","위키 저장과 검사",s["stop_reason"])
        _write(s,folder)
        return {"phase":"publish"}

    machine=StateGraph(Flow)
    for name,fn in (("resolve",resolve),("plan",plan),("follow",follow),("read",analyze),
                    ("challenge",challenge),("checkpoint",checkpoint),("publish",publish)):
        machine.add_node(name,fn)
    machine.add_edge(START,"resolve")
    machine.add_conditional_edges("resolve",lambda _:"retry" if model is not None and base and
                                  (s["pending"] or list(pairs(s))) else "plan",["retry","plan"])
    def retry(state):
        s["pending"]=[]
        return challenge(state)
    machine.add_node("retry",retry)
    machine.add_edge("retry","plan")
    machine.add_node("recheck",reexamine)
    machine.add_conditional_edges("plan",lambda _:"follow" if not s["stop_reason"] else
          "recheck" if model is not None and run["max_rechecks"] and any(
              not r["accepted"] and "previous" not in r and r["kind"]!="unresolved" for r in s["relations"])
          else "attribution" if model is not None and run["max_rechecks"] and s["relations"]
          else "publish",["recheck","publish","follow","attribution"])
    machine.add_node("attribution",attribution)
    machine.add_edge("recheck","attribution")
    machine.add_edge("attribution","publish")
    machine.add_conditional_edges("follow",lambda _:"read" if model is not None else "checkpoint",["read","checkpoint"])
    machine.add_edge("read","challenge")
    machine.add_edge("challenge","checkpoint")
    machine.add_edge("checkpoint","plan")
    machine.add_edge("publish",END)
    app=machine.compile()
    s["workflow"]=app.get_graph().draw_mermaid()
    try:
        with tracing_context(enabled=False):
            app.invoke({"phase":"start"},config={"max_concurrency":1,"recursion_limit":250})
    except Exception as exc:
        reason = _transport_error(exc)
        if not reason or "graph" not in s or model is None or (folder/"study.json").exists():
            raise
        s["stop_reason"]=reason
        publish(None)


def build(seed,topic,folder,*,online=False,model=None,pdf=None,max_depth=3,max_reads=6,
          max_expansions=5,resume=None,retry_gaps=False,max_rechecks=3,only_review=False):
    if online is not True:
        raise PermissionError("Explicit public search approval required")
    _limits(max_depth,max_reads,max_expansions)
    require(type(max_rechecks) is int and 0<=max_rechecks<=6,"Allow 0–6 passage rechecks")
    require(not only_review or (resume and model is not None and max_rechecks),"Recheck needs an approved earlier run")
    mode="local" if model is None else "live" if check_provider(model,investigation=True,research=True) else "test"
    if resume is not None:
        from .wiki import verify
        resume=Path(resume)
        verify(resume)
        s=read(resume/"study.json")
        require(s["version"]==3 and s["mode"] in ("local",mode) and pdf is None,"Incompatible earlier edition")
        require(seed in (None,s["seed"]) and topic in (None,s["topic"]), "Keep the original research question")
        _validate(s["seed"],s["topic"])
        parent=digest(s)
        before=len(s["graph"]["history"])-1
        s["mode"]=mode
        if mode=="live":
            _restore(s)
    else:
        _validate(seed,topic)
        parent=None
        before=0
        s=dict(version=3,seed=seed,topic=topic,created=now(),mode=mode,runs=[],rounds=[],trace=[],
               readings=[],readers=[],relations=[],plans=[],calls=[],pending=[],gaps=[],human_review="pending",
               synthesis={},review={},blocker=None)
    s["runs"].append(dict(mode=mode,max_reads=max_reads,max_expansions=max_expansions,max_depth=max_depth,
                       max_rechecks=max_rechecks,only_review=only_review,rechecks=[],attributed=[],
                       before_rounds=len(s["rounds"]),retry_gaps=retry_gaps,
                       before_reads=len(s["readings"]),before_expansions=before,parent_sha256=parent,at=now()))
    s["stop_reason"]=""
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=False)
    save(folder/"intent.json",_intent(s))
    try:
        _process(s,model,folder,pdf)
    except Exception as exc:
        save(folder/"incomplete.json",dict(failure=type(exc).__name__,last_completed=len(list((folder/"editions").glob("*/checksums.json")))))
        raise
    return s


def verify_growth(s,*,originals=False):
    _validate(s["seed"],s["topic"])
    verify_network(s["graph"])
    require(s["status"]==_summary(s) and s["human_review"]=="pending", "Invalid review status")
    ids = {n["id"] for n in s["graph"]["nodes"]}
    context_ids = []
    planned_reads, planned_searches = set(),set()
    for i,r in enumerate(s["runs"],1):
        _limits(r["max_depth"],r["max_reads"],r["max_expansions"])
        active = [x for x in s["rounds"] if x["run"]==i]
        require(0<=len(r.get("rechecks",[]))<=r.get("max_rechecks",0)<=6 and
                len(r.get("attributed",[]))<=r.get("max_rechecks",0),"Recheck limit exceeded")
        require(not r.get("only_review") or not active,"Unrequested research during recheck")
        require(sum(len(x["route"]["follow"]) for x in active)<=r["max_expansions"],"Expansion limit exceeded")
        require(sum(len(x["route"]["read"]) for x in active)<=r["max_reads"],"Read limit exceeded")
    for i,step in enumerate(s["rounds"],1):
        require(step["number"]==i and 1<=step["run"]<=len(s["runs"]), "Invalid round")
        verify_plan(step)
        if step["agent"]:
            context_ids.extend(c["id"] for c in step["agent"]["contexts"])
        planned_reads.update(step["route"]["read"])
        planned_searches.update(step["route"]["follow"])
    require(set(s["graph"]["expanded"][1:]+s["graph"]["failed"])<=planned_searches<=ids,"Unplanned expansion")
    seen, hashes = set(),set()
    for n,r in zip(s["readings"],s["readers"],strict=True):
        uid = n["linked_work"]
        _bound(s,uid,n)
        require(uid in ids and uid in planned_reads and uid not in seen and n["sha256"] not in hashes and
                r["document"]==n["id"] and r["result_sha256"]==digest(n) and len(n["points"])==2,
                "Changed or unplanned reading")
        seen.add(uid)
        hashes.add(n["sha256"])
        context_ids.append(r["id"])
    if originals:
        evidence(s["readings"])
    links=set()
    for r in s["relations"]:
        key=frozenset((r["source"],r["target"]))
        require(key not in links,"Duplicate relation")
        links.add(key)
        if "previous" in r:
            from .wiki_recheck import verify_recheck
            verify_recheck(s,r,originals=originals)
            prior=r["previous"]
            context_ids.extend([prior["organizer"]["id"],prior["audit"]["contexts"][0]["id"]])
        else:
            verify_relation(s,r,originals=originals)
        context_ids.extend([r["organizer"]["id"],r["audit"]["contexts"][0]["id"]])
        if "attribution" in r:
            from .wiki_attribution import verify_attribution
            verify_attribution({n["linked_work"]:n for n in s["readings"]},r,originals=originals)
            context_ids.append(r["attribution"]["audit"]["contexts"][0]["id"])
    require(len(context_ids)==len(set(context_ids)), "Independent contexts reused")
    require(s["mode"]!="local" or not (s["readings"] or s["relations"] or context_ids),"Unapproved analysis")
    return s["status"]
