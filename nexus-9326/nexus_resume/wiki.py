"""Build an expanding paper wiki. Retain the original pair workflow for V2 regression checks."""
import argparse
from pathlib import Path
from typing import TypedDict
from uuid import uuid4
import os
from urllib.parse import urlsplit

from . import ROOT
from .citations import discover, _seed
from .wiki_pdf import identify_pdf
from .research_protocol import compact, digest, inventory, now, public_text, read, require, save
from .wiki_store import make_pages, write_pages, search
from .wiki_growth import build, verify_growth


class State(TypedDict):
    study: dict


def _align(s):
    for note in s["readings"]:
        for node in s["graph"]["nodes"]:
            if note.get("doi") and note["doi"].lower() == node["doi"].lower() and note["year"] != node["year"]:
                s["graph"]["warnings"].append(
                    f"{node['id']}의 OpenAlex 연도 {node['year']}와 발행처 연도 {note['year']}가 달라 발행처를 따릅니다.")
                node["index_year"], node["year"] = node["year"], note["year"]


def orchestrate(s, model, online):
    from langgraph.graph import StateGraph, START, END
    from langsmith import tracing_context

    def record(node, label, detail):
        s["trace"].append(dict(node=node, label=label, detail=detail, at=now()))
        print(f"[LangGraph] {label}", flush=True)
        return {"study":s}

    def resolve(state):
        s["graph"] = discover(s["seed"], online=online)
        if "_pending_pdf" in s:
            from .wiki_pdf import ingest_pdf
            from .wiki_read import CACHE
            s["input_document"]=ingest_pdf(s.pop("_pending_pdf"),s["graph"],CACHE,approved=True)
        return record("resolve", "출발 논문 식별", s["graph"]["nodes"][0]["title"])

    def links(state):
        counts = s["graph"]["counts"]
        return record("citations","인용 관계 확인", f"참고문헌 {counts['references']}편 · 피인용 {counts['citing']}편 · 관련 후보 {counts['related']}편")

    def analyze(state):
        from .wiki_agents import lead
        lead(s, model, online)
        _align(s)
        return record("read","원문별 독립 독해", f"Deep Agents가 계획을 세우고 원문 {len(s['readings'])}편의 주장과 근거 위치를 확인했습니다.")

    def organize(state):
        return record("organize","논증 비교",s["synthesis"].get("difference",s["blocker"] or "원문 없음"))

    def review(state):
        from .wiki_agents import challenge
        challenge(s, model)
        return record("challenge","독립 반론",s["review"]["challenge"])

    def recheck(state):
        from .wiki_followup import recheck as extend_context
        extend_context(s, model)
        return {"study":s}

    def publish(state):
        s["status"] = "metadata" if not model else ("blocked" if s["blocker"] else
                       "reviewed" if s["review"]["accepted"] else "contested")
        s["wiki"] = make_pages(s)
        return record("publish","위키 저장과 검사",f"Markdown {len(s['wiki'])}개 · 링크 및 색인 검사 완료 · 사용자 검토 대기")

    builder = StateGraph(State)
    for name, fn in (("resolve",resolve),("citations",links),("read",analyze),("organize",organize),
                     ("challenge",review),("recheck",recheck),("publish",publish)):
        builder.add_node(name,fn)
    builder.add_edge(START, "resolve")
    builder.add_edge("resolve","citations")
    builder.add_conditional_edges("citations", lambda _: "read" if model else "publish", ["read","publish"])
    builder.add_conditional_edges("challenge",lambda state:"recheck" if s["synthesis"] and not s["review"]["accepted"]
                                  else "publish",["recheck","publish"])
    for a,b in [("read","organize"),("organize","challenge"),("recheck","publish"),("publish",END)]:
        builder.add_edge(a,b)
    app = builder.compile()
    s["workflow"] = app.get_graph().draw_mermaid()
    with tracing_context(enabled=False):
        app.invoke({"study":s}, config={"max_concurrency":1})


def build_pair(seed, topic, folder, *, online=False, model=None, pdf=None):
    if online is not True:
        raise PermissionError("Explicit public search approval required")
    public_text(topic)
    _seed(seed)
    if "://" in seed:
        url = urlsplit(seed)
        require(not (url.query or url.fragment), "Use a public URL without query parameters or fragments")
        public_text(url.path)
    else:
        public_text(seed, limit=512)
    if model is not None:
        from .agent import check_provider
        mode = "live" if check_provider(model, investigation=True, research=True) else "test"
    else:
        mode = "local"
    folder.mkdir(parents=True,exist_ok=False)
    s = dict(version=2, seed=seed, topic=topic, mode=mode, created=now(), contexts=[], calls=[], plans=[],
             readers=[], readings=[], results={}, review={}, synthesis={}, trace=[], texts={}, searches=[],
             blocker=None, human_review="pending")
    save(folder / "intent.json",dict(seed=seed,topic=topic,created=s["created"],state="active"))
    try:
        if pdf is not None and model is not None:
            # Local PDF binding is delayed until metadata resolution succeeds.
            s["_pending_pdf"] = pdf
        orchestrate(s, model, online)
        s["finished"] = now()
        write_pages(folder, s["wiki"])
        save(folder / "study.json", s)
        if Path(__file__).with_name("wiki.html").exists():
            render(folder)
        return s
    except Exception as exc:
        s.pop("_pending_pdf",None)
        save(folder / "incomplete.json",dict(s, failure=type(exc).__name__))
        raise


def render_html(s, excerpts=None, illustrations=None):
    template = Path(__file__).with_name("wiki.html").read_text("utf8")
    if s["version"]==4:
        from copy import deepcopy
        from .wiki_passages import project
        s = deepcopy(s)
        index = s.pop("excerpts", {}) or excerpts or {}
        project(s,s["readings"],s["relations"],index)
        if illustrations:
            s["illustrations"] = illustrations
        galaxy=Path(__file__).with_name("wiki_galaxy.html").read_text("utf8")
        template=template.replace("</body>",galaxy+"\n</body>") if "</body>" in template else template+galaxy
    require(template.count("__ARCHIVE__")==1, "Missing archive placeholder")
    payload = compact(s).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    return template.replace("__ARCHIVE__",payload)


def render(folder):
    s = read(folder/"study.json")
    with (folder / "index.html").open("x", encoding="utf8",newline="\n") as stream:
        stream.write(render_html(s))
    save(folder/"checksums.json",inventory(folder))
    verify(folder)


def verify(folder, *, originals=False):
    require(read(folder/"checksums.json")==inventory(folder),"Changed wiki files")
    s = read(folder/"study.json")
    require(read(folder/"intent.json")==dict(seed=s["seed"],topic=s["topic"],created=s["created"],state="active"),
            "Changed original intent")
    if s["version"]==3:
        verify_growth(s,originals=originals)
    if s["version"]==4:
        from .wiki_harness import verify_harness
        verify_harness(s,originals=originals)
    require(s["wiki"] == make_pages(s) and all((folder/"wiki"/path).read_text("utf8") == text
            for path,text in s["wiki"].items()), "Changed wiki document")
    if s["version"] in (3,4):
        return s["status"]
    g = s["graph"]
    if s.get("editorial"):
        for point in s["editorial"]["sources"]:
            require(any(all(point[k]==v for k,v in loc.items()) for loc in s["followup"]["locators"]),
                    "Unsupported editorial source")
    ids = {n["id"] for n in g["nodes"]}
    require(len(ids)==len(g["nodes"]) and g["seed"] in ids,"Invalid graph nodes")
    counts = dict(references=0, citing=0, related=0)
    seen = set()
    for edge in g["edges"]:
        src,dst = edge["source"],edge["target"]
        field = {"cites":"referenced_works","related":"related_works"}[edge["kind"]]
        key = (src,dst,field)
        api = "https://api.openalex.org/works/"+src
        require({src,dst} <= ids and g["seed"] in {src,dst} and src!=dst and
                key not in seen and edge["metadata_url"]==api and
                edge["proof"]==f"{api}#{field} contains {dst}","Wrong edge provenance")
        seen.add(key)
        counts["related" if edge["kind"]=="related" else "citing" if dst==g["seed"] else "references"] += 1
    require(counts==g["counts"], "Relation count mismatch")
    status = "metadata" if s["mode"]=="local" else ("blocked" if s["blocker"] else
              "reviewed" if s["review"]["accepted"] else "contested")
    require(s["status"]==status and s["human_review"]=="pending", "Invalid review status")
    if s["mode"]!="local":
        require([c["role"] for c in s["contexts"]]==["master","reviewer"] and
                len({c["id"] for c in s["contexts"] + s["readers"]})==2+len(s["readings"]),
                "Missing agent separation")
        followup = s.get("followup",{})
        require(s["contexts"][0]["answer_sha256"]==digest(s["master"]) and
                s["contexts"][1]["answer_sha256"]==digest(followup.get("previous",s["review"])), "Decision changed")
        if followup:
            require(not followup["previous"]["accepted"] and
                    followup["contexts"][0]["id"] not in {c["id"] for c in s["contexts"]+s["readers"]} and
                    followup["contexts"][0]["answer_sha256"] == digest(s["review"]), "Recheck changed")
            if originals:
                from .wiki_followup import expand
                texts,locators=expand(s)
                require(locators==followup["locators"] and digest(texts)==followup["calls"][0]["receipt"],
                        "Context mismatch")
        require(all(r["result_sha256"]==digest(note) for r,note in zip(s["readers"],s["readings"],strict=True)),
                "Reader evidence mismatch")
        require(s["calls"][-1]["receipt"]==digest(dict(readings=s["readings"],comparison=s["synthesis"],gap=s["blocker"])),
                "Changed argument")
        if originals:
            from .wiki_read import evidence
            require(s["calls"][-2]["receipt"]==digest(evidence(s["readings"])), "Changed originals")
    return s["status"]


def interactive(args):
    print("NEXUS · 논문 지도\n공개 논문만 사용하세요. 엔터를 누르면 Attention 논쟁을 조사합니다.")
    seed = input("논문 ID, 정확한 제목, 공개 PDF 또는 이전 위키 폴더 경로 > ").strip().strip('"')
    if (seed and "://" not in seed and not seed.startswith(("//","\\\\"))
            and (Path(seed)/"study.json").is_file()):
        args.resume=Path(seed)
    elif seed.lower().endswith(".pdf") and "://" not in seed:
        args.pdf = Path(seed)
    else:
        args.seed = seed or "10.18653/v1/D19-1002"
    if not args.resume:
        args.topic = input("연구 질문 (엔터는 논지와 근거 비교) > ").strip() or args.topic
    print(f"최대 {args.max_depth}단계 · 인용 목록 {args.max_expansions}편 추가 조회 · 확보한 공개 본문 전체 독해")
    from .wiki_provider import interactive_provider
    return interactive_provider(args)


def main(argv=None):
    cli = argparse.ArgumentParser(description="NEXUS · 논문 지도")
    choice = cli.add_mutually_exclusive_group(required=True)
    choice.add_argument("--interactive",action="store_true",help="입력과 승인 범위를 단계별로 선택합니다")
    choice.add_argument("--seed",help="DOI, OpenAlex ID, arXiv ID 또는 논문 제목")
    choice.add_argument("--pdf",type=Path,help="공개 PDF 첫 페이지의 DOI 또는 arXiv 식별자를 사용합니다")
    choice.add_argument("--resume",type=Path,help="검증된 확장 위키에서 새 판본으로 이어갑니다")
    choice.add_argument("--verify",type=Path)
    choice.add_argument("--ask",type=Path)
    choice.add_argument("--library",type=Path,help="폴더 안의 검증된 위키를 논문별로 연결합니다")
    cli.add_argument("--originals",action="store_true")
    cli.add_argument("--topic")
    cli.add_argument("--max-depth",type=int,default=3,help="출발 논문에서 따라갈 단계 수 (1~6)")
    cli.add_argument("--max-reads",type=int,help="기본은 확보한 원문 전체, 선택 범위 1~150")
    cli.add_argument("--max-expansions",type=int,default=3,help="기준 논문 외에 추가로 펼칠 인용 목록 수 (0~20)")
    cli.add_argument("--neighbors",type=int,default=3,help="논문당 추가 개념 비교 수 (0~12)")
    cli.add_argument("--cached-only",action="store_true",help="기존 위키와 저장한 원문만 사용합니다. OpenAI 분석에는 별도 승인이 필요합니다.")
    cli.add_argument("--retry-gaps",action="store_true",help="이전 판본에서 실패한 원문도 다시 시도합니다")
    cli.add_argument("--max-rechecks",type=int,help="보류된 논증의 추가 문맥 검토 한도 (0~150)")
    cli.add_argument("--recheck-only",action="store_true",help="--resume 판본의 이견만 다시 검토합니다")
    cli.add_argument("--public-search",action="store_true")
    from .wiki_provider import add_provider_args,provider
    add_provider_args(cli)
    args=cli.parse_args(argv)
    if args.interactive and not interactive(args):
        print("취소했습니다.")
        return
    if args.library:
        from .wiki_library import library
        print(library(args.library))
        return
    if args.verify:
        print("OK",verify(args.verify,originals=args.originals))
        return
    if args.ask:
        verify(args.ask)
        print(compact(search(args.ask,args.topic or "")))
        return
    if not args.public_search:
        cli.error("공개 색인 검색에 --public-search가 필요합니다.")
    model=provider(args)
    dest=ROOT/"runs"/("wiki-"+uuid4().hex[:12])
    seed=identify_pdf(args.pdf) if args.pdf else args.seed
    topic=args.topic if args.resume else args.topic or "이 논문과 관련 연구의 핵심 주장, 근거, 반론을 원문에 근거해 비교해 줘."
    if model is not None and not args.recheck_only:
        from .wiki_harness import build as cover
        s=cover(seed,topic,dest,online=True,model=model,pdf=args.pdf,resume=args.resume,
                max_depth=args.max_depth,max_reads=args.max_reads,max_expansions=args.max_expansions,
                max_rechecks=24 if args.max_rechecks is None else args.max_rechecks,
                neighbors=args.neighbors,cached_only=args.cached_only)
    else:
        if args.cached_only:
            cli.error("기존 연구의 심층 독해 모드를 선택하세요.")
        s=build(seed,topic,dest,online=True,model=model,pdf=args.pdf,resume=args.resume,
                max_depth=args.max_depth,max_reads=args.max_reads or 6,max_expansions=args.max_expansions,retry_gaps=args.retry_gaps,
                max_rechecks=3 if args.max_rechecks is None else args.max_rechecks,only_review=args.recheck_only)
    print(s["status"],dest/"index.html")
    if args.interactive and os.name == "nt":
        os.startfile(dest/"index.html")


if __name__=="__main__":
    main()
