"""Conversation supervisor. The model can choose public queries and IDs, never credentials or paths."""
from datetime import date
import re

from . import citations
from .research_agent import graph
from .research_protocol import public_text
from .wiki_network import _Editions, MAX_NODES

def skill():
    from pathlib import Path
    path=Path(__file__).parent/"knowledge_wiki/skills/nexus-research/SKILL.md"
    return path.read_text("utf8").split("---",2)[2].strip()


def read_only(question):
    return bool(re.search(r"하지\s*마|말고|금지|하지\s*않|추가\s*없이|읽기\s*전용|검색만|설명만|알려만|"
                          r"예시로|사용법|방법을?\s*알려|문장.{0,8}(번역|분석)|[“”「」\x22\x60]|"
                          r"\b(?:don.t|do not|without|never|how to|only explain)\b",question,re.I))


def online_order(question):
    if read_only(question):
        return False
    q=re.sub(r"\s+","",question.lower())
    return bool(re.search(r"인터넷|웹검색|온라인|서칭|최신|새로운|새논문|새인용|후속논문|websearch|recentpapers",q)
                and re.search(r"찾아|서칭해|검색해|검색해서|검색후|가져와|가져오|추가해|넣어|진행해|수집해|갱신해|반영해|업데이트|확장해|fetch|searchfor|import",q))


def suggestion(question):
    """Free mode can invite the user to opt in. It cannot invoke a tool."""
    if read_only(question):
        return False
    return online_order(question) or bool(re.search(r"(논문|연구|위키|다음\s*단계|최신|후속|자료).{0,90}"
                          r"(찾아|가져와|가져오|검색해|진행해|읽어|이어가|추가해|갱신해|업데이트해|확장해|수집해|반영해)"
                          r"|(?:계속|이어서|더)\s*(?:진행해|읽어|해줘|해봐)"
                          r"|\b(?:find|fetch|add|import|search|read|update|expand|continue)\b.{0,64}"
                          r"\b(?:papers?|wiki|research|reading|studies)\b",question,re.I|re.S))


def recent(study, focus, keywords, *, citing=False):
    today=date.today()
    scope="title.search:"+keywords if keywords else "cites:"+focus
    if citing and keywords:
        scope="cites:"+focus+","+scope
    # Exclude future-dated journal slots. Match public arXiv IDs independently at download.
    rows,_=citations._list(scope+",to_publication_date:"+today.isoformat()+",locations.source.id:S4306400194",
                           30,online=True,sort="publication_date:desc")
    seen=_Editions()
    for n in study["graph"]["nodes"]:
        seen.add(n)
    results=[]
    for row in rows:
        n=citations._node(row)
        if not n or not re.fullmatch(r"[0-9]{4}\.[0-9]{4,5}",n.get("arxiv_id","")):
            continue
        if not n.get("year") or n["year"]>today.year or n["arxiv_id"][:4]>today.strftime("%y%m"):
            continue
        if (citing or not keywords) and focus not in citations._links(row,"referenced_works"):
            continue
        if seen.add(n):
            results.append(n)
    return results


def display_context(study, data):
    """Allow only actual UI labels and IDs. No selectors, URLs or code cross the tool boundary."""
    choices=dict(categories=list(dict.fromkeys([n["category"] for n in study["readings"]]+["서지 정보"])),
                 kinds=dict(supports="지지",complements="보완",refutes="반박",extends="확장",qualifies="조건 한정",
                            contrasts="관점 차이",reports="문헌 소개"),
                 switches=dict(bridge="공통 문헌",index="인용 · 관련 후보",shared="공통 개념",hold="판단 유보",names="논문 이름",tags="관계 이름"),
                 layouts=dict(galaxy="우주형",radial="방사형",years="연도별",fall="폭포형",tree="상향 트리"),
                 screens=dict(graph="논문 지도",wiki="지식 위키",relations="논증 관계",agents="에이전트 흐름"),
                 years=sorted({str(n["year"] or "미상") for n in study["graph"]["nodes"]}))
    if isinstance(data,dict):
        allowed=set(choices["categories"]+list(choices["kinds"])+list(choices["switches"]))
        if isinstance(data.get("hidden"),list):
            choices["hidden"]=[s for s in data["hidden"] if isinstance(s,str) and s in allowed]
        for name,group in (("layout","layouts"),("view","screens"),("year","years")):
            if isinstance(data.get(name),str) and data[name] in choices[group]:
                choices[name]=data[name]
    return choices


def dispatch(model,study,options,question,previous,focus,emit,check,display=None,*,intent=""):
    display=display_context(study,display)
    focus=focus or study["graph"]["seed"]
    state=dict(contexts=[],calls=[],plans=[],results={},blocker=None)
    known={n["id"]:n for n in study["graph"]["nodes"]}
    available={n["id"] for n in options}
    candidates={}
    scans=[]
    online=bool(intent) or online_order(question)
    citing=intent=="citing" if intent else bool(re.search(r"인용|피인용|citing|cites",question,re.I))
    if online and len(known)>=MAX_NODES:
        return dict(action="clarify",why=f"현재 지도는 {MAX_NODES}편 한도에 도달했습니다. 새 연구에서 검색해 주세요. 기존 위키는 유지했습니다.",
                    ids=[],plan=[],tools=[],candidates={},scans=[],cites="")
    successful=[]
    handoff=dict(message=question,require_citation=citing,display=display,previous=previous,question=study["topic"],today=date.today().isoformat(),
                 focus=dict(id=focus,title=known[focus]["title"]),unread=options[:25],
                 concepts=study.get("ontology",{}).get("concepts",[])[:15],
                 read=[(n["title"][:130],n["thesis"][:130]) for n in study["readings"][-8:]])
    if focus in available and not any(n["id"]==focus for n in handoff["unread"]):
        handoff["unread"].append(next(n for n in options if n["id"]==focus))

    def finish(action,why,ids):
        if not why.strip() or len(why)>350:
            return {"error":"Use a short Korean decision."}
        state["results"]=dict(action=action,why=why,ids=ids)
        emit("마스터 · 작업 선택",why)
        return state["results"]

    def ask_user(question:str) -> dict:
        """Ask one short question when the target or action is ambiguous. No mutation."""
        return finish("clarify",question,[])

    def show_map(categories:list[str],kinds:list[str],enable:list[str],disable:list[str],
                 layout:str,screen:str,year:str,why:str) -> dict:
        """Change NEXUS view only. Use exact IDs in display. Empty fields or arrays preserve settings."""
        op={k:v for k,v in dict(categories=categories,kinds=kinds,on=enable,off=disable,
                                 layout=layout,view=screen,year=year).items() if v}
        valid=(op and set(categories)<=set(display["categories"]) and set(kinds)<=set(display["kinds"])
               and set(enable+disable)<=set(display["switches"]) and not set(enable)&set(disable)
               and (not layout or layout in display["layouts"]) and (not screen or screen in display["screens"])
               and (not year or year in display["years"]))
        if not valid:
            return {"error":"Use exact non-conflicting IDs from the display catalog."}
        result=finish("map",why,[])
        if "error" not in result:
            result["map"]=op
        return result

    def use_wiki(why:str) -> dict:
        """Answer from current verified notes without adding papers."""
        return finish("answer",why,[])

    def read_next(paper:str,why:str) -> dict:
        """Continue reading. Pass an unread ID or 'auto' for the top relevant originals."""
        if paper!="auto" and paper not in available:
            return {"error":"Choose an available unread ID or auto."}
        return finish("read",why,[paper])

    def scan_recent(keywords:str) -> dict:
        """Discover current publications. Empty string for citations, or short English title terms."""
        check()
        terms=" ".join(keywords.split())
        if terms and (not re.fullmatch(r"[A-Za-z0-9 -]{2,60}",terms) or len(terms.split())>5):
            return {"error":"Use 1 to 3 plain title keywords or an empty string."}
        if terms in scans:
            return {"error":"Choose different terms."}
        if terms:
            public_text(terms)
        scans.append(terms)
        emit("마스터 · 최신 논문 검색",terms or "인용 논문을 최신순으로 확인합니다. "+known[focus]["title"])
        try:
            batch=recent(study,focus,terms,citing=citing)
        except (ValueError,OSError):
            emit("색인 응답 확인 실패","이 조회는 후보 수에 포함하지 않습니다.")
            return {"results":[],"unavailable":True}
        successful.append(terms)
        candidates.update((n["id"],n) for n in batch)
        emit("공개 원문 후보",f"중복 제외 {len(candidates)}편 · 주제와 연구 조건을 비교합니다.")
        return {"results":[[n["id"],n["year"],n["title"][:170],n["abstract"][:120]] for n in batch]}

    def prioritize(papers:list[str],why:str) -> dict:
        """Rank zero to three exact result IDs for full text review. Only one can enter this edition."""
        if not successful:
            return finish("clarify","공개 색인 조회에 실패해 새 논문 유무를 확인할 수 없습니다. 잠시 후 다시 시도해 주세요.",[])
        if len(papers)>3 or len(set(papers))!=len(papers) or not set(papers)<=candidates.keys():
            return {"error":"Use up to three distinct IDs returned by scan_recent."}
        return finish("discover",why,papers)

    def permissions(s,role):
        if not s["plans"]:
            return {"write_todos"}
        if s["results"]:
            return {"write_todos"} if len(s["plans"])<2 else set()
        if not intent and read_only(question):
            return {"use_wiki"}
        if scans:
            return {"prioritize","scan_recent"} if len(scans)<2 else {"prioritize"}
        if online and len(known)<MAX_NODES:
            return {"scan_recent"}
        actions={"use_wiki","show_map","ask_user"}
        if len(known)<MAX_NODES:
            actions.add("scan_recent")
        if available:
            actions.add("read_next")
        return actions

    def tool(name):
        check()
        if name=="write_todos":
            emit("마스터 · 조사 계획" if not state["plans"] else "마스터 · 작업 배정",
                 "질문, 선택 논문, 미독 원문과 기존 근거를 확인합니다." if not state["plans"] else state["results"]["why"])

    graph(model,state,"master",handoff,[use_wiki,show_map,ask_user,read_next,scan_recent,prioritize],
          permissions=permissions,instructions=skill(),on_tool=tool)
    return dict(state["results"],candidates=candidates,scans=scans,successful=len(successful),cites=focus if citing else "",
                plan=[t["content"] for t in state["plans"][0]],tools=[c["tool"] for c in state["calls"] if c["ok"]])
