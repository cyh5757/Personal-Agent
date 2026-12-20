"""Local attention policy over verified reports. No provider or network access."""
from copy import deepcopy
from secrets import token_hex
import re
import unicodedata

from .research_protocol import digest, now, public_text, read, require, save
from .wiki_pdf import _local


def normalized(value):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", value).casefold())


def evaluate(report, goal="", direct=False):
    """Prioritize an explicit focus phrase, never infer a scientific verdict from a hit."""
    highlights = [s["claim"] for s in report["sources"] if s.get("id")==report["linked_work"] and s.get("claim")]
    limits = [*report["limits"], report.get("challenge","")]
    def hit(rows):
        return next((s for s in rows if goal and normalized(goal) in normalized(s)), "")
    caution = hit(limits)
    evidence = hit(highlights + report["uses"])
    if report["verdict"] not in ("direct","partial") or not highlights:
        return "hold", "대조할 첨부 원문 근거가 충분하지 않습니다."
    if direct and report["verdict"] != "direct":
        return "hold", "직접 근거만 보기로 설정했습니다. 이 논문은 부분 관련입니다."
    if caution:
        return "hold", "적용 한계에 해당합니다. " + caution
    if goal and not evidence:
        return "hold", "첨부 논문의 주장과 활용 제안에서 관심 문구를 확인하지 못했습니다."
    return "review", evidence or report["reason"]


def impact(prior, study):
    """Only show changed, independently accepted decisions. Unverified pairs cannot add a claim."""
    def accepted(s):
        return {(r["source"],r["target"]):r for r in s["relations"] if r["accepted"]}
    before, after = accepted(prior), accepted(study)
    changes = []
    for a,b in sorted(before.keys() | after.keys()):
        old = before.get((a,b),{}).get("kind")
        new = after.get((a,b),{}).get("kind")
        if old != new:
            changes.append(dict(source=a,target=b,previous=old,current=new))
    return changes


class Desk:
    """Studio serializes writes. Keys, source PDFs and conversations are never stored here."""
    def __init__(self, local):
        self.path = _local(local / "study-priorities.json")
        self.data = read(self.path) if self.path.is_file() else dict(
            goal="",direct=False,decisions={},events=[],completed={},last={})

    def commit(self, data):
        tmp = _local(self.path.with_name(token_hex(12)+".tmp"))
        save(tmp,data)
        tmp.replace(self.path)
        self.data = data

    def update(self, action, **fields):
        data = deepcopy(self.data)
        if action == "profile":
            goal,direct = fields["goal"],fields["direct"]
            require(isinstance(goal,str) and type(direct) is bool,"Invalid goal")
            goal = public_text(goal.strip(),limit=90) if goal.strip() else ""
            if (normalized(goal),direct)==(normalized(data["goal"]),data["direct"]):
                return
            data.update(goal=goal,direct=direct)
            fields = dict(goal=goal,direct=direct)
        elif action in ("reject","resolve","reopen"):
            key = fields["root"]+"/"+fields["work"]
            if action=="reopen":
                data["decisions"].pop(key,None)
            else:
                data["decisions"][key]=action
            data["last"].pop(key,None)
        elif action=="complete":
            data["completed"][fields["fingerprint"]]=fields["run"]
        data["events"] = (data["events"]+[dict(at=now(),action=action,**fields)])[-500:]
        self.commit(data)

    def excluded(self,root):
        return [key.split("/")[1] for key in self.data["decisions"] if key.startswith(root+"/")]

    def assess(self,root,report,*,record=True):
        key = root+"/"+report["linked_work"]
        profile = {k:self.data[k] for k in ("goal","direct")}
        state = self.data["decisions"].get(key)
        if state:
            reason = "사용자가 편입을 거절했습니다." if state=="reject" else "사용자가 검토를 마쳤습니다."
        else:
            state,reason = evaluate(report,**profile)
        version = digest([dict(profile,goal=normalized(profile["goal"])),report["pdf_sha256"],report.get("study_sha256"),state,reason])
        prior = self.data["last"].get(key,{})
        changed = version != prior.get("version")
        item = dict(root=root,work=report["linked_work"],title=report["title"],pdf=report["pdf_sha256"],
                    state=state,reason=reason,**profile)
        if changed and record:
            data = deepcopy(self.data)
            data["last"][key] = dict(version=version,state=state)
            event = dict(at=now(),action="assess",previous=prior.get("state"),**item)
            data["events"]=(data["events"]+[event])[-500:]
            self.commit(data)
        return dict(changed=changed,notify=changed and state=="review",**item)
