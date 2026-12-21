"""Local attention policy over verified reports. No provider or network access."""
from copy import deepcopy
from secrets import token_hex
import re
import unicodedata

from .research_protocol import digest, now, public_text, read, require, save
from .wiki_pdf import _local


def normalized(value):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", value).casefold())


# A bounded local vocabulary. Do not infer evidence for speed from parallelism,
# or evidence for training from the speed of generation. Unrecognised qualifiers
# (model, language, threshold, negation...) require the user's original wording.
_METRICS = {
    "학습 병렬성": r"(?:학습|훈련)(?:과정|단계|시)?(?:의|에서의|중)?병렬(?:처리|화)?(?:가능성|효율성?|정도|성)?|"
                 r"(?:병렬처리|병렬화|병렬)(?:기반)?(?:학습|훈련)|trainingparallel(?:ism|ization|isability)|paralleltraining",
    "학습 시간": r"(?:학습|훈련)(?:소요|에걸리는|에드는)?시간|(?:훈련|학습)(?:의)?속도|training(?:time|speed|duration)",
    "번역 성능": r"(?:기계|자동)?번역(?:의|결과의)?(?:성능|품질|정확도|점수)|(?:machine)?translation(?:quality|performance|accuracy|score)",
    "추론 지연": r"(?:추론|디코딩)(?:응답|소요)?(?:지연시간|지연|시간)|(?:inference|decoding)latency",
    "메모리 사용량": r"(?:메모리|램)(?:사용량|소비량|소모량|점유율)|memory(?:use|usage|footprint|consumption)",
    "해석 가능성": r"(?:해석|설명)(?:가능성|력)|interpretability|explainability",
}


def _metric(goal):
    text = normalized(goal)
    return next((key for key, pattern in _METRICS.items() if re.fullmatch(pattern, text)), None)


def focus_key(goal):
    return _metric(goal) or normalized(goal)


def matches(goal, text):
    """Map only complete supported goals. This is a relevance hint, not a verdict."""
    phrase, body = normalized(goal), normalized(text)
    if not phrase:
        return False
    if phrase in body:
        return True
    metric = _metric(goal)
    if metric and re.search(_METRICS[metric], body):
        return True
    if metric == "번역 성능":
        return bool(re.search(r"\b(?:sacrebleu|bleu|chrf|comet)\b",
                              text, re.I | re.ASCII)) and bool(re.search(r"번역|translat|wmt", body))
    return False


def evaluate(report, goal="", direct=False):
    """Prioritize an explicit focus phrase, never infer a scientific verdict from a hit."""
    highlights = [s["claim"] for s in report["sources"] if s.get("id")==report["linked_work"] and s.get("claim")]
    limits = [*report["limits"], report.get("challenge","")]
    def hit(rows):
        return next((s for s in rows if matches(goal,s)), "")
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
        version = digest([dict(profile,goal=normalized(focus_key(profile["goal"]))),report["pdf_sha256"],report.get("study_sha256"),state,reason])
        prior = self.data["last"].get(key,{})
        changed = version != prior.get("version")
        item = dict(root=root,work=report["linked_work"],title=report["title"],pdf=report["pdf_sha256"],
                    state=state,reason=reason,metric=_metric(profile["goal"]) or "",**profile)
        if changed and record:
            data = deepcopy(self.data)
            data["last"][key] = dict(version=version,state=state)
            event = dict(at=now(),action="assess",previous=prior.get("state"),**item)
            data["events"]=(data["events"]+[event])[-500:]
            self.commit(data)
        return dict(changed=changed,notify=changed and state=="review",**item)
