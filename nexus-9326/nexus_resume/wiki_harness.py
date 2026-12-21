"""LangGraph coverage-first research loop with isolated proposal, challenge and escalation."""
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from copy import deepcopy
from functools import partial
from pathlib import Path
from typing import TypedDict

from .agent import check_provider
from .research_protocol import digest, now, read, require, save
from .wiki_connections import candidates, compare, verify_comparison
from .wiki_corpus import vocabulary, verify_reader
from .wiki_growth import _intent, _record, _validate
from .wiki_harvest import acquire, verify_work
from .wiki_network import start, expand, frontier, verify_network, admit
from .wiki_provider import provider_id, usage
from .wiki_queue import Cancelled, check_stop, director, pool, process
from .wiki_read import CACHE, fetch
from .wiki_scout import choose, reading_choices, verify_plan, verify_reading_choice
from .wiki_store import make_pages,write_pages
from . import wiki_support


class Step(TypedDict):
    phase:str


def _fields(row,keys):
    return {key:row[key] for key in keys if key in row}


def _point(row):
    return _fields(row,("url","label","claim"))


def _reading(note,docs=None):
    data=_fields(note,("linked_work","title","thesis","category","concepts","method","limit","edition"))
    data["points"]=[_point(p) for p in note["points"]]
    if docs:
        from .wiki_passages import excerpt
        for p,src in zip(data["points"],note["points"]):
            p.update(excerpt(docs[note["linked_work"]],src))
    return data


def _relation(row,docs=None):
    data=_fields(row,("source","target","kind","accepted","rationale","review"))
    if row.get("claim_check"):
        data["claim_check"]=_fields(row["claim_check"],("outcome","reason","checks","proof_sha256"))
    data["expanded_points"]={side:_point(p) for side,p in row["expanded_points"].items()}
    if docs:
        from .wiki_passages import excerpt
        for side,src in row["expanded_points"].items():
            data["expanded_points"][side].update(excerpt(docs[row[side]],src))
    # Keep an auditable sequence of public decisions. Do not expose provider payloads.
    data["decisions"]=[]
    seen=set()
    from .wiki_roles import CONTEXT, SKEPTIC, END
    roles={digest(CONTEXT+END):"context", digest(SKEPTIC+END):"skeptic"}
    def decision(ctx,answer):
        if not ctx or ctx["id"] in seen:
            return
        seen.add(ctx["id"])
        data["decisions"].append(dict(role=roles.get(ctx.get("prompt_sha256"),ctx["role"]),
            reason=answer.get("reason") or answer.get("rationale",""),
            challenge=answer.get("challenge") or answer.get("limit","")))
    def collect(r):
        if r.get("previous"):
            collect(r["previous"])
        decision(r.get("organizer"),r.get("proposal",{}))
        decision(r.get("referee"),r.get("decision",{}))
        for key in ("coding","act_reviews","convergence"):
            for review in r.get(key,[]):
                decision(review["context"],review["answer"])
    collect(row)
    if row.get("support_check"):
        audit=row["support_check"]
        data["support_check"]=_fields(audit,("outcome","reason"))
        for key in ("source","target","direction"):
            vote=audit["votes"].get(key)
            if vote:
                decision(vote["context"],vote["answer"])
    if row.get("claim_check",{}).get("checks"):
        data["decisions"].append(dict(role="claim_guard",reason=row["claim_check"]["reason"],
                                      challenge="각 지표의 원문 위치와 실험 조건을 따로 확인하세요."))
    return data


def _provisional(row,docs):
    if wiki_support.candidate(row):
        message="두 논문의 원문과 결론 방향을 각각 검증하고 있습니다."
        row=dict(row,accepted=False,kind="unresolved",review=message,rationale=message)
    return _relation(row,docs)


class _Progress:
    """Send public metadata, tool activity and validated notes, never worker inputs."""
    def __init__(self,on_event,stop_event):
        self.on_event=on_event
        self.stop_event=stop_event

    def __call__(self,phase,label,detail,**values):
        check_stop(self.stop_event)
        if self.on_event is not None:
            self.on_event(dict(phase=phase,label=label,detail=detail,**deepcopy(values)))
            check_stop(self.stop_event)

    def graph(self,phase,label,detail,graph):
        fields=("id","title","year","authors","url","doi","depth","cited_by_count","openalex_url","type")
        self(phase,label,detail,nodes=[_fields(n,fields) for n in graph["nodes"]],
             edges=[_fields(e,("source","target","kind")) for e in graph["edges"]])

    def tools(self,phase):
        actions={"write_todos":"연구 계획과 진행 상태를 갱신합니다.",
                 "plan_branch":"다음에 추적할 인용 경로를 선택합니다.",
                 "set_ontology":"논문에 공통으로 적용할 범주와 개념을 설정합니다."}
        if phase=="read":
            actions["plan_branch"]="확보한 원문 중 연구 질문과 가장 가까운 논문을 고릅니다."
        def started(name):
            self(phase,"마스터 에이전트",actions[name])
        return started if self.on_event is not None else None

    def batch(self,model,items,worker,label,on_result,threads=4):
        return pool(model,items,worker,label,threads,
                    on_result=on_result if self.on_event is not None else None,stop_event=self.stop_event)


def hold(row,reason):
    """A final evidence check can only withhold a proposal, never promote one."""
    require(row["accepted"] and not row.get("hold") and 8<=len(reason)<=650,"Invalid evidence hold")
    return dict(source=row["source"],target=row["target"],basis=row["basis"],kind="unresolved",
                source_point=row["source_point"],target_point=row["target_point"],cited=row["cited"],
                named=row["named"],accepted=False,hold=reason,review=reason,rationale=reason,
                expanded_points=row["expanded_points"],previous=row,
                decision=dict(accepted=False,reason=reason,challenge="이전 판단과 원문 대목을 함께 확인하세요."))


def _check_upload(upload,node,document):
    # ingest_pdf stores the raw digest in the upload ID, not in a separate field.
    require(upload["id"]==document["id"]=="upload-"+document["sha256"] and
            upload["linked_work"]==document["linked_work"]==node["id"] and
            upload["doi"]==document["doi"]==(node["doi"] or ""),"PDF mismatch")


def _upload(s,uid):
    if uid==s["graph"]["seed"]:
        return s.get("input_document")
    return next((a["document"] for a in s.get("admissions",[]) if a["document"]["linked_work"]==uid),None)


def check_admission(item,topic,parent,readings):
    doc,report=item["document"],item["report"]
    uid=doc["linked_work"]
    known={r["linked_work"] for r in readings}
    require(item["approved"] is True and item["report_sha256"]==digest(report)
            and report["study_sha256"]==parent and report["topic"]==topic
            and report["verdict"] in ("direct","partial") and report["uses"]
            and len(report["sources"])==2 and report["sources"][0]["id"]==uid
            and report["sources"][1]["id"] in known and uid not in known
            and report["linked_work"]==uid and doc["id"]=="upload-"+report["pdf_sha256"]
            and report["title"]==doc["title"] and len(set(report["receipts"]))>=2
            and all(re.fullmatch("[0-9a-f]{64}",r) for r in report["receipts"]),
            "Invalid admission approval or evidence")


def _document(s,node,online):
    upload=_upload(s,node["id"])
    if upload:
        doc=fetch(upload["id"],online=False)
        _check_upload(upload,node,doc)
        return doc
    doc=acquire(node,online=online)
    verify_work(node,doc)
    return doc


def _status(s):
    linked={u for r in s["relations"] if r["accepted"] for u in [r["source"],r["target"]]}
    if s["graph"]["seed"] not in linked:
        return "blocked"
    return "contested" if s["pending"] or any(not r["accepted"] for r in s["relations"]) else "reviewed"


def _guard(row,docs,admissions):
    from .wiki_claims import check
    if not row["accepted"]:
        return row
    receipt=check(row,docs,admissions)
    if receipt["outcome"]=="hold":
        row=hold(row,receipt["reason"])
    return dict(row,claim_check=receipt)


def _verify_guard(row,docs,admissions):
    from .wiki_claims import check
    certificate=row.get("claim_check")
    if row["accepted"] or certificate is not None:
        require(isinstance(certificate,dict),"Missing claim check")
        base={k:v for k,v in row.items() if k!="claim_check"}
        original=base["previous"] if base.get("hold") else base
        result=check(original,docs,admissions,recorded=certificate.get("observed"))
        require(result==certificate and original["accepted"] and
                (result["outcome"]=="hold")==bool(base.get("hold")) and
                (not base.get("hold") or base["hold"]==result["reason"]),"Changed metric check")


def screen(s,docs=None):
    """Escalate secondary analyses when a proposed link requires independent observations."""
    secondary={n["linked_work"] for n in s["readings"] if re.search(
        r"\b(survey|review|primer|introduction to the debate|state of the art)\b|문헌\s*고찰|체계적\s*검토",
        n["title"],re.I)}
    for i,row in enumerate(s["relations"]):
        if row["accepted"] and row["kind"]=="supports" and secondary.intersection([row["source"],row["target"]]):
            s["relations"][i]=hold(row,"문헌고찰·개관 논문이 포함되어 있습니다. 기존 결과를 재인용했을 가능성이 있어 독립적인 지지로 세지 않았습니다.")
        elif docs is not None:
            s["relations"][i]=_guard(row,docs,s.get("admissions",[]))


def _tasks(s):
    n=len(s["graph"]["nodes"])
    count=len(s["readings"])
    found=sum(bool(x["edition"]) for x in s["coverage"])
    accepted=sum(r["accepted"] for r in s["relations"])
    checks=len(s["relations"])
    return [dict(label="판본 확보",done=found,total=n,detail="제목·저자·식별자 또는 공개 판본 출처를 확인합니다."),
            dict(label="원문 독해",done=count,total=found,detail=f"본문 {sum(x['chunks'] for x in s['readings'])}구간을 독립적으로 읽고 근거 위치를 대조했습니다."),
            dict(label="전체 조합 검토",done=s["pair_count"],total=s["pair_count"],detail="공통 개념·어휘와 인용을 기준으로 원문 대조 대상을 골랐습니다."),
            dict(label="두 원문 대조",done=checks,total=checks+len(s["pending"]),detail="비교자와 독립 검토자가 각각 양쪽의 본문을 확인합니다."),
            dict(label="논증 검토 동의",done=accepted,total=checks,detail="이견과 유보는 지도에서 별도로 확인할 수 있습니다.")]


def _update(s,model):
    count=len(s["readings"])
    s["pair_count"]=count*(count-1)//2
    s["gaps"]=[dict(id=r["id"],reason=r["reason"]) for r in s["coverage"] if r["status"]!="read"]
    s["tasks"]=_tasks(s)
    s["status"]=_status(s)
    s["runs"][-1]["usage"]=usage(model)
    s["finished"]=now()


def _publish(s,dest,model):
    from .wiki import render
    from .wiki_roles import catalog
    # A follow-up may reuse a verified relation made under an earlier prompt.
    current=catalog()
    known={e["prompt"] for e in current}
    s["prompts"]=current+[e for e in s.get("prompts",[]) if e["prompt"] not in known and e["role"]!="selector"]
    if s.get("focus",{}).get("agent"):
        s["prompts"].append(dict(role="selector",label="독해 순서 선정",mode="직렬 · 독해 직전",
            objective="확보한 미독 원문에서 연구 질문과 관련이 큰 논문을 고릅니다.",
            prompt=s["focus"]["agent"]["contexts"][0]["prompt"]))
    _update(s,model)
    s["wiki"]=make_pages(s)
    write_pages(dest,s["wiki"])
    save(dest/"study.json",s)
    render(dest)


_EXHAUSTED="추가로 읽을 수 있는 원문이 남아 있지 않습니다."


def _manual_reason(uid):
    return f"사용자가 선택한 {uid} 논문 한 편을 추가로 읽고 기존 근거와 대조합니다."


def _focus_inputs(s,retained):
    run=s["runs"][-1]
    mode=run["focus"]
    available=[c["id"] for c in s["coverage"] if c["edition"] and c["id"] not in retained
               and c["id"] not in run.get("excluded",())]
    limit=(2 if run["parent_sha256"] else 3) if mode=="auto" else 1
    root=run.get("admit")
    if root:
        direct={u for e in s["graph"]["edges"] if e["kind"]=="cites" and root in (e["source"],e["target"])
                for u in (e["source"],e["target"])}
        available=[u for u in available if u==root or u in direct]
        require(root in available,"Missing approved PDF")
        s=dict(s, graph=dict(s["graph"],seed=root))
        limit=3
    choices=reading_choices(s,available,min(limit,run["max_reads"] or limit))
    if root:
        choices["admission"]=True
    return dict(topic=s["topic"],graph=s["graph"],readings=list(retained.values())),choices


def _focus_step(s,model,notes,previous,progress):
    request=s["runs"][-1]["focus"]
    retained={uid:row["note"] for uid,row in notes.items()}
    context,choices=_focus_inputs(s,retained)
    agent={}
    if request!="auto":
        require(request in choices["read"],"Only a cached unread work can be added")
        selected,why=[request],_manual_reason(request)
    elif choices["read"]:
        progress("read","독해 후보 비교",f"확보한 미독 원문 {len(choices['read'])}편에서 연구 질문과 직접 연결되는 논문을 고릅니다.")
        route,agent=choose(context,model,choices,on_tool=progress.tools("read"))
        selected,why=route["read"],route["why"]
    else:
        selected,why=[],_EXHAUSTED
    stages=list(previous.get("focus",{}).get("stages",[]))
    added=len(retained)-sum(step["count"] for step in stages)
    if added:
        stages.append(dict(count=added,neighbors=previous["runs"][-1]["neighbors"]))
    s["focus"]=dict(mode="auto" if request=="auto" else "manual",retained=list(retained),choices=choices,
                    selected=selected,why=why,agent=agent,stages=stages)
    progress("read","독해 순서 선정",why,selected=selected)
    return selected


def _verify_focus(s,notes,ids):
    run=s["runs"][-1]
    request=run.get("focus")
    if request is None:
        require("focus" not in s,"Unexpected reading selection")
        return
    record=s["focus"]
    retained={uid:n for uid,n in notes.items() if uid in record["retained"]}
    require(list(retained)==record["retained"] and (run["parent_sha256"] or not retained),
            "Changed prior reading set")
    context,choices=_focus_inputs(s,retained)
    selected=record["selected"]
    # Early v4 snapshots used graph order and recalculated all neighbors without a stage history.
    expected=list(retained)+[k for k in selected if k in notes]
    require(choices==record["choices"] and set(notes)==set(expected)
            and ("stages" not in record or list(notes)==expected)
            and record["mode"]==("auto" if request=="auto" else "manual")
            and all(c["status"]=="pending" for c in s["coverage"]
                    if c["id"] in choices["read"] and c["id"] not in selected),
            "Changed reading scope")
    if request!="auto":
        require(run["parent_sha256"] and request in choices["read"] and selected==[request] and
                record["why"]==_manual_reason(request) and not record["agent"],"Changed manual selection")
    elif choices["read"]:
        require(record["agent"],"Missing reading plan")
        ids.append(verify_reading_choice(context,record))
    else:
        require(not selected and not record["agent"] and record["why"]==_EXHAUSTED,"Invalid empty selection")


def _comparisons(s):
    """Replay each step's neighbor selection without displacing previously verified pairs."""
    run=s["runs"][-1]
    if not s.get("focus",{}).get("stages"):
        return candidates(s,run["neighbors"])
    readings=s["readings"]
    stages=s["focus"]["stages"]
    previous=len(s["focus"]["retained"])
    require(all(type(step["count"]) is int and step["count"]>0 for step in stages)
            and sum(step["count"] for step in stages)==previous,"Invalid reading stages")
    result={}
    start=0
    for step in [*stages,dict(count=len(readings)-previous,neighbors=run["neighbors"])]:
        end=start+step["count"]
        fresh={n["linked_work"] for n in readings[start:end]}
        if fresh:
            # Preserve the citation context at the time of each earlier comparison.
            cutoff=next((a["edge_count"] for a in s.get("admissions",[]) if a["prior"]>=end),None)
            cohort=dict(graph=dict(edges=s["graph"]["edges"][:cutoff]),readings=readings[:end])
            for pair,basis in candidates(cohort,step["neighbors"]).items():
                if fresh.intersection(pair):
                    result[pair]=basis
            for a in s.get("admissions",[]):
                root=a["document"]["linked_work"]
                if root in fresh:
                    for n in readings[:start]:
                        other=n["linked_work"]
                        if (other,root) not in result:
                            result.setdefault((root,other),"승인한 첨부 원문과 기존 독해 대조")
        start=end
    return result


def _run(s,model,folder,pdf,read_limit,online,previous,progress):
    from langgraph.graph import StateGraph,START,END
    from langsmith import tracing_context
    from .wiki_pdf import ingest_pdf
    from .wiki_refine import refine, priority
    run=s["runs"][-1]
    record=partial(_record,s,quiet=progress.on_event is not None)
    docs,failed={},{}
    notes={}
    pairs={}
    queued=[]
    old_notes={n["linked_work"]:(n,r) for n,r in zip(previous.get("readings",[]),previous.get("readers",[]))}
    old_relations={}
    for row in previous.get("relations",[]):
        # Replay the underlying review, then reapply the current admission limits at publication.
        row=wiki_support.underlying(row)
        if row.get("claim_check"):
            row=row["previous"] if row.get("hold") else {k:v for k,v in row.items() if k!="claim_check"}
        old_relations[row["source"],row["target"]]=row
    focus=run.get("focus")
    prior={c["id"]:c for c in previous.get("coverage",[])} if focus else {}

    def resolve(_):
        progress("resolve","기준 논문 확인","논문 식별자와 서지 정보를 대조합니다.")
        if not s.get("graph"):
            s["graph"]=start(s["seed"],online=True)
        if run.get("admit"):
            uid=run["admit"]
            progress("admit","승인한 논문 인용망 조사","참고문헌과 이 논문을 인용한 후속 연구를 조회합니다.")
            g=s["graph"]
            entry=s["admissions"][-1]
            admit(g,uid,entry["report_sha256"],online=online,**({"cites":entry["cites"]} if entry.get("cites") else {}))
            links=[e for e in g["edges"] if e["kind"]=="cites"]
            refs=sum(e["source"]==uid for e in links)
            citing=sum(e["target"]==uid for e in links)
            progress.graph("admit","직접 인용 확인",f"참고문헌 {refs}편 · 이 논문을 인용한 연구 {citing}편",g)
        check_stop(progress.stop_event)
        if pdf:
            s["input_document"]=ingest_pdf(pdf,s["graph"],CACHE,approved=True)
        progress.graph("resolve","기준 논문 확인",s["graph"]["nodes"][0]["title"],s["graph"])
        return record("resolve","연구 범위 확인",s["graph"]["nodes"][0]["title"])

    def discover(_):
        left=run["max_expansions"]-sum(len(r["route"]["follow"]) for r in s["rounds"])
        follow=frontier(s["graph"],run["max_depth"])[:22]
        if not follow or not left:
            return {"phase":"classify"}
        progress("discover","탐색 경로 계획",f"관련 논문 {len(follow)}편에서 다음 탐색 대상을 선정합니다.")
        options=dict(follow=follow,read=[],follow_limit=min(2,left),read_limit=0,root=s["graph"]["seed"])
        route,agent=choose(s,model,options,on_tool=progress.tools("discover"))
        progress("discover","후속 문헌 탐색",route["why"])
        s["rounds"].append(dict(number=len(s["rounds"])+1,choices=options,route=route,agent=agent,run=1,at=now()))
        for uid in route["follow"]:
            before=len(s["graph"]["nodes"])
            expand(s["graph"],uid,online=True)
            n=len(s["graph"]["nodes"])
            progress.graph("discover","인용망 확장",f"{uid}에서 {n-before}편 추가 · 누적 {n}편",s["graph"])
        s["rounds"][-1]["totals"]=dict(nodes=len(s["graph"]["nodes"]),reads=0,relations=0)
        record("plan","후속 문헌 탐색",route["why"])
        return {"phase":"classify" if route["stop"] else "discover"}

    def classify(_):
        progress("classify","연구 범주 설계","연구 질문을 바탕으로 분류 기준과 공통 개념을 정합니다.")
        plan=previous.get("director") or director(model,s["topic"],s["graph"],on_tool=progress.tools("classify"))
        s.update(director=plan,ontology=plan["results"],master=plan["answer"],calls=plan["calls"],plans=plan["plans"])
        progress("classify","개념 체계 확정",s["ontology"]["question"],ontology=s["ontology"])
        return record("plan","범주와 개념 설계",s["ontology"]["question"],plan=plan["plans"][0],
                      tools=[c["tool"] for c in plan["calls"]])

    def harvest(_):
        def obtain(node):
            check_stop(progress.stop_event)
            if _upload(s,node["id"]):
                # A missing or mismatched upload must not be treated as a paywalled neighbor.
                return _document(s,node,online),""
            if node["id"] in prior and not prior[node["id"]]["edition"]:
                return None,prior[node["id"]]["reason"]
            try:
                return _document(s,node,online and node["id"] not in prior),""
            except (ValueError,OSError,KeyError) as exc:
                if node["id"] in prior:
                    return None,"보관한 원문과 판본을 다시 확인하지 못했습니다."
                return None,("공개 판본을 확보하지 못했습니다." if isinstance(exc,OSError) else
                             "지원하는 출처에서 판본·본문 일치를 확인하지 못했습니다.")
        nodes=s["graph"]["nodes"]
        seen=set()
        progress("harvest","공개 판본 확보","각 논문의 식별자와 본문을 대조합니다.",done=0,total=len(nodes))
        with ThreadPoolExecutor(max_workers=3) as executor:
            jobs={executor.submit(obtain,node):node for node in nodes}
            collected={}
            for job in as_completed(jobs):
                node=jobs[job]
                doc,why=collected[node["id"]]=job.result()
                progress("harvest","판본 확인" if doc else "원문 미확보",
                         node["title"]+(" · "+why if why else ""),done=len(collected),total=len(nodes))
            # Keep the original seed-first order when two candidates return identical text.
            for node in nodes:
                check_stop(progress.stop_event)
                uid=node["id"]
                doc,why=collected[uid]
                if doc and doc["sha256"] in seen:
                    doc,why=None,"이미 확보한 판본과 본문이 같습니다."
                if doc:
                    docs[uid]=doc
                    seen.add(doc["sha256"])
                    if uid in old_notes and old_notes[uid][0]["sha256"]==doc["sha256"]:
                        n,receipt=old_notes[uid]
                        verify_reader(s,node,n,receipt,doc)
                        notes[uid]=dict(note=n,receipt=receipt)
                    else:
                        queued.append(uid)
                s["coverage"].append(dict(id=uid,status="pending" if doc else "failed",reason=why,
                                          edition=doc.get("edition",doc["source"]) if doc else ""))
        if focus:
            require(set(old_notes)==set(notes),"A previously verified original changed or is missing")
            require(prior or s["graph"]["seed"] in docs,"No verified seed edition")
            queued[:]=_focus_step(s,model,{uid:notes[uid] for uid in old_notes},previous,progress)
            record("focus","독해 순서 선정",s["focus"]["why"],selected=list(queued))
        elif read_limit:
            del queued[read_limit:]
        total=len(notes)+len(queued)
        progress("read","범주별 원문 독해",f"판본 {len(docs)}편 확보 · 독해 대상 {total}편",done=0,total=total)
        for done,row in enumerate(notes.values(),1):
            progress("read","이전 독해 검증",row["note"]["title"],done=done,total=total,reading=_reading(row["note"],docs))
        return record("citations","공개 판본 확보",f"{len(nodes)}편 전체 확인 · 판본 {len(docs)}편 확보")

    def read_batch(_):
        before=len(notes)+len(failed)
        total=before+len(queued)
        size=1 if focus and queued[:1]==[run.get("admit",s["graph"]["seed"])] else 16
        group=queued[:size]
        del queued[:size]
        index={n["id"]:n for n in s["graph"]["nodes"]}
        def read_one(uid):
            return process(model,s["topic"],s["ontology"],index[uid],docs[uid])
        def completed(uid,row,error,done):
            if row:
                progress("read","독해 노트 추가",row["note"]["title"],done=before+done,total=total,
                         reading=_reading(row["note"],docs))
            else:
                progress("read","독해 보류",index[uid]["title"]+" · "+error,done=before+done,total=total)
        result=progress.batch(model,group,read_one,"원문",completed)
        for uid,(row,error) in result.items():
            if row:
                notes[uid]=row
            else:
                failed[uid]=error
        if any("한도" in msg or "중단" in msg for msg in failed.values()):
            queued.clear()
        return record("read","범주별 독해와 위치 검사",f"검증된 독해 {len(notes)}편 · 남은 작업 {len(queued)}편")

    def select(_):
        check_stop(progress.stop_event)
        require(not run.get("admit") or run["admit"] in notes,"Unverified admission reading")
        for c in s["coverage"]:
            uid=c["id"]
            if uid in notes:
                c.update(status="read",reason="모든 본문 구간과 근거 위치 확인")
            elif uid in failed:
                c.update(status="failed",reason=failed[uid])
            elif uid in docs:
                c["reason"]=("원문 확보 완료 · 다음 독해 대상으로 선택할 수 있습니다." if focus else
                             "이번 독해 범위 밖에 있어 다음 판본에서 재개합니다.")
        order=([*old_notes,*s["focus"]["selected"]] if focus else [c["id"] for c in s["coverage"]])
        for uid in order:
            if uid in notes:
                s["readings"].append(notes[uid]["note"])
                s["readers"].append(notes[uid]["receipt"])
        pairs.update(_comparisons(s))
        restored=set()
        if focus and previous:
            for (a,b),row in old_relations.items():
                check_stop(progress.stop_event)
                verify_comparison(s["topic"],row,notes[a]["note"],notes[b]["note"],pairs[a,b],docs)
                s["relations"].append(row)
                restored.add((a,b))
            s["pending"].extend(previous["pending"])
            restored.update((r["source"],r["target"]) for r in s["pending"])
        queued.extend(k for k in pairs if k not in restored)
        n=len(notes)
        progress("compare","논증 비교 대상 선정",f"전체 {n*(n-1)//2}쌍 중 {len(queued)}쌍을 새로 검토합니다.",
                 done=len(restored),total=len(pairs))
        return record("organize","논증 비교 대상 선정",f"{n*(n-1)//2}쌍을 비교해 {len(pairs)}쌍의 본문을 대조합니다.")

    def compare_batch(_):
        before=len(s["relations"])+len(s["pending"])
        group=queued[:36]
        del queued[:36]
        def check(key):
            a,b=key
            left,right=notes[a]["note"],notes[b]["note"]
            old=old_relations.get(key)
            if old and old["basis"]==pairs[key]:
                try:
                    verify_comparison(s["topic"],old,left,right,pairs[key],docs)
                    return old
                except ValueError:
                    pass
            return compare(model,s["topic"],left,right,docs,pairs[key])
        def completed(key,row,reason,done):
            if row:
                data=_provisional(row,docs)
                label="지지 후보 검증 대기" if wiki_support.candidate(row) else "독립 검토 동의" if row["accepted"] else "판단 유보"
                progress("compare",label,data["review"],done=before+done,total=len(pairs),relation=data)
            else:
                progress("compare","비교 보류",f"{key[0]} → {key[1]} · {reason}",done=before+done,total=len(pairs))
        results=progress.batch(model,group,check,"논증",completed,threads=6)
        for key in group:
            row,reason=results[key]
            if row:
                s["relations"].append(row)
            else:
                s["pending"].append(dict(source=key[0],target=key[1],reason=reason))
        if any("한도" in why or "중단" in why for _,why in results.values()):
            s["pending"].extend(dict(source=a,target=b,reason="다음 판본에서 재개") for a,b in queued)
            queued.clear()
        return record("challenge","독립 검토",f"제안과 검토 {len(s['relations'])}쌍 · 남은 작업 {len(queued)}쌍")

    def review_batch(order,worker,label):
        total=len(order)
        progress("recheck",label,f"추가 검토 대상 {total}쌍",done=0,total=total)
        def completed(i,row,reason,done):
            if row:
                data=_provisional(row,docs)
                progress("recheck",label,data["review"],done=done,total=total,relation=data)
            else:
                progress("recheck",label,reason,done=done,total=total)
        results=progress.batch(model,order,worker,label,completed,threads=5)
        for i in order:
            row,reason=results[i]
            if row:
                s["relations"][i]=row
            else:
                run["recheck_errors"].append(dict(index=i,reason=reason))
        return results

    def review_order(indices):
        retained=len(old_relations) if focus else 0
        return [i for i in indices if i>=retained][:run["max_rechecks"]]

    def recheck(_):
        order=review_order(priority(s))
        def revise(i):
            row=s["relations"][i]
            return refine(model,s["topic"],row,notes[row["source"]]["note"],notes[row["target"]]["note"],docs)
        result=review_batch(order,revise,"인용 문맥 재검토")
        return record("recheck","인용 문맥과 발화 주체 재검토",f"쟁점 {len(order)}건 중 {sum(bool(x[0]) for x in result.values())}건 추가 대조")

    def attribute(_):
        from .wiki_speaker import tasks,classify
        order=review_order(tasks(s,notes,docs))
        def code(i):
            r=s["relations"][i]
            return classify(model,r,notes[r["source"]]["note"],notes[r["target"]]["note"],docs)
        results=review_batch(order,code,"발화 주체 독립 판독")
        count=sum(bool(results[i][0] and results[i][0].get("speaker_agreement")) for i in order)
        return record("attribution","발화 주체 독립 판독",f"명시적 인용 {len(order)}쌍을 두 번 독립 판독 · 역할과 대상 근거 일치 {count}쌍")

    def audit_acts(_):
        from .wiki_acts import request, classify
        def args(r):
            return r,notes[r["source"]]["note"],notes[r["target"]]["note"],docs
        order=review_order(i for i,r in enumerate(s["relations"]) if "act_audit" not in r and not r.get("hold")
                           and not r.get("convergence") and request(*args(r)))
        review_batch(order,lambda i:classify(model,*args(s["relations"][i])),"인용 행위와 추론 범위 검토")
        return record("scope","인용 행위와 추론 범위 분리",f"대상 {len(order)}쌍 · 소개·이의·독립 근거를 따로 판독합니다.")

    def convergence(_):
        from .wiki_convergence import order,evaluate
        todo=review_order(order(s))
        def test(i):
            r=s["relations"][i]
            return evaluate(model,r,notes[r["source"]]["note"],notes[r["target"]]["note"],docs)
        review_batch(todo,test,"독립 근거 대조")
        return record("convergence","연구별 자체 결과 대조",f"공통 명제 후보 {len(todo)}건 · 두 연구의 독립 근거와 적용 범위 확인")

    def publish(_):
        progress("verify","최종 근거 검토","문헌고찰에서 재인용한 결과를 독립 근거로 세지 않았는지 확인합니다.")
        before=list(s["relations"])
        screen(s,docs)
        todo=[i for i,r in enumerate(s["relations"]) if wiki_support.candidate(r)]
        if todo:
            def assess(i):
                return wiki_support.assess(model,s["relations"][i],docs)
            def checked(i,cert,reason,done):
                progress("verify","두 원문과 결론 방향 대조",cert["reason"] if cert else wiki_support.INCOMPLETE,
                         done=done,total=len(todo))
            outcomes=progress.batch(model,todo,assess,"지지 근거 검증",checked,threads=4)
            for i in todo:
                s["relations"][i]=wiki_support.apply(s["relations"][i],outcomes[i][0])
        for old,row in zip(before,s["relations"]):
            if row.get("support_check"):
                progress("verify","두 원문 검증 완료" if row["accepted"] else "지지 판단 보류",
                         row["support_check"]["reason"],relation=_relation(row,docs))
            elif old is not row and (not row["accepted"] or row.get("claim_check",{}).get("checks")):
                progress("verify","독립 근거 판단 유보" if not row["accepted"] else "지표별 원문 대조",
                         row.get("claim_check",{}).get("reason",row["review"]),relation=_relation(row,docs))
        accepted=sum(r["accepted"] for r in s["relations"])
        s["stop_reason"]=f"독해 {len(notes)}편 · 검토 동의 {accepted}건 · 판단 유보 {len(s['relations'])-accepted}건 · 미완료 비교 {len(s['pending'])}건"
        record("publish","위키 작성 및 검증",s["stop_reason"])
        progress("publish","위키 작성 및 검증",s["stop_reason"])
        if progress.on_event is not None:
            from .wiki_passages import collect
            s["excerpts"]=collect(s,docs)
        _publish(s,folder,model)
        return {"phase":"end"}

    flow=StateGraph(Step)
    for f in (resolve,discover,classify,harvest,read_batch,select,compare_batch,recheck,attribute,audit_acts,convergence,publish):
        flow.add_node(f.__name__,f)
    for a,b in [(START,"resolve"),("resolve","discover"),("classify","harvest"),("harvest","read_batch"),
                ("select","compare_batch"),("recheck","attribute"),("attribute","audit_acts"),
                ("audit_acts","convergence"),("convergence","publish"),("publish",END)]:
        flow.add_edge(a,b)
    flow.add_conditional_edges("discover",lambda x:x["phase"],["discover","classify"])
    flow.add_conditional_edges("read_batch",lambda _:"read_batch" if queued else "select",["read_batch","select"])
    flow.add_conditional_edges("compare_batch",lambda _:"compare_batch" if queued else "recheck",["compare_batch","recheck"])
    app=flow.compile()
    s["workflow"]=app.get_graph().draw_mermaid()
    with tracing_context(enabled=False):
        app.invoke({"phase":"resolve"},config={"recursion_limit":600,"max_concurrency":1})


def build(seed,topic,folder,*,model,online=False,resume=None,pdf=None,max_depth=3,max_expansions=3,
          max_reads=None,neighbors=3,max_rechecks=24,cached_only=False,on_event=None,stop_event=None,focus=None,
          admission=None,excluded=()):
    """Emit run-local snapshots and note/edge upserts. A set stop_event raises Cancelled."""
    from .wiki import verify
    check_stop(stop_event)
    if online is not True or model is None:
        raise PermissionError("Approve public research and select a model")
    check_provider(model,investigation=True,research=True)
    require(1<=max_depth<=6 and 0<=max_expansions<=20 and 0<=neighbors<=12 and 0<=max_rechecks<=150
            and (max_reads is None or 1<=max_reads<=150),"Invalid work limit")
    require(not cached_only or (resume and not max_expansions),"Cached reuse requires a frozen edition")
    require(focus is None or focus=="auto" or
            (resume and isinstance(focus,str) and re.fullmatch(r"W[1-9][0-9]{0,16}",focus)),
            "Invalid reading selection")
    require(not (focus and resume) or cached_only or admission,"Incremental reading requires cached originals")
    require(admission is None or (resume and focus=="auto" and not cached_only and not max_expansions),
            "Admission requires a verified parent and a bounded discovery")
    previous={}
    parent=None
    if resume:
        verify(Path(resume))
        previous=read(Path(resume)/"study.json")
        if focus:
            require(previous["version"]==4,"Incremental reading requires verified coverage")
            require(focus=="auto" or any(c["id"]==focus and c["edition"] and c["status"]!="read"
                                         for c in previous["coverage"]),"Select one available unread work")
        require(previous["version"] in (3,4) and seed in (None,previous["seed"]) and
                topic in (None,previous["topic"]) and pdf is None,"Keep the original research question")
        seed,topic=previous["seed"],previous["topic"]
        parent=digest(previous)
        previous={k:v for k,v in previous.items() if previous["version"]==4 or k in ("graph","created","input_document")}
    _validate(seed,topic)
    provider=provider_id(model)
    run=dict(provider=provider,claim_checks=1,support_policy=wiki_support.POLICY,max_depth=max_depth,max_expansions=max_expansions,neighbors=neighbors,
             max_reads=max_reads,parent_sha256=parent,at=now(),max_rechecks=max_rechecks,recheck_errors=[])
    if focus:
        run["focus"]=focus
        if excluded:
            require(resume and all(re.fullmatch(r"W[1-9][0-9]{0,16}",u) for u in excluded),"Invalid exclusions")
            run["excluded"]=sorted(set(excluded))
    s=dict(version=4,seed=seed,topic=topic,created=previous.get("created",now()),runs=[run],
           mode="on_device" if provider.startswith("local:") else "test" if provider=="test" else "live",
           trace=[],rounds=[],plans=[],calls=[],coverage=[],readings=[],readers=[],relations=[],
           pending=[],human_review="pending",gaps=[],synthesis={},review={},blocker=None)
    for key in ("graph","input_document","admissions","prompts"):
        if key in previous:
            s[key]=deepcopy(previous[key])
    if admission is not None:
        check_admission(admission,topic,parent,previous["readings"])
        run["admit"]=admission["document"]["linked_work"]
        s.setdefault("admissions",[]).append(dict(admission,prior=len(previous["readings"]),
            edge_count=len(s["graph"]["edges"]),parent_sha256=parent,at=run["at"]))
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=False)
    save(folder/"intent.json",_intent(s))
    _run(s,model,folder,pdf,max_reads,not cached_only,previous,_Progress(on_event,stop_event))
    return s


def verify_harness(s,*,originals=False):
    """Rebuild coverage, ontology edges and all comparisons independently of the UI or model."""
    _validate(s["seed"],s["topic"])
    verify_network(s["graph"])
    run=s["runs"][-1]
    plan=s["director"]
    if run.get("support_policy") or any(p["role"]=="support_direction" for p in s.get("prompts",[])):
        require(run.get("support_policy")==wiki_support.POLICY,"Changed support policy")
    if s.get("prompts"):
        available={digest(entry["prompt"]) for entry in s["prompts"]}
        def check_prompts(obj):
            if isinstance(obj,dict):
                if "prompt_sha256" in obj:
                    require(obj["prompt_sha256"] in available,"Unlisted worker instructions")
                for item in obj.values():
                    check_prompts(item)
            elif isinstance(obj,list):
                for item in obj:
                    check_prompts(item)
        check_prompts([s["relations"],s["readers"]])
        require(digest(plan["contexts"][0]["prompt"]) in available,"Changed director instructions")
    vocabulary(s["ontology"])
    require(s["ontology"]==plan["results"] and s["master"]==plan["answer"] and
            plan["contexts"][0]["role"]=="master" and plan["contexts"][0]["answer_sha256"]==digest(s["master"])
            and any(c["tool"]=="set_ontology" and c["ok"] and c["receipt"]==digest(s["ontology"])
                    for c in plan["calls"]),"Changed research plan")
    ids=[plan["contexts"][0]["id"]]
    require(sum(len(item["route"]["follow"]) for item in s["rounds"])<=run["max_expansions"]<=20,
            "Excessive discovery")
    for step in s["rounds"]:
        verify_plan(step)
        ids.extend(ctx["id"] for ctx in step["agent"]["contexts"])
    nodes={n["id"]:n for n in s["graph"]["nodes"]}
    require(list(nodes)==[row["id"] for row in s["coverage"]],"Missing coverage record")
    notes={r["linked_work"]:r for r in s["readings"]}
    receipts={}
    prior=0
    for item in s.get("admissions",[]):
        uid=item["document"]["linked_work"]
        pos=item["prior"]
        require(prior<pos<len(notes) and list(notes)[pos]==uid and uid in s["graph"]["expanded"]
                and 0<=item["edge_count"]<=len(s["graph"]["edges"]),"Invalid approval order")
        check_admission(item,s["topic"],item["parent_sha256"],s["readings"][:pos])
        if item.get("cites"):
            require(any(e["source"]==uid and e["target"]==item["cites"] and e["kind"]=="cites"
                        for e in s["graph"]["edges"]),"Missing requested citation")
        receipts[uid]=item["report_sha256"]
        prior=pos
    for step in s["graph"]["history"]:
        if "admission" in step:
            require(receipts.get(step["id"])==step["admission"],"Missing approval report")
    if run.get("admit"):
        require(receipts and uid==run["admit"] and item["parent_sha256"]==run["parent_sha256"]
                and len(s["focus"]["retained"])==prior,"Changed approval parent")
    _verify_focus(s,notes,ids)
    n=len(notes)
    require(n==len(s["readings"])==len(s["readers"])==len(set(x["sha256"] for x in s["readings"]))
            and n*(n-1)//2==s["pair_count"] and s["status"]==_status(s) and
            s["human_review"]=="pending" and s["tasks"]==_tasks(s),"Inconsistent harness counters")
    for c in s["coverage"]:
        require(c["status"] in ("read","failed","pending") and
                ((c["id"] in notes)==(c["status"]=="read")) and
                (c["status"]!="read" or notes[c["id"]]["edition"]==c["edition"]),"Invalid coverage")
    require(s["gaps"]==[dict(id=c["id"],reason=c["reason"]) for c in s["coverage"] if c["status"]!="read"],
            "Missing paper gap")
    docs={} if originals else None
    for note,r in zip(s["readings"],s["readers"]):
        uid=note["linked_work"]
        if _upload(s,uid):
            _check_upload(_upload(s,uid),nodes[uid],note)
        doc=None
        if originals:
            doc=docs[uid]=_document(s,nodes[uid],False)
        verify_reader(s,nodes[uid],note,r,doc)
        ids.extend(chunk["context"]["id"] for chunk in r["parts"])
    expected=_comparisons(s)
    require(len(s["relations"])+len(s["pending"])==len(expected) and
            {(r["source"],r["target"]) for r in s["relations"]+s["pending"]}==expected.keys(),
            "Missing, duplicate or unplanned comparison")
    for row in s["relations"]:
        a,b=row["source"],row["target"]
        if run.get("support_policy") or "support_check" in row:
            row=wiki_support.verify(row,docs,ids)
        if run.get("claim_checks") or "claim_check" in row:
            _verify_guard(row,docs,s.get("admissions",[]))
            row={k:v for k,v in row.items() if k!="claim_check"}
        verify_comparison(s["topic"],row,notes[a],notes[b],expected[a,b],docs)
        if row.get("hold"):
            row=row["previous"]
        if row.get("convergence"):
            ids.extend(z["context"]["id"] for z in row["convergence"])
            if row.get("converged"):
                row=row["previous"]
        if row.get("act_reviews"):
            ids.extend(z["context"]["id"] for z in row["act_reviews"])
            if "organizer" not in row:
                row=row["previous"]
        ids.extend(z["context"]["id"] for z in row.get("coding",[]))
        core=row["previous"] if row.get("speaker_agreement") else row
        for r in [core]+([core["previous"]] if "previous" in core else []):
            ids.extend((r["organizer"]["id"],r["referee"]["id"]))
    require(len(ids)==len(set(ids)),"Worker context reused across independent tasks")
    if originals and "excerpts" in s:
        from .wiki_passages import collect
        require(s["excerpts"]==collect(s,docs),"Changed original passages")
    return s["status"]
