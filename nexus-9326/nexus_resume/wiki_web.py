"""Single-user, loopback-only live research workbench. Keys never enter saved state."""
import argparse
from collections import deque
import contextlib
from email import policy
from email.parser import BytesParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import secrets
import tempfile
import threading
from urllib.parse import parse_qs, urlsplit
import webbrowser
from zipfile import ZipFile, ZIP_DEFLATED

from dataclasses import dataclass, field
from . import wiki_cost, wiki_bridges, wiki_radar, wiki_drive, wiki_watch
from .wiki_trail import Trail
from . import ROOT, wiki_harness as harness, wiki_provider as providers
from .research_protocol import compact, digest, now, public_text, read, require, save
from .vision_papers import _MAX_PDF, _download
from .wiki import verify, render_html
from .wiki_figures import prepare, previews
from .wiki_pdf import identify_pdf, _inspect, _local, _metadata, UnsafePDF, store_pdf, fetch_pdf
from .wiki_pdf import MissingIdentifier, match_public_pdf

SAMPLE = "1706.03762"
SAMPLE_TITLE = "Attention Is All You Need"
DEFAULT_TOPIC = "이 논문이 해결한 문제와 핵심 기여, 근거와 한계를 설명해 주세요. 이 논문이 인용한 선행 연구에서 무엇을 이어받았고, 이 논문을 인용한 후속 연구가 무엇을 지지·보완·반박하는지 원문 근거로 구분해 주세요."
RUN_ID = r"web-[a-f0-9]{24}"
PAGE = r"wiki/(?:[a-z_-]+/)?[a-z0-9_-]+\.md"
ACTIVE = ("running", "stopping")


def spent():
    return providers._cumulative() / 1_000_000


class Problem(Exception):
    def __init__(self, code, message):
        self.code, self.message = code, message


def arxiv_pdf_id(link):
    """Accept only first-page IDs supported by the PDF reader. Never fetch a supplied URL."""
    match = re.fullmatch(r"https://arxiv\.org/(abs|pdf)/([0-9]{2}(?:0[1-9]|1[0-2])\.[0-9]{4,5}"
                         r"(?:v[1-9][0-9]{0,5})?)(\.pdf)?", link) if isinstance(link, str) else None
    if not match or (match[1] == "abs" and match[3]):
        raise Problem(400, "https://arxiv.org/abs/ 또는 https://arxiv.org/pdf/ 형식의 논문 주소를 확인하세요.")
    return match[2]


@dataclass(frozen=True)
class Grant:
    key: str = field(repr=False)
    limit: int
    model: str = providers.agent.MODEL
    effort: str = "none"


def authorize(data):
    key = data.get("key", "")
    if not isinstance(key, str) or not re.fullmatch(r"sk-[A-Za-z0-9_-]{25,500}", key.strip()):
        raise Problem(400, "OpenAI API 키 형식을 확인하세요.")
    limit = providers.web_limit()
    if data.get("approval") != str(limit):
        raise Problem(403, "공개 자료 전송과 누적 비용 한도에 동의해야 합니다.")
    if spent() >= limit:
        raise Problem(402, "이 설치본의 누적 한도에 도달했습니다. 기존 위키와 근거 검색은 계속 이용할 수 있습니다.")
    model = data.get("model", providers.agent.MODEL)
    if not isinstance(model,str) or model not in providers.RATES:
        raise Problem(400, "지원되는 OpenAI 모델을 선택하세요.")
    levels=providers.efforts(model)
    effort=data.get("effort",levels[0])
    if effort not in levels:
        raise Problem(400,"이 모델에서 지원하는 추론 강도를 선택하세요.")
    return Grant(key.strip(), limit, model, effort)


@contextlib.contextmanager
def paid(grant, stop=None):
    args = argparse.Namespace(public_search=True)
    model = providers.provider(args, api_key=grant.key, stop_event=stop, approved_web_usd=grant.limit,
                               approved_model=grant.model,approved_effort=grant.effort)
    try:
        yield model
    finally:
        model.http_client.close()


def initial():
    return dict(seq=0, status="idle", phase="idle", label="연구 대기", detail="", done=0, total=0, fits=[],
                seed="", nodes=[], edges=[], readings=[], relations=[], events=[], ontology={},
                result=None, download=None, error=None)


def complete(folder, study):
    from .wiki_passages import project
    readings = [harness._reading(n) for n in study["readings"]]
    relations = [harness._relation(r) for r in study["relations"]]
    index = study.get("excerpts", {})
    if not index:
        index = saved_excerpts(folder,study)
    project(study, readings, relations, index)
    graph = study["graph"]
    demo = folder.name in ("demo", "neurips", "reviewed")
    local = ROOT/".local" if demo else folder.parent.parent/".local"
    verdict = study["status"]
    label = "기준 논문과의 관계 미확정" if verdict == "blocked" else "위키 검증 완료"
    return dict(status="done", phase="publish", label=label, verdict=verdict, detail=study["stop_reason"],
                run=None if demo else folder.name,
                seed=graph["nodes"][0]["title"], nodes=graph["nodes"], edges=graph["edges"],
                topic=study["topic"], audit=audit_summary(study), ontology=study["ontology"],
                readings=readings, relations=relations, illustrations=previews(study,local),
                done=1, total=1, result=f"/{folder.name}/index.html" if demo else f"/result/{folder.name}/index.html",
                download=f"/download/{folder.name}", error=None)


def saved_excerpts(folder, study):
    try:
        if re.fullmatch(RUN_ID, folder.name):
            item = read(_local(folder.parent.parent / ".local" / (folder.name+".excerpts.json")))
            if item["study"] == digest(study) and digest(item["entries"]) == item["sha256"]:
                return item["entries"]
        else:
            for root in (folder.parent, ROOT/"runs/web-update"):
                path = root/"evidence/excerpts.json"
                if path.is_file():
                    saved = read(_local(path))
                    if digest(saved) == "168d9753bc2174765a7a1c5df086bd95acf4becd39b9d0091077e4fa3d207894":
                        return saved.get(digest(study), {})
    except (OSError, KeyError, TypeError, ValueError):
        pass
    return {}


def audit_summary(study):
    """Project verified outputs only. Never return private prompts or raw source text."""
    rows = study.get("relations", [])
    return dict(plan=study.get("master", {}).get("finding", ""),
                next_test=study.get("master", {}).get("next_test", ""),
                selected=study.get("focus", {}).get("why", ""),
                routes=[r["route"]["why"] for r in study.get("rounds", [])],
                discoveries=[dict(id=r["id"], added=r["added_nodes"], ok=r["ok"])
                             for r in study["graph"].get("history", [])],
                admissions=[dict(id=a["document"]["linked_work"], reason=a["report"]["reason"])
                            for a in study.get("admissions", [])],
                chunks=sum(r.get("chunks", 0) for r in study["readings"]),
                pending=len(study.get("pending", [])), pairs=study.get("pair_count", 0),
                rechecks={k:sum(bool(row.get(k)) for row in rows)
                          for k in ("previous", "coding", "act_reviews", "convergence", "hold")})


def reading_steps(study, parent=None, prior=None, number=1):
    graph = study["graph"]
    seed = graph["seed"]
    nodes = {n["id"]: n for n in graph["nodes"]}
    focus = study.get("focus", {})
    finished = {n["linked_work"] for n in study["readings"]}
    candidates = []
    for c in study["coverage"]:
        uid = c["id"]
        if c["status"] != "pending" or not c["edition"]:
            continue
        facts = set()
        priority = 0
        for e in graph["edges"]:
            if uid not in (e["source"], e["target"]):
                continue
            other = e["target"] if e["source"] == uid else e["source"]
            if other == seed:
                if e["kind"] == "cites":
                    facts.add("기준 논문을 인용한 연구" if e["source"] == uid else "기준 논문이 인용한 선행 연구")
                    priority += 6
                else:
                    facts.add("기준 논문의 관련 문헌 색인")
                    priority += 2
            elif other in finished and e["kind"] == "cites":
                facts.add("읽은 논문과 직접 인용으로 연결")
                priority += 1
        why = " · ".join(sorted(facts)) or "다음 탐색에서 확보한 원문"
        candidates.append((priority, dict(id=uid, title=nodes[uid]["title"], why=why)))
    before = {n["linked_work"] for n in prior["readings"]} if prior else set()
    def decisions(record):
        return {(r["source"], r["target"]): (r["accepted"], r["kind"]) for r in record["relations"]}
    old, new = decisions(prior) if prior else {}, decisions(study)
    added = set(new) - set(old)
    changed = sum(new[k] != old[k] for k in set(new) & set(old))
    change = (f"새 대조 {len(added)}쌍 · 이 중 검토 동의 {sum(new[k][0] for k in added)}쌍"
              f" · 기존 판정 변경 {changed}쌍")
    if set(old) - set(new):
        change += f" · 이번 비교에서 제외 {len(set(old)-set(new))}쌍"
    if prior and len(study.get("admissions", [])) > len(prior.get("admissions", [])):
        uid = study["admissions"][-1]["document"]["linked_work"]
        refs = [e for e in graph["edges"] if e["kind"]=="cites"]
        change = (f"새 논문의 참고문헌 {sum(e['source']==uid for e in refs)}편 · "
                  f"인용한 후속 연구 {sum(e['target']==uid for e in refs)}편 확인 · "+change)
    return dict(why=focus.get("why", "확보한 원문 전체를 검토했습니다."), change=change,
                selected=[dict(id=k, title=nodes[k]["title"]) for k in focus.get("selected", [])],
                options=[item for _, item in sorted(candidates, key=lambda x: -x[0])],
                added=len(finished - before), prior=len(before), round=number,
                previous=f"/result/{parent.name}/index.html" if parent else None)


def upsert(rows, new, fields):
    for i, old in enumerate(rows):
        if all(new[k] == old[k] for k in fields):
            rows[i] = new
            return
    rows.append(new)


def describe(exc, phase):
    if isinstance(exc, UnsafePDF):
        return f"PDF {exc.page}쪽에 비밀키나 개인 파일 경로로 보이는 내용이 있습니다. 해당 부분을 확인하고 공개본으로 다시 시도하세요."
    message = str(exc)
    if message in ("Unexpected Responses input","Request exceeds approved text-only scope","Unexpected endpoint or request size"):
        return "선택한 모델의 요청 형식이 텍스트 분석 범위를 벗어나 전송을 중지했습니다. 다른 모델로 다시 시도하세요."
    if message == "Tool is not permitted at this step":
        return "에이전트가 현재 단계에서 허용되지 않은 도구를 요청해 중지했습니다."
    errors = {"Duplicate edition":"이미 등록된 다른 판본이 있습니다.", "Graph limit reached":"이 위키의 탐색 한도 150편에 도달했습니다.",
              "Missing approved PDF":"승인한 원문을 확인하지 못했습니다.",
              "Unverified admission reading":"첨부 논문의 독해를 검증하지 못했습니다. 남은 비용과 원문 상태를 확인하세요."}
    if message in errors:
        return errors[message]
    if message.startswith("No exact title match"):
        return "이 제목과 정확히 일치하는 논문을 찾지 못했습니다. 원제나 arXiv 링크를 확인하세요."
    if message == "No matching anchor":
        return "계획과 직접 연결된 논문을 찾지 못했습니다. 실험 대상과 비교 기준을 구체적으로 적어 주세요."
    if message == "No readable anchor":
        return "후보의 공개 원문을 확인하지 못했습니다. 공개 PDF나 arXiv 링크로 시작하세요."
    if message == "No verified edition":
        return "논문 번호가 없고 모든 쪽의 본문이 일치하는 공개판을 찾지 못했습니다. 논문명 탭에서 원제를 입력하거나 arXiv 링크를 사용하세요."
    if message.startswith(("Expected a DOI", "Ambiguous DOI", "Ambiguous arXiv")):
        return "첫 쪽에서 논문 번호를 하나로 확인할 수 없습니다. 새 연구에서 논문 원제나 arXiv 링크로 검색하세요."
    if message.startswith(("Unreadable or oversized", "Missing page text", "PDF parser", "Expected a PDF")):
        return "PDF 본문을 읽지 못했습니다. 텍스트를 선택할 수 있는 100쪽 이하의 공개 PDF를 사용하세요."
    if message == "OpenAlex HTTP 429":
        return "OpenAlex 조회 한도에 도달했습니다. 잠시 후 다시 시도하세요."
    if message == "OpenAlex did not index this work":
        return "식별자는 찾았지만 OpenAlex에 해당 논문이 없습니다. 색인된 버전이 있는지 확인하세요."
    if message.startswith(("Returned a different work", "Unverified arXiv", "The arXiv", "The DOI")):
        return "PDF와 공개 색인의 식별자 또는 버전이 일치하지 않습니다. 첨부한 판본을 확인하세요."
    if isinstance(exc, OSError) and not isinstance(exc, PermissionError) and phase in ("upload","resolve","admit"):
        return "논문 원문 또는 OpenAlex에 연결하지 못했습니다. 네트워크를 확인하고 다시 시도하세요."
    if isinstance(exc, PermissionError) or spent() >= providers.web_limit():
        return "비용 예약 또는 전송 승인이 거부되었습니다. 남은 한도를 확인하세요."
    kind = type(exc).__name__
    if getattr(exc, "code", None) == "model_not_found":
        return "이 API 키로 선택한 모델에 접근할 수 없습니다. 상단의 모델 설정에서 다른 모델을 선택하세요."
    if kind == "ModelCallLimitExceededError":
        return "자동 선별 횟수에 도달했습니다. 이어 읽기에서 다음 원문을 직접 선택할 수 있습니다."
    if kind.endswith(("AuthenticationError", "PermissionDeniedError")):
        return "OpenAI 인증에 실패했습니다. API 키와 모델 사용 권한을 확인하세요."
    cause = exc
    for _ in range(5):
        if (str(cause) == "Provider quota exhausted"
                or getattr(cause,"code",None) in ("credit_balance_exhausted","billing_hard_limit_reached","insufficient_quota")
                or getattr(cause,"type",None) == "insufficient_quota"):
            return "OpenAI API 잔액 또는 프로젝트 한도가 부족합니다. 결제 설정을 확인하거나 다른 API 키를 연결하세요."
        cause = getattr(cause,"__cause__",None) or getattr(cause,"__context__",None)
        if not cause:
            break
    if kind.endswith("RateLimitError"):
        return "OpenAI가 요청을 제한했습니다(429). 잠시 후 다시 시도하거나 프로젝트 한도를 확인하세요."
    if kind.endswith(("APIConnectionError", "APITimeoutError")):
        return "OpenAI 연결 또는 할당량을 확인한 뒤 다시 시도하세요."
    if phase in ("upload", "resolve"):
        return "공개 논문을 식별하지 못했습니다. 첫 쪽 DOI 또는 arXiv 번호와 OpenAlex 연결을 확인하세요."
    return f"연구를 완료하지 못했습니다. 확인한 근거만 표시합니다. ({kind})"


def attachment(pdf, folder):
    from .citations import _node, _resolve
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path = Path(tmp) / "candidate.pdf"
        path.write_bytes(pdf)
        raw_hash, pages, uid = _inspect(path)
    node = _node(_resolve(uid, [], online=True))
    require(node, "No verified public paper")
    if not uid.startswith("10."):
        node["arxiv_id"] = uid
    return dict(_metadata(raw_hash, uid, node), sha256=raw_hash, paragraphs=pages, first_page=1)


class Studio:
    def __init__(self, root=ROOT):
        self.local = _local(root / ".local")
        self.local.mkdir(exist_ok=True)
        self.runs = _local(root / "runs")
        self.pointer = _local(self.local / "wiki-web-last.txt")
        self.demo = root / "demo"
        if not self.demo.is_dir():
            self.demo = root / "runs/wiki-atlas/demo"
        self.case = root / "neurips"
        if not self.case.is_dir():
            self.case = root / "runs/web-release/neurips"
        if (self.case.parent / "reviewed").is_dir():
            self.case = self.case.parent / "reviewed"
        self.timeline = self.case.parent / "evidence" / "timeline.json"
        self.recording = None
        self.lock = threading.RLock()
        self.desk = wiki_radar.Desk(self.local)
        self.trail = Trail(self.local)
        self.watch = wiki_watch.Watch(self.desk, self.lock)
        self.drive = wiki_drive.Drive()
        self.token = secrets.token_hex(32)
        self.stop_event = threading.Event()
        self.state = initial()
        self.archive = None
        self.history = {}
        self.reports = _local(self.local / "wiki-fit")
        self.example = None
        self.worker = None
        self.planning = self.dispatch_ticket = None
        self.plan_turn = self.ticket_turn = self.research_turn = None
        # An interrupt may arrive before its POST (e.g. during the budget preflight).
        self.interrupted = deque(maxlen=128)
        self.plan_progress = ""
        self.session_id = self.session_key = self.expiry = None
        if self.pointer.is_file():
            name = self.pointer.read_text("utf8").strip()
            if re.fullmatch(RUN_ID, name):
                folder = _local(self.runs / name)
                try:
                    verify(folder)
                    study = read(folder / "study.json")
                    info = self.edition(folder, study)
                except Exception:
                    return  # Never restore an incomplete or modified edition.
                self.archive = folder
                self.state.update(info, seq=1)

    def disconnect(self, handle):
        with self.lock:
            if handle and handle == self.session_id:
                self.session_key = self.session_id = None
                self.expiry.cancel()
                self.expiry = None

    def connect(self, handle, data):
        if not re.fullmatch("[a-f0-9]{64}",handle):
            raise Problem(400,"안전한 브라우저 탭에서 키를 설정하세요.")
        with self.lock:
            if data=={"claim":True} and self.session_id=="launch":
                key=self.session_key
            elif isinstance(data,dict) and set(data)=={"key"}:
                key=data["key"]
            else:
                raise Problem(400,"이번 탭에만 연결할 키를 선택하세요.")
            if not isinstance(key,str) or not re.fullmatch(r"sk-[A-Za-z0-9_-]{25,500}",key.strip()):
                raise Problem(400,"OpenAI API 키 형식을 확인하세요.")
            self.link_tab(handle,key.strip())
            return dict(connected=True)

    def link_tab(self, handle, key):
        self.disconnect(self.session_id)
        self.session_id,self.session_key=handle,key
        self.expiry=threading.Timer(3600,self.disconnect,args=(handle,))
        self.expiry.daemon=True
        self.expiry.start()

    def library(self):
        """Rebuild from published editions, grouping only digest-linked parents."""
        with self.lock:
            current = self.state.get("run")
            papers = {p["id"] for p in self.state["nodes"]}
        entries = {}
        for folder in self.runs.glob("web-*"):
            if not re.fullmatch(RUN_ID,folder.name):
                continue
            try:
                study = read(_local(folder/"study.json"))
                paper = study["graph"]["nodes"][0]
                run = study["runs"][-1]
                link = _local(self.local/(folder.name+".parent"))
                parent = link.read_text("utf8").strip() if link.is_file() else None
                if bool(parent) != bool(run.get("parent_sha256")):
                    continue
                nodes = study["graph"]["nodes"]
                shared = [dict(id=n["id"],title=n["title"]) for n in nodes if n["id"] in papers]
                info = dict(run=folder.name, title=paper["title"], year=paper.get("year"), at=run["at"],
                            topic=study["topic"], seed=paper["id"], papers=len(nodes), notes=len(study["readings"]),
                            catalog=[[n["id"],n["title"]] for n in nodes],
                            links=sum(bool(r["accepted"]) for r in study["relations"]),
                            overlap=[] if folder.name==current else shared)
                entries[folder.name]=(parent,run.get("parent_sha256"),digest(study),info)
            except (OSError,ValueError,KeyError,TypeError,IndexError,AttributeError):
                continue
        latest, hidden = [], set()
        for name in sorted(entries,key=lambda n:str(entries[n][3]["at"]),reverse=True):
            if name in hidden:
                continue
            chain = set()
            cursor = name
            while cursor and cursor not in chain and cursor in entries:
                chain.add(cursor)
                parent,expected,_,_ = entries[cursor]
                if parent and (parent not in entries or expected!=entries[parent][2]):
                    break
                cursor = parent
            if cursor:
                continue
            try:
                verify(_local(self.runs/name))
            except Exception:
                continue
            hidden.update(chain-{name})
            latest.append(dict(entries[name][3], editions=len(chain)))
        return dict(current=current,items=[e for e in latest if e["run"] not in hidden])

    def combined(self,names,*,deep=False):
        """Read-only union with a separate, evidence-only bibliography layer."""
        require(isinstance(names,list) and 2<=len(names)<=20 and
                all(isinstance(n,str) and re.fullmatch(RUN_ID,n) for n in names) and
                len(names)==len(set(names)),"Invalid study selection")
        with self.lock:
            if self.state["status"] in ACTIVE:
                raise Problem(409,"현재 작업이 끝나면 함께 볼 수 있습니다.")
        nodes,edges,notes,claims,illustrations={},{},{},{},{}
        roots=[]
        records=[]
        for name in names:
            folder=_local(self.runs/name)
            verify(folder)
            record=read(_local(folder/"study.json"))
            records.append(record)
            state=complete(folder,record)
            uid=record["graph"]["seed"]
            roots.append(dict(run=name,id=uid,title=state["seed"],notes=len(state["readings"]),
                              result=state["result"],topic=state["topic"]))
            for n in state["nodes"]:
                node=nodes.setdefault(n["id"],dict(n,origins=[],anchor=False))
                node["origins"].append(name)
                node["anchor"] |= n["id"]==uid
            if len(nodes)>600:
                raise Problem(400,"한 화면에 600편까지 표시합니다. 연구 기록을 나누어 선택하세요.")
            for e in state["edges"]:
                edges.setdefault((e["source"],e["target"],e["kind"]),e)
            for n in state["readings"]:
                # Newest selected edition supplies the displayed note. Keep the source accessible.
                notes.setdefault(n["linked_work"],dict(n,origin=name))
            for r in state["relations"]:
                key=(r["source"],r["target"],r["kind"],r["accepted"])
                row=claims.setdefault(key,dict(r,origins=[]))
                row["origins"].append(name)
            for k,v in state.get("illustrations",{}).items():
                if v:illustrations.setdefault(k,v)
        with self.lock:
            if self.state["status"] in ACTIVE:
                raise Problem(409,"다른 연구가 시작됐습니다.")
            seq=self.state["seq"]
        papers=len({r["id"] for r in roots})
        evidence=wiki_bridges.inspect(records,deep=deep)
        if deep:
            return evidence
        return dict(initial(),seq=seq,status="done",phase="library",studies=roots,
                    seed=f"기준 논문 {papers}편 · 연구 기록 {len(roots)}건",label="통합 지도",
                    detail="저장된 연구의 근거와 관계를 모았습니다. 서로 다른 연구 사이의 논증은 추정하지 않습니다.",
                    nodes=list(nodes.values()),readings=list(notes.values()),edges=list(edges.values()),
                    relations=list(claims.values()),illustrations=illustrations,bibliography=evidence)

    def select_study(self, name):
        with self.lock:
            if self.state["status"] in ACTIVE:
                raise Problem(409,"연구가 끝나면 이전 기록으로 전환할 수 있습니다.")
            if not isinstance(name,str) or not re.fullmatch(RUN_ID,name):
                raise Problem(400,"유효한 연구 기록을 선택하세요.")
            try:
                folder = _local(self.runs/name)
                verify(folder)
                record = read(_local(folder/"study.json"))
                require(bool(record["runs"][-1].get("parent_sha256")) ==
                        _local(self.local/(name+".parent")).is_file(),"Missing predecessor")
                info = self.edition(folder,record)
            except Exception:
                raise Problem(409,"해당 연구 기록의 파일이나 이전 판본을 검증하지 못했습니다.") from None
            self.remember(folder)
            self.state = dict(initial(), **info, seq=self.state["seq"]+1)
            return self.snapshot()

    def remember(self, folder):
        temp = _local(self.local / (folder.name + ".tmp"))
        temp.write_text(folder.name, encoding="utf8")
        temp.replace(self.pointer)
        self.archive = folder

    def session(self, handle, data=None):
        """Only a random tab handle survives reload. Keep keys out of snapshots and files."""
        with self.lock:
            if not handle or not re.fullmatch("[a-f0-9]{64}", handle):
                return False
            if data is None:
                return handle == self.session_id
            if data.get("key"):
                key = authorize(data)
            elif handle == self.session_id:
                data["key"] = self.session_key
                key = authorize(data)
            else:
                raise Problem(401, "API 연결이 만료되었습니다. 키를 다시 입력하세요.")
            self.link_tab(handle,key.key)
            return True

    def edition(self, folder, study):
        result = complete(folder, study)
        def stage(path, record):
            usage = record["runs"][-1].get("usage") or {}
            return dict(path=f"/result/{path.name}/index.html", model=record["runs"][-1]["provider"],
                        notes=len(record["readings"]),
                        pairs=len(record["relations"]), agreed=sum(r["accepted"] for r in record["relations"]),
                        cost=usage.get("estimated_micro_usd", 0), requests=usage.get("responses", 0))

        stages = [stage(folder, study)]
        parent = prior = None
        metadata = _local(self.local / (folder.name + ".parent"))
        number = 1
        if metadata.exists():
            name = metadata.read_text("utf8").strip()
            require(re.fullmatch(RUN_ID, name), "Invalid preceding edition")
            parent = _local(self.runs / name)
            verify(parent)
            prior = read(parent / "study.json")
            require(study["runs"][-1]["parent_sha256"] == digest(prior), "Parent changed")
            self.history[parent.name] = parent
            stages.append(stage(parent, prior))
            child = prior
            number = 2
            seen = {folder.name, name}
            while (self.local / (name + ".parent")).is_file() and number <= 150:
                name = _local(self.local / (name + ".parent")).read_text("utf8").strip()
                require(name not in seen and re.fullmatch(RUN_ID, name), "Invalid history")
                seen.add(name)
                ancestor = _local(self.runs / name)
                record = read(ancestor / "study.json")
                require(child["runs"][-1]["parent_sha256"] == digest(record), "History changed")
                stages.append(stage(ancestor, record))
                self.history[name] = ancestor
                child = record
                number += 1
        self.history[folder.name] = folder
        result["steps"] = reading_steps(study, parent, prior, number)
        result["changes"] = wiki_radar.impact(prior,study) if prior else []
        result["editions"] = stages[::-1]
        result["fits"] = self.load_reports(folder, digest(study))
        result["excluded"] = self.desk.excluded(study["graph"]["seed"])
        receipt=_local(self.local/(folder.name+".dispatch.json"))
        if receipt.is_file() and receipt.stat().st_size<50000:
            try:
                item=read(receipt)
                record=item["record"]
                if (item["study"]==digest(study) and parent and record["parent"]==parent.name and
                    record["action"] in ("read","discover") and isinstance(record["why"],str) and
                    type(record["found"]) is int and all(isinstance(record[k],list) and
                    all(isinstance(s,str) for s in record[k]) for k in ("plan","tools"))):
                    result["supervisor"]={k:record[k] for k in ("parent","action","why","plan","tools","found")}
            except (OSError,ValueError,KeyError,TypeError):
                pass
        return result

    def load_reports(self, folder, study_hash):
        reports = []
        for path in self.reports.glob(folder.name + "-*.json"):
            if not re.fullmatch(RUN_ID + r"-[0-9a-f]{64}\.json", path.name):
                continue
            try:
                data = read(_local(path))
                token = digest(data)
                if data["study_sha256"] == study_hash and path.stem.endswith("-" + token):
                    reports.append(dict(data, report=f"/fit/{token}.json"))
            except (ValueError, OSError, KeyError, TypeError):
                continue
        return sorted(reports, key=lambda r: r["at"])

    def audit_previous(self, data):
        from .wiki_claims import audit_prior
        with self.lock:
            folder = self.archive
            if not folder or data.get("run") != folder.name or self.state["status"] != "done":
                raise Problem(409,"저장된 단일 연구를 먼저 여세요.")
        try:
            verify(folder)
            study = read(folder/"study.json")
            nodes = {n["id"]:n for n in study["graph"]["nodes"]}
            wanted = {row[side] for row in study["relations"] if row["accepted"]
                      for side in ("source","target")}
            docs = {uid:harness._document(study,nodes[uid],False) for uid in sorted(wanted)}
            report = audit_prior(study,docs)
        except (OSError, KeyError, ValueError, TypeError):
            raise Problem(409,"저장 원문과 근거 위치를 검증하지 못했습니다. 이 컴퓨터에서 원문을 읽은 판본을 선택하세요.") from None
        with self.lock:
            if self.archive != folder:
                raise Problem(409,"현재 판본에서 다시 확인하세요.")
            self.trail.add("recheck",job=secrets.token_hex(8),run=folder.name,
                           tool="audit_prior",result=digest(report),reviewed=report["reviewed"],held=report["held"])
        return report

    def monitoring(self,data):
        with self.lock:
            root=(self.state["nodes"] or [{}])[0].get("id","")
            action=data.get("action")
            if action=="show":
                return self.watch.snapshot(root)
            if (not root or not self.archive or self.state["status"]!="done"
                    or data.get("run")!=self.archive.name or data.get("root")!=root):
                raise Problem(409,"현재 연구 판본을 다시 확인하세요.")
            if action in ("resolve","reject"):
                result=self.watch.respond(root,data.get("item"),action)
                self.state["excluded"]=self.desk.excluded(root)
                self.state["seq"]+=1
            elif action in ("enable","disable"):
                if action=="enable" and data.get("consent") is not True:
                    raise Problem(403,"공개 색인 자동 조회에 동의해 주세요.")
                verify(self.archive)
                result=self.watch.configure(read(self.archive/"study.json"),action=="enable")
            elif action=="check" and self.watch.snapshot(root)["enabled"]:
                result=self.watch.snapshot(root)
            else:
                raise Problem(409,"이 연구의 변경 감지를 먼저 켜세요.")
            self.trail.add("watch_"+action,job=secrets.token_hex(8),root=root)
        if action in ("enable","check"):
            threading.Thread(target=self.watch.poll,daemon=True).start()
        return result

    def profile(self,data):
        with self.lock:
            require(isinstance(data,dict),"Invalid profile")
            action=data.get("action")
            root=(self.state["nodes"] or [{}])[0].get("id","")
            reports=self.state["fits"]
            if action!="show" and self.state["status"] in ACTIVE:
                raise Problem(409,"작업을 중지하거나 마친 후 변경해 주세요.")
            if action=="profile" and set(data)=={"action","goal","direct"}:
                self.desk.update(**data)
            elif action in ("reject","resolve","reopen") and set(data)=={"action","run","work"}:
                if not root or not self.archive or self.archive.name!=data["run"] or not (
                        any(r["linked_work"]==data["work"] for r in reports) or
                        action=="reopen" and data["work"] in self.desk.excluded(root)):
                    raise Problem(409,"현재 판본의 대조 보고서가 필요합니다.")
                self.desk.update(action,root=root,work=data["work"])
                self.trail.add(action,job=secrets.token_hex(8),run=data["run"],work=data["work"])
            else:
                require(data=={"action":"show"},"Unknown profile operation")
            items=[self.desk.assess(root,r) for r in reports] if root and self.state["status"]=="done" else []
            if root:
                self.state["excluded"]=self.desk.excluded(root)
            prior=[dict(work=u,title=next((e["title"] for e in reversed(self.desk.data["events"])
                    if e.get("work")==u and e.get("title")),u)) for u in self.desk.excluded(root)
                    if not any(r["linked_work"]==u for r in reports)]
            return dict(goal=self.desk.data["goal"],direct=self.desk.data["direct"],items=items,prior=prior,
                        events=self.desk.data["events"][-25:],run=self.state.get("run"))

    def _reuse(self,data,key,**inputs):
        require(data.get("refresh","0") in ("0","1"),"Invalid refresh")
        from .wiki_support import POLICY
        token=digest(dict(inputs,model=key.model,effort=key.effort,support_policy=POLICY))
        prior=self.desk.data["completed"].get(token)
        if prior and data.get("refresh")!="1":
            result=self.select_study(prior)
            self.desk.update("reuse",fingerprint=token,run=prior)
            self.trail.add("reuse",run=prior,input_sha256=token)
            return dict(result,reused=True)
        self.request_token=token

    def fit(self, data):
        with self.lock:
            require(set(data)-{"model","effort"} == {"pdf", "key", "approval", "run"}, "Missing attachment fields")
            if (not self.archive or self.state["status"] != "done" or data.get("run") != self.archive.name
                    or not self.state["readings"]):
                raise Problem(409, "완료한 연구와 기존 근거가 필요합니다.")
            pdf = data["pdf"]
            if not isinstance(pdf, bytes) or not pdf.startswith(b"%PDF-") or len(pdf) > _MAX_PDF:
                raise Problem(400, "16 MiB 이하의 공개 PDF만 대조할 수 있습니다.")
            signature = sha256(pdf).hexdigest()
            if any(x["pdf_sha256"] == signature for x in self.state["fits"]):
                self.desk.update("duplicate",pdf=signature,run=self.archive.name)
                self.trail.add("duplicate",run=self.archive.name,input_sha256=signature)
                raise Problem(409, "이미 대조한 PDF입니다. 기존 보고서를 확인하세요.")
            key = authorize(data)
            self.trail.approved("fit",key,self.archive.name,signature)
            self.stop_event = threading.Event()
            self.state.update(status="running", error=None)
            self.update(dict(phase="fit", label="새 논문 확인", detail="PDF 식별자를 공개 색인과 대조합니다."))
            self.worker = threading.Thread(target=self._fit, args=(self.archive, key, pdf), daemon=False)
            self.worker.start()
            return self.snapshot()

    def _fit(self, folder, key, pdf):
        stage = "resolve"
        try:
            from .wiki_fit import assess
            verify(folder)
            study = read(folder / "study.json")
            try:
                doc = attachment(pdf, self.local)
            except MissingIdentifier:
                with tempfile.TemporaryDirectory(dir=self.local) as tmp:
                    path = Path(tmp)/"paper.pdf"
                    path.write_bytes(pdf)
                    _, pdf = match_public_pdf(path, _download, lambda: harness.check_stop(self.stop_event))
                doc = attachment(pdf, self.local)
            seed = study["graph"]["nodes"][0]
            if doc["linked_work"] in self.desk.excluded(seed["id"]):
                raise Problem(409,"거절 또는 검토 완료한 논문입니다. 연구 기준에서 다시 열 수 있습니다.")
            if (any(n["linked_work"] == doc["linked_work"] for n in self.state["readings"])
                    or (study.get("input_document") or {}).get("id") == "upload-"+doc["sha256"]):
                raise Problem(409, "이미 읽은 논문입니다. 새 논문을 첨부하세요.")
            if any(x["linked_work"] == doc["linked_work"] for x in self.state["fits"]):
                raise Problem(409, "이미 같은 논문의 대조 보고서가 있어 추가 호출을 생략했습니다.")
            harness.check_stop(self.stop_event)
            stage = "fit"
            notes = [n for n in self.state["readings"] if n["linked_work"] != doc["linked_work"]]
            require(notes and any(n["linked_work"] == seed["id"] for n in notes), "Missing seed paper")
            with paid(key, self.stop_event) as model:
                finding = assess(model, study["topic"], seed, notes, doc, on_event=self.update)
            if finding["verdict"] in ("direct","partial") and finding["sources"]:
                prepare(pdf, self.local)
            data = dict(finding, at=now(), study_sha256=digest(study), pdf_sha256=doc["sha256"],
                        linked_work=doc["linked_work"], topic=study["topic"])
            with self.lock:
                harness.check_stop(self.stop_event)
                if data["verdict"] in ("direct","partial") and data["sources"]:
                    store_pdf(doc, harness.CACHE)
                    data["document_sha256"] = digest(doc)
                token = digest(data)
                self.reports.mkdir(exist_ok=True)
                save(_local(self.reports / f"{folder.name}-{token}.json"), data)
                self.state["fits"].append(dict(data, report=f"/fit/{token}.json"))
                self.desk.assess(seed["id"],data)
                self.trail.finish("compared",work=doc["linked_work"],result=token,verdict=data["verdict"],
                                  tools=["fit_reader","fit_challenge"],report_sha256=token)
                self.update(dict(phase="fit", label="새 논문 대조 완료", detail=data["reason"]),
                            status="done", error=None)
        except Exception as exc:
            with self.lock:
                msg = exc.message if isinstance(exc, Problem) else describe(exc, stage)
                if self.stop_event.is_set():
                    msg = "대조를 중지했습니다. 기존 연구는 유지했습니다."
                self.update(dict(phase="fit", label="새 논문 대조 보류", detail=msg), status="done", error=msg)

    def demo_state(self):
        with self.lock:
            if not self.example:
                verify(self.demo)
                self.example = initial()
                self.example.update(complete(self.demo, read(self.demo / "study.json")), seq=1)
            return dict(self.example, spent=spent())

    def snapshot(self, after=None):
        with self.lock:
            if after == self.state["seq"]:
                return None
            return dict({k: v[:] if isinstance(v, list) else v for k, v in self.state.items()}, spent=spent(),
                        usage=wiki_cost.summary(providers._ledger()),limit=providers.web_limit())

    def replay(self):
        with self.lock:
            if not self.recording:
                verify(self.case)
                data = complete(self.case, read(self.case / "study.json"))
                events = read(self.timeline)
                require(events[-1]["papers"] == len(data["nodes"]) and events[-1]["notes"] == len(data["readings"])
                        and events[-1]["pairs"] == len(data["relations"]), "Replay mismatch")
                if self.case.name == "reviewed":
                    audit = read(self.timeline.parent / "audit.json")
                    require(audit["reviewed"] == digest(read(self.case / "study.json")), "Review mismatch")
                    events.append(dict(events[-1], at=audit["at"], phase="review", label="제출 전 추가 근거 검토",
                                       seq=events[-1]["seq"]+1, detail=data["detail"]))
                self.recording = dict(data, events=events)
            return self.recording

    def update(self, event, **changes):
        with self.lock:
            s = self.state
            if s["status"] == "stopping" and not changes:
                return
            if self.stop_event.is_set() and changes.get("status") in ("cancelled","done"):
                self.desk.update("cancelled",phase=event["phase"])
            meta = {k: event[k] for k in ("phase", "label", "detail")}
            s.update(meta, done=event.get("done", 0), total=event.get("total", 0))
            s.update(changes)
            if self.trail.job:
                self.trail.add("stage",phase=meta["phase"],label=meta["label"][:90])
                if s["status"] not in ACTIVE:
                    outcome="cancelled" if self.stop_event.is_set() else "error" if s.get("error") else "finished"
                    self.trail.finish(outcome,phase=meta["phase"],run=s.get("run"),label=meta["label"][:90])
            for k in ("nodes", "edges", "ontology"):
                if k in event:
                    s[k] = event[k]
            if s["nodes"]:
                s["seed"] = s["nodes"][0]["title"]
            if event.get("reading"):
                upsert(s["readings"], event["reading"], ("linked_work",))
            if event.get("relation"):
                upsert(s["relations"], event["relation"], ("source", "target"))
            s["seq"] += 1
            s["events"].append(dict(meta, at=now(), seq=s["seq"], papers=len(s["nodes"]),
                                    notes=len(s["readings"]), pairs=len(s["relations"])))

    def start_collection(self, data):
        """Build a new wiki from a deliberately selected set of public PDFs."""
        with self.lock:
            if self.state["status"] in ACTIVE:
                raise Problem(409,"현재 연구가 끝나면 폴더를 분석할 수 있습니다.")
            key=authorize(data)
            fields=set(data)-{"key","model","effort","approval","topic","confirm","refresh"}
            if data.get("confirm")!="build-new-collection":
                raise Problem(403,"선택한 공개 논문의 분석과 새 위키 추가를 승인하세요.")
            if not 1<=len(fields)<=12 or fields!={f"paper{i}" for i in range(len(fields))}:
                raise Problem(400,"공개 PDF를 1~12편 선택하세요.")
            files=[data[f"paper{i}"] for i in range(len(fields))]
            if (sum(map(len,files))>64*1024**2 or
                    any(not isinstance(d,bytes) or not d.startswith(b"%PDF-") or len(d)>_MAX_PDF for d in files)):
                raise Problem(400,"한 파일은 16 MiB, 전체는 64 MiB 이내의 PDF만 지원합니다.")
            topic=public_text(data.get("topic","").strip() or DEFAULT_TOPIC)
            reuse=self._reuse(data,key,mode="folder",files=[sha256(f).hexdigest() for f in files],topic=topic,
                              profile=digest([self.desk.data[k] for k in ("goal","direct","decisions")]))
            if reuse:return reuse
            self.trail.approved("collection",key,fingerprint=self.request_token)
            self.stop_event=threading.Event()
            self.state=dict(initial(),seq=self.state["seq"],status="running",topic=topic)
            self.update(dict(phase="upload",label="폴더 논문 정리",detail=f"공개 PDF {len(files)}편의 중복과 판본을 확인합니다."))
            self.worker=threading.Thread(target=self._collection,args=(files,topic,key),daemon=False)
            self.worker.start()
            return self.snapshot()

    def _collection(self, files, topic, grant):
        parent=study=None
        complete_set=True
        seen=set()
        def check():
            harness.check_stop(self.stop_event)
        def event(label,detail):
            self.update(dict(phase="collection",label=label,detail=detail))
        try:
            with tempfile.TemporaryDirectory(dir=self.local) as tmp:
                path=Path(tmp)/"paper.pdf"
                for index,pdf in enumerate(files,1):
                    check()
                    event(f"판본 확인 {index} / {len(files)}","논문 번호와 공개 원문을 대조합니다.")
                    try:
                        try:
                            doc=attachment(pdf,self.local)
                        except MissingIdentifier:
                            path.write_bytes(pdf)
                            _,pdf=match_public_pdf(path,_download,check)
                            doc=attachment(pdf,self.local)
                    except (ValueError,OSError) as exc:
                        complete_set=False
                        event(f"{index}번째 PDF 보류",describe(exc,"resolve"))
                        continue
                    uid=doc["linked_work"]
                    if uid in seen or study and any(n["linked_work"]==uid for n in study["readings"]):
                        event("중복 독해 생략",doc["title"])
                        continue
                    seen.add(uid)
                    check()
                    dest=self.runs/("web-"+secrets.token_hex(12))
                    with paid(grant,self.stop_event) as model:
                        opts=dict(online=True,model=model,focus="auto",neighbors=2,max_expansions=0,
                                  max_rechecks=10,on_event=self.update,stop_event=self.stop_event)
                        if not study:
                            event("기준 논문 선정",doc["title"])
                            path.write_bytes(pdf)
                            seed=identify_pdf(path)
                            prepare(pdf,self.local)
                            check()
                            result=harness.build(seed,topic,dest,pdf=path,**opts)
                        else:
                            item=self._review_candidate(model,study,doc,pdf,event)
                            if not item:
                                continue
                            result=harness.build(None,None,dest,resume=parent,admission=item,
                                excluded=self.desk.excluded(study["graph"]["seed"]),**opts)
                    check()
                    self._finish(dest,result,parent,collecting=True)
                    parent,study=dest,result
            if not parent:
                raise ValueError("No verified edition")
            with self.lock:
                check()
                if complete_set:
                    self.desk.update("complete",fingerprint=self.request_token,run=parent.name)
                self.update(dict(phase="publish",label="폴더 위키 검증 완료",
                                 detail=f"선택 {len(files)}편 · 위키 {len(study['readings'])}편 · 추가 검증 {len(study.get('admissions',[]))}편"),status="done")
        except Exception as exc:
            with self.lock:
                stopped=self.stop_event.is_set()
                msg="폴더 분석을 중지했습니다." if stopped else describe(exc,self.state["phase"])
                if parent:
                    self.update(dict(phase="publish",label="마지막으로 검증된 위키",detail=msg),
                                **dict(self.edition(parent,study),label="마지막으로 검증된 위키",detail=msg,error=msg))
                else:
                    self.update(dict(phase="collection",label="폴더 분석 중지",detail=msg),
                                status="cancelled" if stopped else "error",error=msg)

    def start(self, data):
        with self.lock:
            if self.state["status"] in ACTIVE:
                raise Problem(409, "진행 중인 연구가 있습니다. 완료 또는 중단 후 시작하세요.")
            key = authorize(data)
            mode = data.get("mode", "paper")
            require(mode in ("title", "plan", "paper"), "Invalid source mode")
            if mode == "paper":
                if ("pdf" in data) == ("link" in data) or "query" in data:
                    raise Problem(400, "PDF 또는 arXiv 링크 중 하나만 입력하세요.")
            elif "pdf" in data or "link" in data:
                raise Problem(400, "논문이나 계획 중 하나만 선택하세요.")
            query = public_text(data.get("query","").strip(), limit=320) if mode == "title" else ""
            require(mode == "title" or "query" not in data, "Unexpected search field")
            arxiv = arxiv_pdf_id(data["link"]) if "link" in data else None
            pdf = data.get("pdf")
            if mode == "paper" and not arxiv and (not isinstance(pdf, bytes) or not pdf.startswith(b"%PDF-") or len(pdf) > _MAX_PDF):
                raise Problem(400, "16 MiB 이하의 논문 PDF를 선택하세요.")
            topic = public_text(data.get("topic", "").strip() or ("" if mode == "plan" else DEFAULT_TOPIC))
            depth = data.get("expansions", "1")
            require(depth in ("0", "1", "2", "3"), "Invalid search range")
            focus = data.get("focus", "all")
            require(focus in ("all", "auto"), "Invalid reading mode")
            reuse=self._reuse(data,key,mode=mode,topic=topic,query=query,depth=depth,focus=focus,
                              source=sha256(pdf).hexdigest() if pdf else arxiv)
            if reuse:return reuse
            self.trail.approved("start",key,fingerprint=self.request_token)
            self.stop_event = threading.Event()
            self.state = dict(initial(), seq=self.state["seq"], status="running", topic=topic)
            if mode == "paper":
                self.update(dict(phase="upload", label="arXiv 원문 요청" if arxiv else "PDF 접수",
                                 detail="첫 쪽의 DOI 또는 arXiv 식별자를 확인합니다."))
            else:
                self.update(dict(phase="resolve", label="논문 원제 확인" if query else "실험 계획에서 검색어 선정",
                                 detail=query or topic))
            self.worker = threading.Thread(target=self._research, args=(pdf, topic, key, int(depth), arxiv,
                                           "auto" if focus == "auto" else None, mode, query), daemon=False)
            self.worker.start()
            return self.snapshot()

    def more(self, data):
        with self.lock:
            if (not self.archive or self.state["status"] != "done" or data.get("run") != self.archive.name):
                raise Problem(409, "해당 판본에서 이어갈 수 없습니다. 현재 판본을 확인하세요.")
            key = authorize(data)
            excluded=self.desk.excluded((self.state["nodes"] or [{}])[0].get("id",""))
            options = [o for o in self.state["steps"]["options"] if o["id"] not in excluded]
            focus = data.get("focus")
            if not options or (focus != "auto" and not any(x["id"] == focus for x in options)):
                raise Problem(400, "아직 읽지 않은 원문을 선택하세요.")
            previous = self.snapshot()
            self.trail.approved("more",key,self.archive.name,digest(focus))
            self.stop_event = threading.Event()
            self.state.update(status="running", result=None, download=None, steps=None, verdict=None, error=None,
                              events=self.state["events"][:], readings=self.state["readings"][:],
                              relations=self.state["relations"][:])
            self.update(dict(phase="read", label="다음 독해 준비", detail="이전 판본의 원문과 근거를 다시 확인합니다."))
            self.worker = threading.Thread(target=self._continue, args=(self.archive, key, focus, previous), daemon=False)
            self.worker.start()
            return self.snapshot()

    def admit(self, data):
        with self.lock:
            if not self.archive or self.state["status"] != "done" or data.get("run") != self.archive.name:
                raise Problem(409, "현재 위키 판본에서 다시 대조해 주세요.")
            if data.get("confirm") != "add":
                raise Problem(403, "선택한 논문의 위키 추가를 승인하세요.")
            key = authorize(data)
            verify(self.archive)
            study = read(self.archive/"study.json")
            report = next((r for r in self.load_reports(self.archive, digest(study))
                           if r["report"] == data.get("report")), None)
            if not report or report["verdict"] not in ("direct","partial") or not report["sources"]:
                raise Problem(409, "이 판본에서 관련성이 확인된 대조 보고서가 필요합니다.")
            report.pop("report")
            if report["linked_work"] in self.desk.excluded(study["graph"]["seed"]):
                raise Problem(409,"거절 또는 검토 완료한 논문입니다. 연구 기준에서 다시 열어 주세요.")
            if any(n["linked_work"] == report["linked_work"] for n in study["readings"]):
                raise Problem(409, "이미 원문을 읽은 논문입니다.")
            if "document_sha256" not in report:
                pdf = data.get("pdf")
                if not pdf or len(pdf)>_MAX_PDF or sha256(pdf).hexdigest() != report["pdf_sha256"]:
                    raise Problem(409, "이전 버전에서 대조한 동일한 PDF를 첨부하세요.")
                doc = attachment(pdf, self.local)
                if doc["linked_work"] != report["linked_work"]:
                    raise Problem(409, "논문 식별자가 변경되었습니다.")
                store_pdf(doc, harness.CACHE)
            doc = fetch_pdf("upload-"+report["pdf_sha256"], harness.CACHE)
            require(digest(doc) == report.get("document_sha256",digest(doc)), "Changed attachment")
            item = dict(document=store_pdf(doc, harness.CACHE), report=report, report_sha256=digest(report), approved=True)
            harness.check_admission(item, study["topic"], digest(study), study["readings"])
            self.trail.approved("admit",key,self.archive.name,digest(report))
            previous = self.snapshot()
            self.stop_event = threading.Event()
            self.state.update(status="running", result=None, download=None, steps=None, verdict=None, error=None)
            self.update(dict(phase="admit",label="위키 추가 승인",detail=report["title"]))
            self.worker = threading.Thread(target=self._continue, args=(self.archive,key,"auto",previous,item),daemon=False)
            self.worker.start()
            return self.snapshot()

    def _continue(self, parent, key, focus, previous, admission=None):
        try:
            dest = self.runs / ("web-" + secrets.token_hex(12))
            with paid(key, self.stop_event) as model:
                study = harness.build(None, None, dest, model=model, online=True, resume=parent,
                                      excluded=self.desk.excluded(previous["nodes"][0]["id"]),
                                      cached_only=admission is None, admission=admission,
                                      max_expansions=0, neighbors=2, max_rechecks=10, focus=focus,
                                      on_event=self.update, stop_event=self.stop_event)
            self._finish(dest, study, parent)
        except Exception as exc:
            with self.lock:
                msg = "이어 읽기를 중지했습니다." if self.stop_event.is_set() else describe(exc, self.state["phase"])
                previous.update(seq=self.state["seq"], events=self.state["events"])
                self.state = previous
                self.update(dict(phase="read", label="직전 판본 유지", detail=msg), error=msg)

    def stop(self):
        with self.lock:
            if self.planning:
                self.planning.set()
            if self.state["status"] == "running":
                self.stop_event.set()
                self.update(dict(phase=self.state["phase"], label="중단 요청", detail="진행 중인 응답을 정리합니다."),
                            status="stopping")
            return self.snapshot()

    def _finish(self, dest, study, parent=None, *, collecting=False, supervisor=None):
        self.update(dict(phase="verify", label="원문 대조", detail="보관한 본문과 근거 위치, 위키 파일을 검사합니다."))
        verify(dest, originals=True)
        with self.lock:
            if self.stop_event.is_set():
                raise harness.Cancelled()
            if parent:
                _local(self.local / (dest.name + ".parent")).write_text(parent.name, encoding="utf8")
            info = self.edition(dest, study)
            if supervisor:
                # Retain the public dispatch, not the conversation, credentials or provider payloads.
                log={k:supervisor[k] for k in ("parent","action","why","plan","tools","found")}
                save(_local(self.local/(dest.name+".dispatch.json")),dict(study=digest(study),record=log))
            info["supervisor"]=supervisor
            prior=read(parent/"study.json") if parent else {}
            self.trail.publication(dest,study,parent,prior,collecting=collecting)
            self.remember(dest)
            if parent and self.watch.snapshot(study["graph"]["seed"])["enabled"]:
                self.watch.configure(study,True)
            if not parent and not collecting and getattr(self,"request_token",None):
                self.desk.update("complete",fingerprint=self.request_token,run=dest.name)
            if collecting:
                info.update(status="running",label="중간 위키 저장")
            self.update(info, **info)

    def _research(self, pdf, topic, key, expansions, arxiv=None, focus=None, mode="paper", query=""):
        try:
            dest = self.runs / ("web-" + secrets.token_hex(12))
            def build(model, seed, paper=None):
                def progress(event):
                    if event.get("nodes") and paper and paper.exists():
                        paper.unlink()
                    self.update(event)
                return harness.build(seed, topic, dest, model=model, online=True, pdf=paper,
                                     max_expansions=0 if focus else expansions, neighbors=2, max_rechecks=10,
                                     focus=focus, on_event=progress, stop_event=self.stop_event)
            if mode != "paper":
                from .wiki_seed import anchor
                def emit(label, detail):
                    self.update(dict(phase="resolve", label=label, detail=detail))
                with paid(key, self.stop_event) as model:
                    seed = anchor(mode, query or topic, model, emit, self.stop_event)
                    study = build(model, seed)
                return self._finish(dest, study)
            if arxiv:
                harness.check_stop(self.stop_event)
                pdf = _download("arxiv.org", "/pdf/" + arxiv, _MAX_PDF, online=True)
                require(pdf.startswith(b"%PDF-") and len(pdf) <= _MAX_PDF, "Expected a bounded arXiv PDF")
                harness.check_stop(self.stop_event)
            with tempfile.TemporaryDirectory(dir=self.local) as tmp:
                paper = Path(tmp) / "paper.pdf"
                paper.write_bytes(pdf)
                if arxiv:
                    _, pages, seed = _inspect(paper)
                    require(seed == arxiv.partition("v")[0], "The arXiv PDF identifies another work")
                    if "v" in arxiv:
                        require(re.search(r"\barXiv:\s*" + re.escape(arxiv) + r"\b", pages[0], re.I | re.ASCII),
                                "The arXiv PDF identifies another version")
                else:
                    try:
                        seed = identify_pdf(paper)
                    except MissingIdentifier:
                        self.update(dict(phase="resolve",label="논문 번호 없는 PDF 대조",
                                         detail="제목으로 공개판을 찾고 모든 쪽의 본문을 대조합니다."))
                        seed, pdf = match_public_pdf(paper, _download, lambda: harness.check_stop(self.stop_event))
                        paper.write_bytes(pdf)
                        self.update(dict(phase="resolve",label="공개판 일치",
                                         detail=f"모든 쪽을 대조한 arXiv {seed} 공개판을 사용합니다."))
                if self.stop_event.is_set():
                    raise harness.Cancelled()
                self.update(dict(phase="upload",label="원문 표와 그림 확인",detail="공개 PDF에서 표와 그림이 있는 부분을 찾습니다."))
                prepare(pdf,self.local)
                harness.check_stop(self.stop_event)
                with paid(key, self.stop_event) as model:
                    study = build(model, seed, paper)
            self._finish(dest, study)
        except Exception as exc:
            with self.lock:
                phase = self.state["phase"]
                if self.stop_event.is_set() or isinstance(exc, harness.Cancelled):
                    self.update(dict(phase=phase, label="연구 중단", detail="완료된 독해만 볼 수 있습니다."), status="cancelled")
                else:
                    msg = describe(exc, phase)
                    self.update(dict(phase=phase, label="연구 중지", detail=msg), status="error", error=msg)

    def interrupt(self, handle, turn):
        """Stop only this tab's addressed chat turn. A delayed stop cannot stop its successor."""
        require(isinstance(turn,str) and re.fullmatch("[a-f0-9]{64}",turn),"Invalid chat turn")
        with self.lock:
            if not self.session(handle):
                raise Problem(401,"이 탭의 연결이 만료되었습니다.")
            ref=(handle,turn)
            if ref not in self.interrupted:
                self.interrupted.append(ref)
            if self.plan_turn==ref and self.planning:
                self.planning.set()
            if self.ticket_turn==ref:
                self.dispatch_ticket=self.ticket_turn=None
            if (self.research_turn and self.research_turn[:2]==ref
                    and self.research_turn[2] is self.stop_event and self.state["status"] in ACTIVE):
                self.stop()
                return dict(stopping=True)
            return dict(stopping=False)

    def workspace(self,data,handle):
        """Plan against a pinned snapshot. A preview never changes the active research."""
        from .wiki_workspace import plan
        grant=authorize(data)
        if data.get("confirm")!="plan-workspace":
            raise Problem(403,"현재 화면과 기록을 사용하는 마스터를 먼저 승인하세요.")
        public_text(data["question"],limit=1000)
        turn=data.get("turn")
        require(turn is None or isinstance(turn,str) and re.fullmatch("[a-f0-9]{64}",turn),"Invalid chat turn")
        require(isinstance(data.get("steering",False),bool),"Invalid redirect")
        ref=(handle,turn)
        base=self.snapshot()
        if base["status"] in ACTIVE or sum(bool(data.get(k)) for k in ("run","studies","demo","replay"))!=1:
            raise Problem(409,"현재 연구 또는 기록을 확인하세요.")
        if data.get("studies"):
            state=self.combined(data["studies"])
        elif data.get("replay") is True:
            state=self.replay()
        elif data.get("demo") is True:
            state=self.demo_state()
        elif data.get("run") and data["run"]==base.get("run") and data.get("seq")==base["seq"]:
            state=base
        else:
            raise Problem(409,"열린 판본이 변경됐습니다. 다시 요청하세요.")
        def preview(refs,stage):
            if len(refs)>1:
                return self.combined(refs)
            def load(name):
                require(re.fullmatch(RUN_ID,name),"Invalid study")
                folder=_local(self.runs/name)
                verify(folder)
                with self.lock:
                    return self.edition(folder,read(folder/"study.json"))
            result=load(refs[0])
            if stage:
                result=load(result["editions"][stage-1]["path"].split("/")[2])
            return result
        cancel=threading.Event()
        def check():
            with self.lock:
                if (cancel.is_set() or ref in self.interrupted or handle!=self.session_id or self.session_key!=grant.key
                        or self.state["seq"]!=base["seq"] or providers.web_limit()!=grant.limit):
                    raise Problem(409,"작업을 중지했거나 화면 또는 승인이 변경되어 계획을 폐기했습니다.")
        with self.lock:
            check()
            if self.planning and not self.planning.is_set():
                raise Problem(409,"진행 중인 요청이 있습니다.")
            self.planning=cancel
            self.plan_turn=ref
            plan_job=self.trail.approved("chat",grant,self.state.get("run"),digest(data["question"]),chat=True)
            self.plan_progress="화면과 요청 확인"
            self.dispatch_ticket=self.ticket_turn=None
        def report(label):
            with self.lock:
                check()
                if self.planning is cancel:
                    self.plan_progress=label
        try:
            settings=dict(model=grant.model,effort=grant.effort,limit=grant.limit,
                          estimatedUSD=base["usage"]["estimated"]/1_000_000)
            with paid(grant,cancel) as model:
                result=plan(model,state,data,lambda:self.library()["items"],preview,check,settings,report)
            with self.lock:
                check()
                self.trail.add("chat_plan",job=plan_job,operations=[s["op"] for s in result["steps"]],
                               modes=[s["mode"] for s in result["steps"] if s["op"]=="research"],
                               tools=result.get("tools",[]))
                for step in result["steps"]:
                    if step["op"]=="research":
                        step["ticket"]=secrets.token_hex(20)
                        self.ticket_turn=ref
                        self.dispatch_ticket=(handle,step.copy(),data["question"],grant.model,grant.effort,grant.limit)
                return result
        except Problem:
            raise
        except Exception as exc:
            check()
            raise Problem(502,describe(exc,"chat")) from None
        finally:
            with self.lock:
                if self.planning is cancel:
                    self.planning=self.plan_turn=None

    def supervise(self,data):
        """A limited grant for one user turn. No model can grant itself another turn."""
        with self.lock:
            if data.get("confirm")!="supervise-current-edition":
                raise Problem(403,"이 탭에서 마스터의 연구 범위와 한도를 승인하세요.")
            if not self.archive or self.state["status"]!="done" or data.get("run")!=self.archive.name:
                raise Problem(409,"진행 중인 작업이 끝난 뒤 현재 판본에서 요청하세요.")
            question=public_text(data["question"],limit=1000).strip()
            context=public_text(data["previous"],limit=1000) if data.get("previous") else ""
            focus=data.get("paper","")
            require(not focus or any(p["id"]==focus for p in self.state["nodes"]),"Unknown paper")
            grant=authorize(data)
            ticket=self.dispatch_ticket
            if not ticket or ticket[0]!=self.session_id or ticket[2:]!=(question,grant.model,grant.effort,grant.limit) or (
                    ticket[1]["ticket"]!=data.get("ticket") or ticket[1]["run"]!=data["run"]
                    or ticket[1].get("id","")!=focus):
                raise Problem(409 if "ticket" in data else 403,"화면과 작업을 검증한 새 마스터 계획이 필요합니다.")
            intent=ticket[1]["mode"]
            self.trail.approved(intent,grant,self.archive.name,digest(question))
            self.dispatch_ticket=None
            previous=self.snapshot()
            self.stop_event=threading.Event()
            self.research_turn=(*self.ticket_turn,self.stop_event) if self.ticket_turn else None
            self.ticket_turn=None
            self.state.update(status="running",error=None,events=previous["events"][:],
                              readings=previous["readings"][:],relations=previous["relations"][:],
                              supervisor=dict(id=secrets.token_hex(12),parent=self.archive.name,reply=None))
            self.update(dict(phase="master",label="마스터 · 요청 확인",detail="현재 위키, 선택 논문과 남은 원문을 확인합니다."))
            self.worker=threading.Thread(target=self._supervise,
                args=(self.archive,grant,previous,question,context,focus,data.get("display"),intent),daemon=False)
            self.worker.start()
            return self.snapshot()

    def _supervise(self,parent,grant,previous,question,context,focus,display,intent=""):
        from . import wiki_master
        from .wiki_chat import respond
        def check():
            harness.check_stop(self.stop_event)
        held=[]
        def event(label,detail):
            if label in ("후보 보류","위키 추가 보류","연구 기준 · 편입 보류","검토 완료 · 생략"):
                held.append(label+" · "+detail[:250])
            self.update(dict(phase="master",label=label,detail=detail))
        def restore(label,answer,*,error=None):
            with self.lock:
                previous.update(seq=self.state["seq"],events=self.state["events"],
                                supervisor=dict(self.state["supervisor"],reply=answer))
                self.state=previous
                self.update(dict(phase="publish",label=label,detail=error or "기존 판본을 유지했습니다."),error=error)
        try:
            verify(parent)
            study=read(parent/"study.json")
            excluded=self.desk.excluded(study["graph"]["seed"])
            options=[o for o in previous["steps"]["options"] if o["id"] not in excluded]
            with paid(grant,self.stop_event) as model:
                if intent=="continue":
                    route=dict(action="read",ids=[focus or "auto"],why="선택한 판본의 미독 원문을 확인합니다.",
                               plan=["원문 독해","논증 재검토"],tools=["read_next"],candidates={})
                else:
                    route=wiki_master.dispatch(model,study,options,question,context,focus,event,check,display,intent=intent)
                check()
                if intent in ("citing","discover") and (route["action"] not in ("discover","clarify")
                        or (intent=="citing" and route["action"]=="discover" and route.get("cites")!=(focus or study["graph"]["seed"]))):
                    return restore("검색 범위 확인 필요",dict(answer="요청한 범위의 검색을 확인하지 못해 기존 판본을 유지했습니다.",sources=[]))
                with self.lock:
                    self.state["supervisor"]=dict(self.state["supervisor"],
                        **{k:route[k] for k in ("action","why","plan","tools")},found=len(route["candidates"]))
                    self.trail.add("dispatch",tools=route["tools"],intent=route["action"],found=len(route["candidates"]),
                                   selected=route.get("ids",[])[:8])
                if route["action"]=="clarify":
                    with self.lock:
                        self.state["supervisor"]=dict(self.state["supervisor"],clarify=route["why"])
                    return restore("연구 방향 확인",dict(answer=route["why"],sources=[]))
                if route["action"]=="map":
                    with self.lock:
                        self.state["supervisor"]=dict(self.state["supervisor"],map=route["map"])
                    return restore("화면 설정 선택",dict(answer=route["why"],sources=[]))
                if route["action"]=="answer":
                    event("위키 근거 대조",route["why"])
                    answer=respond(previous,question,context,model=model,focus=focus)
                    check()
                    return restore("근거 답변 완료",answer)
                admission=None
                if route["action"]=="discover":
                    for uid in route["ids"]:
                        check()
                        if uid in excluded:
                            event("검토 완료 · 생략",uid)
                            continue
                        node=route["candidates"][uid]
                        event("공개 PDF 확인",node["title"])
                        try:
                            aid=arxiv_pdf_id("https://arxiv.org/abs/"+node["arxiv_id"])
                            pdf=_download("arxiv.org","/pdf/"+aid,_MAX_PDF,online=True)
                            check()
                            doc=attachment(pdf,self.local)
                            require(doc["linked_work"]==uid and doc["url"]=="https://arxiv.org/abs/"+aid,
                                    "Candidate identity mismatch")
                            with self.lock:
                                task=self.state["supervisor"]
                                task["reviewed"]=task.get("reviewed",0)+1
                            admission=self._review_candidate(model,study,doc,pdf,event)
                            with self.lock:
                                self.trail.add("candidate",work=uid,pdf_sha256=doc["sha256"],
                                               decision="admit" if admission else "hold")
                        except PermissionError:
                            raise
                        except (ValueError,OSError) as exc:
                            event("후보 보류",node["title"]+" · "+describe(exc,"admit"))
                            continue
                        if admission:
                            if route.get("cites"):
                                admission["cites"]=route["cites"]
                            break
                    if not admission:
                        detail="검색한 범위에서 편입할 논문을 확인하지 못해 기존 위키를 유지했습니다."
                        if held:
                            detail+="\n"+"\n".join(held[:3])
                        return restore("추가 원문 없음",dict(answer=detail,sources=[]))
                    choice="auto"
                else:
                    choice=route["ids"][0]
                    require(options and (choice=="auto" or any(n["id"]==choice for n in options)),
                            "Unknown selection")
                check()
                dest=self.runs/("web-"+secrets.token_hex(12))
                result=harness.build(None,None,dest,model=model,online=True,resume=parent,
                    excluded=excluded,
                    cached_only=admission is None,admission=admission,focus=choice,max_expansions=0,
                    neighbors=2,max_rechecks=10,on_event=self.update,stop_event=self.stop_event)
                before={n["linked_work"] for n in study["readings"]}
                new=[n for n in result["readings"] if n["linked_work"] not in before]
                if not new:
                    return restore("추가 원문 없음",dict(answer="추가 독해를 검증하지 못해 기존 판본을 유지했습니다.",sources=[]))
                check()
                event("마스터 · 새 근거 정리",new[0]["title"])
                verify(dest,originals=True)
                snapshot=complete(dest,result)
                # Only claims from freshly verified passages may answer a discovery request.
                ids={n["linked_work"] for n in new}
                points=[dict(n["points"][0],id=n["linked_work"],title=n["title"])
                        for n in snapshot["readings"] if n["linked_work"] in ids and n["points"]]
                answer=dict(answer=new[0]["thesis"],sources=points)
                if points:
                    from .wiki_chat import generate
                    try:
                        text,refs=generate(model,question,points,[],False)
                        if refs:
                            answer=dict(answer=text,sources=refs,model=True)
                    except Exception:
                        check()  # A failed summary cannot invalidate verified primary evidence.
            check()
            self._finish(dest,result,parent,supervisor=dict(self.state["supervisor"],reply=answer))
        except Exception as exc:
            msg="연구를 중지했습니다." if self.stop_event.is_set() else describe(exc,self.state["phase"])
            restore("직전 판본 유지",dict(answer=msg,sources=[]),error=msg)

    def _review_candidate(self,model,study,doc,pdf,event):
        from .wiki_fit import assess
        root=study["graph"]["seed"]
        if doc["linked_work"] in self.desk.excluded(root):
            event("검토 완료 · 생략",doc["title"])
            return None
        topic=study["topic"]
        event("추가 논문 관련성 검토",doc["title"])
        verdict=assess(model,topic,study["graph"]["nodes"][0],study["readings"],doc,on_event=self.update)
        harness.check_stop(self.stop_event)
        if verdict["verdict"] not in ("direct","partial") or not verdict["sources"]:
            event("위키 추가 보류",doc["title"]+" · "+verdict["reason"])
            return None
        report=dict(verdict,at=now(),study_sha256=digest(study),pdf_sha256=doc["sha256"],
                    document_sha256=digest(doc),linked_work=doc["linked_work"],topic=topic)
        if self.desk.data["goal"] or self.desk.data["direct"]:
            decision=self.desk.assess(root,report)
            if decision["state"]!="review":
                event("연구 기준 · 편입 보류",decision["reason"])
                return None
        prepare(pdf,self.local)
        item=dict(document=store_pdf(doc,harness.CACHE),report=report,report_sha256=digest(report),approved=True)
        harness.check_admission(item,topic,digest(study),study["readings"])
        event("관련 논문 추가",doc["title"])
        return item


def multipart(content_type, body, *, collection=False):
    require(content_type.startswith("multipart/form-data;") and "\n" not in content_type
            and "\r" not in content_type and len(content_type) < 240, "Bad upload")
    msg = BytesParser(policy=policy.default).parsebytes(
        b"Content-Type: " + content_type.encode("ascii") + b"\r\n\r\n" + body)
    require(msg.is_multipart() and not msg.defects, "Malformed form")
    data = {}
    for part in msg.iter_parts():
        field = part.get_param("name", header="Content-Disposition")
        batch_file=collection and isinstance(field,str) and re.fullmatch("paper(?:[0-9]|1[01])",field)
        require(part.get_content_disposition() == "form-data" and field not in data and
                (batch_file or field in ("key", "topic", "expansions", "pdf", "link", "approval", "focus", "run", "confirm", "report","mode","query","model","effort","refresh")) and not part.is_multipart()
                and not part.get("Content-Transfer-Encoding"), "Invalid field")
        raw = part.get_payload(decode=True)
        require(batch_file or field == "pdf" or len(raw) <= 6000, "Text too long")
        data[field] = raw if batch_file or field == "pdf" else raw.decode("utf8")
    return data


def current_html(folder, local=None):
    study = read(folder/"study.json")
    if study["version"]!=4:
        return (folder/"index.html").read_bytes()
    return render_html(study, saved_excerpts(folder,study),
                       previews(study,local) if local else None).encode("utf8")


def archive_bytes(folder):
    verify(folder)
    out = io.BytesIO()
    with ZipFile(out, "w", ZIP_DEFLATED) as z:
        files=read(folder/"checksums.json")
        html=current_html(folder)
        files["index.html"]=sha256(html).hexdigest()
        for path in [*files,"checksums.json"]:
            require(re.fullmatch(r"index\.html|(?:study|intent|checksums)\.json|" + PAGE,
                                 path), "Unexpected archive entry")
            if path=="index.html":
                z.writestr(path,html)
            elif path=="checksums.json":
                z.writestr(path,compact(files))
            else:
                z.write(_local(folder / path), path)
    return out.getvalue()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # Neither request data nor remote exceptions go into an access log.

    def setup(self):
        self.request.settimeout(25)
        super().setup()

    def send(self, body, mime="application/json", code=200, filename=None):
        if not isinstance(body, bytes):
            body = compact(body).encode("utf8")
        self.send_response(code)
        self.send_header("Content-Type", mime)
        if filename:
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'unsafe-inline'; "
                         "style-src 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; "
                         "frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(body)

    def guard(self):
        origin = "http://" + self.server.host
        if (self.command=="GET" and self.headers.get_all("Host")==[self.server.host]
                and urlsplit(self.path).path=="/google/callback"):
            return  # One-time state and PKCE protect this cross-site navigation.
        if (self.headers.get_all("Host") != [self.server.host]
                or self.headers.get("Origin", origin) != origin
                or self.headers.get("Sec-Fetch-Site", "none") not in ("same-origin", "none")):
            raise Problem(403, "로컬 연구실에서만 요청할 수 있습니다.")
        if self.command == "POST" and self.headers.get_all("Origin") != [origin]:
            raise Problem(403, "페이지를 새로고침한 뒤 다시 시도하세요.")

    def do_GET(self):
        try:
            self.guard()
            self.route()
        except Problem as exc:
            self.send(dict(error=exc.message), code=exc.code)
        except (OSError, TimeoutError):
            self.send(dict(error="파일 또는 네트워크 연결을 확인하세요."), code=502)
        except Exception:
            self.send(dict(error="검증된 결과를 열 수 없습니다."), code=400)

    do_POST = do_GET

    def route(self):
        app = self.server.studio
        url = urlsplit(self.path)
        path = url.path
        handle = self.headers.get("X-Nexus-Session", "")
        if self.command == "POST":
            size = int(self.headers.get("Content-Length", "0"))
            if (self.headers.get("Transfer-Encoding") or size < 0
                    or size > (64*1024**2+32000 if path=="/api/collection" else _MAX_PDF + 16000 if path in ("/api/start","/api/fit","/api/admit") else 20000)):
                raise Problem(413, "요청 크기를 확인하세요. PDF는 16 MiB까지 지원합니다.")
            body = self.rfile.read(size)
            require(len(body) == size, "Incomplete request")
            # Only same-origin, bounded bodies reach here. Drain them before returning a
            # stale-token error so Windows does not reset a large, in-flight upload.
            if not secrets.compare_digest(self.headers.get("X-Nexus-Token",""),app.token):
                raise Problem(403, "서버가 다시 시작됐습니다. 페이지를 새로고침하고 다시 시도하세요.")
            if path in ("/api/drive","/api/watch","/api/trail","/api/recheck"):
                require(self.headers.get_content_type()=="application/json","Expected JSON")
                data=json.loads(body)
                if path=="/api/recheck":
                    return self.send(app.audit_previous(data))
                if path=="/api/watch":
                    return self.send(app.monitoring(data))
                if path=="/api/trail":
                    with app.lock:
                        report=app.trail.report()
                        report["watch"]=[{k:v for k,v in e.items() if k not in ("goal","title")}
                                         for e in app.watch.data.get("events",[])]
                        report["decisions"]=[{k:e[k] for k in ("at","action","root","work","pdf",
                            "state","metric","previous","direct") if k in e}
                            for e in app.desk.data.get("events",[]) if e.get("action") in
                            ("assess","resolve","reject","reopen","cancelled")]
                        return self.send(report)
                try:
                    result=app.drive.action(handle,self.server.host,data)
                except wiki_drive.DriveError as exc:
                    raise Problem(400,str(exc)) from None
                if isinstance(result,bytes):
                    return self.send(result,"application/pdf",filename="drive-paper.pdf")
                return self.send(result)
            if path == "/api/profile":
                require(self.headers.get_content_type()=="application/json","Expected JSON")
                return self.send(app.profile(json.loads(body)))
            if path in ("/api/history/combined","/api/history/bibliography"):
                require(self.headers.get_content_type()=="application/json","Expected JSON")
                data=json.loads(body)
                require(isinstance(data,dict) and set(data)=={"runs"},"Expected study IDs")
                return self.send(app.combined(data["runs"],deep=path.endswith("/bibliography")))
            if path == "/api/history/open":
                require(self.headers.get_content_type()=="application/json","Expected JSON")
                data=json.loads(body)
                require(isinstance(data,dict) and set(data)=={"run"},"Expected a single run")
                return self.send(app.select_study(data["run"]))
            if path == "/api/budget":
                require(self.headers.get_content_type() == "application/json", "Expected JSON")
                data = json.loads(body)
                require(isinstance(data,dict) and set(data)=={"previous","limit","confirm"}
                        and data["confirm"]=="change-limit", "Approve budget explicitly")
                with app.lock:
                    if app.state["status"] in ACTIVE:
                        raise Problem(409, "현재 작업이 끝나면 한도를 변경할 수 있습니다.")
                    wiki_cost.update(providers._ledger(), data["limit"], data["previous"])
                    app.state["seq"] += 1
                return self.send(dict(limit=providers.web_limit(),spent=spent(),usage=wiki_cost.summary(providers._ledger())))
            if path == "/api/key":
                require(self.headers.get_content_type()=="application/json","Expected JSON")
                return self.send(app.connect(handle,json.loads(body)))
            if path == "/api/disconnect":
                with app.lock:
                    app.disconnect(handle)
                return self.send(dict(connected=False))
            if path in ("/api/start","/api/fit","/api/admit","/api/collection"):
                form = multipart(self.headers.get("Content-Type", ""), body,collection=path=="/api/collection")
                app.session(handle, form)
                if path=="/api/collection":
                    return self.send(app.start_collection(form))
                if path == "/api/admit":
                    require(set(form) <= {"key","approval","run","report","confirm","pdf","model","effort"}, "Admission field")
                    return self.send(app.admit(form))
                if path == "/api/fit":
                    return self.send(app.fit(form))
                require(not {"run","report","confirm"}.intersection(form), "Unexpected run identifier")
                return self.send(app.start(form))
            if path == "/api/stop":
                return self.send(app.stop())
            if path == "/api/continue":
                require(self.headers.get_content_type() == "application/json", "Expected JSON")
                data = json.loads(body)
                if isinstance(data,dict):
                    app.session(handle, data)
                require(isinstance(data, dict) and set(data)-{"model","effort"} == {"key", "approval", "focus", "run"}, "Continue field")
                return self.send(app.more(data))
            if path=="/api/chat/interrupt":
                require(self.headers.get_content_type()=="application/json","Expected JSON")
                data=json.loads(body)
                require(isinstance(data,dict) and set(data)=={"turn"},"Invalid interrupt")
                return self.send(app.interrupt(handle,data["turn"]))
            if path in ("/api/chat/plan","/api/chat"):
                require(self.headers.get_content_type()=="application/json","Expected JSON")
                data=json.loads(body)
                require(isinstance(data,dict) and set(data)<={"question","approval","model","effort","run","confirm","previous","display","studies","demo","seq","replay","turn","steering"}
                        and {"question","approval","confirm","display"}<=set(data),"Invalid planning request")
                if not app.session(handle,data):
                    raise Problem(401,"현재 탭에 OpenAI 키를 연결하세요.")
                return self.send(app.workspace(data,handle))
            if path == "/api/chat/research":
                require(self.headers.get_content_type()=="application/json","Expected JSON")
                data=json.loads(body)
                require(isinstance(data,dict) and set(data)<={"question","approval","model","effort","run","confirm","paper","previous","display","ticket"}
                        and {"question","approval","run","confirm"}<=set(data),"Invalid supervisor request")
                if not app.session(handle,data):
                    raise Problem(401,"현재 탭에 OpenAI 키를 연결하세요.")
                return self.send(app.supervise(data))
            raise Problem(404, "요청을 찾을 수 없습니다.")
        if path=="/google/callback":
            try:
                ok=app.drive.callback(parse_qs(url.query))
            except (ValueError, OSError, KeyError):
                ok=False
            msg="Drive 연결 완료. 창을 닫고 NEXUS로 돌아가세요." if ok else "연결이 취소되었거나 만료됐습니다. NEXUS에서 다시 시도하세요."
            return self.send(msg.encode(),"text/plain; charset=utf-8")
        if path == "/":
            return self.send(Path(__file__).with_name("wiki_live.html").read_bytes(), "text/html; charset=utf-8")
        if path == "/api/chat/progress":
            if not app.session(handle):
                raise Problem(401,"현재 탭에 연결된 키를 확인하세요.")
            return self.send(dict(progress=app.plan_progress if app.planning else ""))
        if path == "/api/config":
            return self.send(dict(csrf=app.token, spent=spent(), limit=providers.web_limit(), usage=wiki_cost.summary(providers._ledger()), connected=app.session(handle),
                                  models=providers.choices(),defaultModel=providers.agent.MODEL,
                                  claimable=app.session_id=="launch",keySetup=True,
                                  defaultTopic=DEFAULT_TOPIC,
                                  replay=app.timeline.is_file(),
                                  demo="/demo/index.html", sample="/sample.pdf", sampleTitle=SAMPLE_TITLE))
        if path == "/api/state":
            after = int(parse_qs(url.query).get("after", ["-1"])[0])
            state = app.snapshot(after)
            return self.send(b"", code=204) if state is None else self.send(state)
        if path == "/api/history":
            return self.send(app.library())
        if path == "/api/demo":
            return self.send(app.demo_state())
        if path == "/api/replay":
            return self.send(app.replay())
        if re.fullmatch(r"/fit/[a-f0-9]{64}\.json", path):
            for item in app.snapshot()["fits"]:
                if path == item["report"]:
                    return self.send(item, filename="paper-comparison.json")
        if path == "/sample.pdf":
            raw = _download("arxiv.org", "/pdf/" + SAMPLE, _MAX_PDF, online=True)
            require(raw.startswith(b"%PDF-"), "Expected PDF")
            return self.send(raw, "application/pdf", filename="attention-1706.03762.pdf")
        with app.lock:
            folders = (app.demo, app.case, *app.history.values())
        for folder in folders:
            if folder is None:
                continue
            base = f"/{folder.name}/" if folder in (app.demo, app.case) else f"/result/{folder.name}/"
            if path.startswith(base) and re.fullmatch(PAGE, path[len(base):]):
                relative = path[len(base):]
                verify(folder)
                if relative in read(folder / "checksums.json"):
                    return self.send(_local(folder / relative).read_bytes(), "text/plain; charset=utf-8")
            if path in (base + "index.html", base + "study.json"):
                verify(folder)
                html = path.endswith(".html")
                return self.send(current_html(folder, app.local) if html else (folder / "study.json").read_bytes(),
                                 "text/html; charset=utf-8" if html else "application/json")
            if path == f"/download/{folder.name}":
                return self.send(archive_bytes(folder), "application/zip", filename=folder.name + ".zip")
        raise Problem(404, "요청을 찾을 수 없습니다.")


class Server(ThreadingHTTPServer):
    def __init__(self, port, studio):
        self.studio = studio
        super().__init__(("127.0.0.1", port), Handler)
        self.host = f"127.0.0.1:{self.server_port}"
        self._shutdown_watch=threading.Event()
        if hasattr(studio,"watch"):
            threading.Thread(target=self._watch_loop,daemon=True).start()

    def _watch_loop(self):
        while not self._shutdown_watch.is_set():
            self.studio.watch.poll()
            if self._shutdown_watch.wait(6*3600):
                return

    def server_close(self):
        if hasattr(self,"_shutdown_watch"):
            self._shutdown_watch.set()
        super().server_close()

    def handle_error(self, request, client_address):
        pass  # A browser disconnected. Never echo the request or tracebacks.


def serve_desktop():
    import sys
    with Server(0, Studio()) as server:
        def monitor():
            sys.stdin.readline()
            server.studio.stop()
            server.shutdown()
        threading.Thread(target=monitor, daemon=True).start()
        print(f"http://{server.host}/", flush=True)
        server.serve_forever()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--desktop", action="store_true")
    parser.add_argument("--key-file", type=Path, help="One-time key for the first local tab. Never saved.")
    args = parser.parse_args()
    if args.desktop:
        return serve_desktop()
    with Server(args.port, Studio()) as server:
        if args.key_file:
            server.studio.link_tab("launch",providers._credential(args.key_file))
        url = f"http://{server.host}/"
        if not args.no_browser:
            webbrowser.open(url)
        else:
            print(url, flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            server.studio.stop()


if __name__ == "__main__":
    main()
