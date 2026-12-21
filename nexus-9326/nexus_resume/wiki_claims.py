"""Veto unsupported metric claims after all agent passes. Never upgrade a verdict.

The check is scoped to the exact selected text, not a keyword hit anywhere in a paper.
Keep spans, content digests and observations for replay, not the original full text.
"""
from hashlib import sha256
import re
import unicodedata

from .research_protocol import digest, require
from .wiki_read import _units


_METRICS = {
    "quality": ("번역 성능", r"번역\s*(?:성능|품질|점수|정확도)|translation (?:quality|performance|accuracy)|\b(?:bleu|chrf|comet)\b"),
    "parallelism": ("병렬성", r"병렬(?:성|화|적|\s*(?:연산|처리|학습))|순차\s*연산|paralleliz\w*|parallelis\w*|parallel (?:training|computation)|in parallel\b|sequential operations"),
    "training_time": ("학습 시간", r"(?:학습|훈련)\s*(?:시간|속도)|(?:빠른|빠르게|느린)\s*(?:학습|훈련)|train(?:ing|ed)? (?:time|speed|faster|slower)|(?:hours?|days?|seconds?|time|speed) (?:to |per )?(?:train|epoch)|(?:faster|slower) training|(?:초|분|시간)\s*만에\s*학습|wall.clock|s/epoch"),
    "throughput": ("처리량", r"처리량|throughput|(?:tokens?|samples?|examples?)/(?:s\b|sec)"),
    "latency": ("추론 지연", r"추론\s*(?:시간|지연)|latency|inference time"),
    "memory": ("메모리", r"메모리\s*(?:사용|소모|비용|용량)|memory (?:usage|cost|footprint|consumption)"),
    "accuracy": ("정확도", r"(?<!번역 )정확도|(?<!translation )\baccuracy\b"),
}
_NEGATIVE = re.compile(r"검증되지|검증하지|미검증|확인하지 못|측정하지|측정되지|입증하지|직접 보이지 않|"
                       r"not (?:directly )?(?:measur|test|evaluat|verif|establish)|did not (?:measure|evaluate|test)")
_LESS = re.compile(r"줄[이였어인일었]|단축|감소|절감|짧|하락|낮아|낮은|\b(?:less|shorter|reduc\w*|decreas\w*|lower|fell|drop\w*)\b")
_MORE = re.compile(r"늘[어었]|증가|길어|높[아은였]|상승|\b(?:longer|increas\w*|higher|grew|rose)\b")
_VALUE = re.compile(r"(?<![a-z0-9.])(\d+(?:\.\d+)?)\s*(%|퍼센트|bleu|초|시간|분|hours?\b|seconds?\b|minutes?\b|s\b|ms\b|gb\b|mb\b|배|x\b)")
_SCORE = re.compile(r"\bbleu(?: score)?(?: of|가|는|에서|[:=])?\s*(\d+(?:\.\d+)?)")
_UNITS = {"퍼센트":"%", "시간":"h", "hours":"h", "hour":"h", "seconds":"s", "second":"s",
          "초":"s", "minutes":"min", "minute":"min", "분":"min", "배":"x"}
_SIDES = ("source", "target")
_LABELS = {"source":"앞 논문", "target":"뒤 논문"}


def _normal(text):
    return " ".join(unicodedata.normalize("NFKC",text).casefold().split())


def _numbers(text):
    return ({value+" "+_UNITS.get(unit,unit) for value,unit in _VALUE.findall(text)}
            | {value+" bleu" for value in _SCORE.findall(text)})


def _metrics(text):
    return {key for key,(_,pattern) in _METRICS.items() if re.search(pattern,text)}


def _direction(text,metric):
    """Only compare explicit signs for a single quantity in a clause."""
    evidence=set()
    for phrase in re.split(r"[.;。]\s+|[,;]\s*|(?:하며|하고|되고|이고|으며| and | but )\s*",text):
        if _metrics(phrase)!={metric}:
            continue
        if _NEGATIVE.search(phrase) or re.search(
                r"(?:did not|no|not) (?:reduce|shorter|decrease|increase|improve)|단축되지|줄지 않|향상되지",phrase):
            evidence.add("unknown")
            continue
        # Fewer sequential operations and higher training speed imply opposite signs.
        inverse=bool(re.search(r"순차\s*연산|sequential operations|(?:학습|훈련)\s*속도|training speed",phrase))
        if _LESS.search(phrase):
            evidence.add("more" if inverse else "less")
        if _MORE.search(phrase):
            evidence.add("less" if inverse else "more")
        if metric=="training_time":
            if re.search(r"faster|빠른|빨라|빠르게",phrase):
                evidence.add("less")
            if re.search(r"slower|느려",phrase):
                evidence.add("more")
        if metric in ("quality","accuracy","parallelism","throughput"):
            if re.search(r"향상|개선|\b(?:improv\w*|better|gain\w*)\b",phrase):
                evidence.add("more")
            if re.search(r"악화|저하|\b(?:worse|declin\w*)\b",phrase):
                evidence.add("less")
        values=re.search(r"from (\d+(?:\.\d+)?)\s*(?:%|s|seconds?|hours?)? to (\d+(?:\.\d+)?)",phrase)
        if values:
            a,b=map(float,values.groups())
            evidence.add("same" if a==b else "less" if (a>b)!=inverse else "more")
    return sorted(evidence)


def _observe(point,doc):
    page=_units(doc)[str(point["unit"])]
    start,span=point["offset"],point["span"]
    require(sha256(page.encode()).hexdigest()==point["sha256"] and 0<=start<start+span<=len(page),
            "Claim source location changed")
    original=page[start:start+span]
    text=_normal(original)
    metrics=sorted(_metrics(text))
    return dict(page=point["unit"], span_sha256=digest(original), metrics=metrics,
                numbers=sorted(_numbers(text)), directions={k:_direction(text,k) for k in metrics},
                absent=sorted({metric for clause in re.split(r"[.;。]\s+",text)
                               if _NEGATIVE.search(clause) for metric in _metrics(clause)}))


def _evaluate(row,observed,limits):
    points=row["expanded_points"]
    claims={s:_normal(points[s]["claim"]) for s in _SIDES}
    # A boundary statement ("we did not measure X") must not become a positive claim.
    statement=" ".join(t for t in re.split(r"[.;。]\s+",_normal(row["rationale"]+" "+row["review"]))
                       if not _NEGATIVE.search(t))
    named={s:_metrics(claims[s]) for s in _SIDES}
    asserted=_metrics(statement)
    checks=[]
    def add(metric,label,problems):
        checks.append(dict(metric=metric,label=label,state="hold" if problems else "pass",
                           reason=" · ".join(problems) or "선택한 원문에서 해당 지표를 확인했습니다."))
    for metric,(label,_) in _METRICS.items():
        sides=[s for s in _SIDES if metric in named[s]]
        shared=row["kind"]=="supports" and metric in asserted
        if not sides and metric not in asserted:
            continue
        problems=[]
        if shared:
            sides=list(_SIDES)
        if not sides:
            if not any(metric in o["metrics"] for o in observed.values()):
                problems.append("두 근거에서 지표를 찾지 못했습니다.")
            else:
                sides=[s for s in _SIDES if metric in observed[s]["metrics"]]
        for side in sides:
            name=_LABELS[side]
            data=observed[side]
            if row["kind"]=="supports" and any(metric in _metrics(t) and _NEGATIVE.search(t)
                                               for t in limits.get(row[side],())):
                problems.append(name+"의 기존 대조에서 검증되지 않은 항목입니다.")
            if metric not in data["metrics"]:
                problems.append(name+"의 선택 대목에 지표 근거가 없습니다.")
            elif row["kind"]=="supports" and metric in data["absent"]:
                problems.append(name+"에서 검증의 한계를 명시했습니다.")
            else:
                expected=set(_direction(claims[side],metric))
                if shared or (metric in asserted and len(sides)==1):
                    expected.update(_direction(statement,metric))
                expected.discard("unknown")
                seen=set(data.get("directions",{}).get(metric,[]))
                if expected and (seen or metric=="training_time" or row["kind"]=="supports") and (len(expected)>1 or expected!=seen):
                    problems.append(name+"의 증감 방향이 다르거나 불명확합니다.")
        add(metric,label,problems)
    numbers={s:set(observed[s]["numbers"]) for s in _SIDES}
    missing={s:sorted(_numbers(claims[s])-numbers[s]) for s in _SIDES}
    additional=sorted(_numbers(statement)-set.union(*numbers.values()))
    if any(_numbers(t) for t in [*claims.values(),statement]):
        problems=[_LABELS[s]+"에 없는 값 "+", ".join(vals[:3]) for s,vals in missing.items() if vals]
        if additional:
            problems.append("원문 근거에 없는 값 "+", ".join(additional[:3]))
        add("numbers","수치·단위",problems)
    failed=[c["label"]+" · "+c["reason"] for c in checks if c["state"]=="hold"]
    outcome="hold" if failed else "pass" if checks else "unassessed"
    reason=("지표별 대조에서 판단을 유보했습니다. "+" / ".join(failed))[:600] if failed else (
        "선택 대목의 지표와 수치를 대조했습니다. 인과관계나 실험의 재현성을 보증하지 않습니다." if checks else
        "자동 대조 대상 지표가 없어 독립 검토 판정을 유지합니다.")
    return dict(outcome=outcome,reason=reason,checks=checks,
                proof_sha256=digest([row["source"],row["target"],row["kind"],row["rationale"],
                                     row["review"],points,observed,limits]))


def _limits(admissions):
    return {a["report"]["linked_work"]:[_normal(t) for t in a["report"].get("limits",[])]
            for a in admissions}


def check(row,docs,admissions=(),*,recorded=None):
    observed=recorded if docs is None else {
        side:_observe(row["expanded_points"][side], docs[row[side]]) for side in _SIDES}
    require(isinstance(observed,dict) and set(observed)==set(_SIDES),"Missing metric evidence")
    limits=_limits(admissions)
    result=_evaluate(row,observed,{id_:limits[id_] for id_ in (row["source"],row["target"]) if id_ in limits})
    return dict(result,observed=observed)


def audit_prior(study,docs):
    """Replay only former positives against their exact local source spans, without changing history."""
    papers={n["linked_work"]:n for n in study["readings"]}
    checks=[]
    for row in study["relations"]:
        if not row["accepted"]:
            continue
        for side in _SIDES:
            uid=row[side]
            require(docs[uid]["sha256"]==papers[uid]["sha256"],"Different source edition")
        result=check(row,docs,study.get("admissions",[]))
        checks.append(dict(source=row["source"],target=row["target"],kind=row["kind"],
                           pages={s:row["expanded_points"][s]["label"] for s in _SIDES},
                           claim_check=result))
    return dict(study_sha256=digest(study),reviewed=len(checks),
                held=sum(i["claim_check"]["outcome"]=="hold" for i in checks),results=checks)
