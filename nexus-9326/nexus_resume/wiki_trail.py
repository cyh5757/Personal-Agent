"""Per-action receipts. Never persist a credential, raw question, file path or source body."""
from __future__ import annotations
import json
import secrets
from collections import deque
from .research_protocol import digest, now
from .wiki_pdf import _local


class Trail:
    def __init__(self, local):
        self.path = _local(local / "research-events.jsonl")
        self.job = None
        self.failed = False
        self.rows = deque(maxlen=1500)
        if self.path.is_file():
            with self.path.open(encoding="utf8", errors="replace") as log:
                for line in deque(log, maxlen=1500):
                    try:
                        row = json.loads(line)
                        if isinstance(row, dict) and isinstance(row.get("job"), str):
                            self.rows.append(row)
                    except ValueError:
                        continue

    def add(self, action, *, job=None, **data):
        row = dict(at=now(), job=job or self.job or secrets.token_hex(8), action=action, **data)
        try:
            with _local(self.path).open("a", encoding="utf8") as out:
                out.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
            self.rows.append(row)
        except OSError:
            self.failed = True  # Do not convert an already verified publication into a retry.
        return row["job"]

    def approved(self, purpose, grant, parent=None, fingerprint=None, *, chat=False):
        job = secrets.token_hex(8)
        if not chat:
            self.job = job
        return self.add("scope_checked",job=job,purpose=purpose,parent=parent,
                        model=grant.model,limit_usd=grant.limit,input_sha256=fingerprint)

    def publication(self, dest, study, parent, prior, collecting=False):
        if not self.job:
            return
        before = {r["linked_work"] for r in prior.get("readings", [])}
        def calls(record):
            focus = (record.get("focus") or {}).get("agent") or {}
            for route, rows in (("master",record.get("calls",[])), ("selection",focus.get("calls",[]))):
                for row in rows:
                    yield route,row
        old = {r["id"] for _,r in calls(prior) if r.get("id")}
        for route,call in sorted(calls(study), key=lambda pair:pair[1].get("at") or ""):
            if call.get("id") not in old:
                if call.get("id"):
                    old.add(call["id"])
                self.add("agent_tool",tool=call.get("tool"),role=call.get("role"),stage=route,
                         result=call.get("receipt"),called=call.get("at"),ok=call.get("ok"))
        for row in study.get("readings", []):
            if row["linked_work"] not in before:
                points = row.get("points") or []
                self.add("verified_read",work=row["linked_work"],tool="verify_reader",
                         result=digest(row),anchors=[str(p.get("label") or p.get("page") or p.get("location") or "")[:60] for p in points[:6]])
        new = {r["linked_work"] for r in study.get("readings", [])} - before
        old_checks = {(r["source"], r["target"]):r.get("support_check") for r in prior.get("relations", [])}
        for r in study.get("relations", []):
            audit = r.get("support_check")
            if r["source"] in new or r["target"] in new or audit!=old_checks.get((r["source"],r["target"])):
                check = audit or r.get("claim_check") or {}
                self.add("comparison",source=r["source"],target=r["target"],result=digest(r),
                         accepted=r.get("accepted"),kind=r.get("kind"),guard=check.get("outcome"),
                         reason=str(check.get("reason") or "")[:180])
        self.add("published",run=dest.name,parent=parent.name if parent else None,
                 study=digest(study),previous=digest(prior) if prior else None,
                 papers=len(study["graph"]["nodes"]),new_readings=len(new))
        if not collecting:
            self.job = None

    def finish(self, decision, **fields):
        if self.job:
            self.add(decision,**fields)
            self.job = None

    def report(self):
        return dict(version=15,storage_error=self.failed,events=list(self.rows))
