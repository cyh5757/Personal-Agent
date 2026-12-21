"""Opt-in, read-only OpenAlex change detection for one research map.

Never send the goal, PDF, a user-supplied URL or a key. Only the server's
verified graph supplies identifiers. A metadata change prompts review, never
an inferred stance, model call, download or write to an existing wiki.
"""
from copy import deepcopy
from datetime import date
import re
from secrets import token_hex
from urllib.parse import urlencode

from . import citations
from .research_protocol import digest, now, read, require, save
from .wiki_network import _Editions
from .wiki_pdf import _local
from .wiki_radar import matches


def _valid(uid):
    return isinstance(uid, str) and citations._work(uid) == uid


def _empty():
    return dict(root="", enabled=False, checked="", error="", baseline=False,
                nodes=[], read=[], status={}, seen=[], items=[], events=[])


def _event(data, action, reason, **info):
    entry = dict(at=now(), action=action, reason=reason, **info)
    data["events"] = (data["events"]+[entry])[-100:]


def _minimal(n):
    return {key: n[key] for key in ("id", "doi", "arxiv_id", "authors", "type", "title") if key in n}


def _correction(title, original):
    """Require both an editorial label and the cited work's full title.

    A classifier cannot confirm which result changed from metadata alone.
    """
    match = re.match(r"^(?:(?:author|publisher)(?:['’]s)?\s+)?(?:correction|erratum|corrigendum|정정문?)"
                     r"(?:\s+(?:to|for|in))?[\s:：–—-]+(.+)$", title, flags=re.I)
    return bool(match and citations._title(original)
                and citations._title(match[1]) == citations._title(original))


def _lookup(root, ids, consent):
    """Two bounded public metadata requests. Check consent at each network boundary."""
    require(_valid(root) and 1 <= len(ids) <= 20 and all(map(_valid, ids)) and root in ids,
            "Expected public work IDs")
    def fetch(**params):
        if not consent():
            raise PermissionError("Watch disabled")
        result = citations._get("/works?" + urlencode(params), online=True).get("results")
        require(isinstance(result, list) and all(isinstance(r, dict) for r in result), "Missing results")
        return result[:params["per_page"]]
    flags = fetch(filter="openalex_id:"+"|".join(ids), per_page=len(ids),
                  select="id,is_retracted,open_access")
    recent = fetch(filter="cites:"+root+",to_publication_date:"+date.today().isoformat(),
                   per_page=15, sort="publication_date:desc",
                   select="id,title,doi,publication_year,abstract_inverted_index,is_retracted,referenced_works")
    return flags, recent


class Watch:
    def __init__(self, desk, lock):
        self.desk, self.lock = desk, lock
        self.path = _local(desk.path.with_name("study-watch.json"))
        self.data = read(self.path) if self.path.is_file() else _empty()
        self.busy = False
        self.generation = 0

    def _save(self, data):
        tmp = _local(self.path.with_name(token_hex(12)+".tmp"))
        save(tmp, data)
        tmp.replace(self.path)
        self.data = data

    def configure(self, study, enabled):
        with self.lock:
            graph = study["graph"]
            root = graph["seed"]
            require(type(enabled) is bool and _valid(root), "Expected a public research map")
            data = deepcopy(self.data)
            if enabled:
                if root != data["root"]:
                    data = _empty()
                by_id = {n["id"]: _minimal(n) for n in graph["nodes"] if _valid(n["id"])}
                require(root in by_id, "Unknown seed")
                data.update(root=root, nodes=[by_id[root], *[n for k,n in by_id.items() if k != root]],
                            read=[r["linked_work"] for r in study.get("readings", [])])
                data["items"] = [i for i in data["items"]
                                 if ((i["kind"] in ("citation","correction") and i["work"] not in by_id)
                                     or (i["kind"]=="open" and i["work"] in by_id and i["work"] not in data["read"])
                                     or (i["kind"]=="retraction" and i["work"] in by_id))]
                _event(data, "enable", "공개 서지 변경 확인 허용", root=root, count=min(20, len(by_id)))
            else:
                require(root == data["root"], "Open the monitored study first")
                _event(data, "disable", "조회 중단", root=root)
            data.update(enabled=enabled, error="")
            self._save(data)
            # Outstanding requests cannot publish after opt-out or a map switch.
            self.generation += 1
            self.busy = False
            return self.snapshot(root)

    def snapshot(self, root):
        with self.lock:
            data = self.data if root == self.data["root"] else _empty()
            view = {k: deepcopy(data[k]) for k in ("root","enabled","checked","error","baseline","items")}
            excluded = self.desk.excluded(root) if _valid(root) else []
            view["items"] = [i for i in view["items"] if i["kind"]=="retraction" or i["work"] not in excluded]
            view.update(busy=self.busy and data["enabled"], events=deepcopy(data["events"][-15:]),
                        active=self.data["root"] if self.data["enabled"] else "")
            return view

    def respond(self, root, item_id, decision):
        with self.lock:
            data = deepcopy(self.data)
            require(root == data["root"] and decision in ("reject","resolve"), "Unknown action")
            item = next((i for i in data["items"] if i["id"] == item_id), None)
            require(item is not None, "No pending proposal")
            if item["kind"] in ("citation", "correction"):
                self.desk.update(decision, root=root, work=item["work"], title=item["title"])
            _event(data, decision, "검토 거절" if decision=="reject" else "검토 완료",
                   id=item_id, work=item["work"], kind=item["kind"])
            data["items"].remove(item)
            self._save(data)
            return self.snapshot(root)

    def poll(self):
        return self._poll(_lookup)

    def _poll(self, fetch):
        with self.lock:
            root, generation = self.data["root"], self.generation
            if self.data["enabled"] is not True or self.busy:
                return self.snapshot(root)
            ids = [n["id"] for n in self.data["nodes"][:20]]
            self.busy = True
        def allowed():
            with self.lock:
                return generation == self.generation and self.data["enabled"] is True
        try:
            flags, recent = fetch(root, ids, allowed)
            with self.lock:
                if allowed():
                    data = deepcopy(self.data)
                    self._apply(data, flags, recent)
                    self._save(data)
        except (ValueError, OSError, TypeError, KeyError, AttributeError):
            with self.lock:
                if allowed():
                    data = deepcopy(self.data)
                    data["error"] = "공개 색인 조회 실패 · 마지막 정상 비교 기준을 유지합니다."
                    _event(data, "error", data["error"])
                    self._save(data)
        finally:
            with self.lock:
                if allowed():
                    self.busy = False
        return self.snapshot(root)

    def _apply(self, data, flags, recent):
        root, at = data["root"], now()
        current = {n["id"]: n for n in data["nodes"]}
        blocked = self.desk.excluded(root)
        goal, direct = self.desk.data["goal"], self.desk.data["direct"]
        added = 0

        def alert(n, kind, reason, proof):
            nonlocal added
            uid = n["id"]
            item = dict(work=uid, title=n["title"], url=citations._WEB+uid, kind=kind,
                        state="review", at=at, reason=reason, proof=proof,
                        id=digest([root, uid, kind, at])[:24])
            data["items"].insert(0, item)
            _event(data, "review", reason, work=uid, kind=kind, id=item["id"], proof=proof)
            added += 1

        checked = set()
        for row in flags:
            uid = citations._work(row.get("id"))
            if uid not in current or uid in checked:
                continue
            checked.add(uid)
            old = data["status"].get(uid, {})
            oa = (row.get("open_access") or {}).get("is_oa")
            retired = row.get("is_retracted")
            require(type(oa) is bool and type(retired) is bool, "Missing status")
            data["status"][uid] = dict(open=oa, retraction=retired)
            data["items"] = [i for i in data["items"] if i["work"] != uid
                             or (i["kind"]=="retraction" and retired)
                             or (i["kind"]=="open" and oa and not retired and uid not in data["read"])]
            if retired:
                if not old.get("retraction"):
                    alert(current[uid], "retraction", "철회 표시가 확인됐습니다. 기존 근거를 다시 검토하세요.",
                          dict(field="is_retracted", before=old.get("retraction"), after=True))
            elif old.get("open") is False and oa and uid not in data["read"] and uid not in blocked:
                alert(current[uid], "open", "공개 접근으로 변경됐습니다. 원문 확보 가능성을 확인하세요.",
                      dict(field="open_access.is_oa", before=False, after=True))
        require(root in checked, "Seed unavailable")
        seen = {n["id"] for n in data["seen"]} | set(current)
        editions = _Editions()
        for n in [*data["nodes"], *data["seen"]]:
            editions.add(n)
        decisions = []
        for row in recent:
            n = citations._node(row)
            if not n or root not in citations._links(row,"referenced_works"):
                continue
            uid = n["id"]
            if uid in seen or not editions.add(n):
                continue
            seen.add(uid)
            data["seen"].append(_minimal(n))
            if not data["baseline"]:
                continue
            proof = dict(field="referenced_works", contains=root)
            if uid in blocked:
                decisions.append([uid,"거절 또는 완료"])
            elif _correction(n["title"], current[root]["title"]):
                alert(n, "correction", "기준 논문 제목과 인용이 일치하는 정정 공지 후보입니다. 수정 범위는 원문 확인이 필요합니다.",
                      dict(proof, matched_title=current[root]["title"]))
            elif goal and not matches(goal, n["title"]+" "+n["abstract"]):
                decisions.append([uid,"관심 주제 불일치"])
            elif direct and goal and not matches(goal, n["title"]):
                decisions.append([uid,"직접 관련 선호 · 제목에서 관심 주제 미확인"])
            else:
                alert(n, "citation", "기준 논문을 인용한 새 서지입니다. 원문과 논증은 검토 전입니다.", proof)
        data["seen"] = data["seen"][-2000:]
        _event(data, "poll" if data["baseline"] else "baseline",
               f"변화 {added}건 검토 제안" if added else "새 제안 없음",
               tool="OpenAlex", target=root, checked=len(checked), sampled=len(recent),
               receipt=digest([flags, recent]), goal=goal, direct=direct, held=decisions)
        data.update(checked=at, baseline=True, error="")


def replay():
    """Synthetic changes enter through the same guard and never access a provider."""
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from threading import RLock
    from .wiki_radar import Desk
    study = dict(graph=dict(seed="W1", nodes=[dict(id="W1",title="기준 논문"),
                                               dict(id="W2",title="공개 대기 문헌")]))
    def status(uid, oa=False, retired=False):
        return dict(id=uid, open_access=dict(is_oa=oa), is_retracted=retired)
    citing = [dict(id="W3",title="Translation quality",referenced_works=["W1"]),
              dict(id="W4",title="Inference latency",referenced_works=["W1"])]
    feed = ([status("W1",True),status("W2", True)],citing)
    samples = iter([
            ([status("W1", True),status("W2")], []), feed, feed,
            ([status("W1", True, True),status("W2",True)],
             [*citing,dict(id="W5",title="Correction to: 기준 논문",referenced_works=["W1"])])])
    with TemporaryDirectory() as folder:
        desk = Desk(Path(folder))
        desk.update("profile", goal="번역 품질", direct=False)
        watch = Watch(desk,RLock())
        watch.configure(study, True)
        def tick():
            return watch._poll(lambda *_: next(samples))
        first, second = tick(), tick()
        assert not first["items"] and {i["work"] for i in second["items"]} == {"W2","W3"}
        for i in second["items"]:
            watch.respond("W1", i["id"], "reject" if i["work"]=="W3" else "resolve")
        repeated = tick()
        assert not repeated["items"] and desk.excluded("W1")==["W3"]
        final = tick()
        assert {i["kind"] for i in final["items"]}=={"retraction", "correction"}
        return dict(source="합성 공개 색인 변경 재생 · 외부 호출 없음", first=first, second=second,
                    repeated=repeated, final=final)


if __name__ == "__main__":
    import json
    print(json.dumps(replay(), ensure_ascii=False, indent=2))
