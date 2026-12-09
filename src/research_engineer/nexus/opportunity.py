"""Versioned intent memory and evidence-gated opportunity discovery."""

import json
import sqlite3
from contextlib import closing
from dataclasses import asdict, dataclass
from pathlib import Path
from uuid import uuid4

from .notebook import Note
from .notebook_agent import NOTEBOOK_PROMPT, run_read_agent


@dataclass(frozen=True)
class Intent:
    id: str
    title: str
    original: str
    topic: str
    blocker: str
    state: str
    origin: str
    shareable: bool = False


@dataclass
class Proposal:
    hypothesis: str
    remaining_constraint: str
    minimal_test: str
    success_criterion: str
    citations: list[str]
    insufficient_evidence: bool


@dataclass
class Critique:
    proceed: bool
    objection: str
    question_to_resolve: str
    citations: list[str]
    insufficient_evidence: bool


def analyze_event(intent: Intent, event: dict) -> str:
    if intent.topic != event["topic"] or intent.state != "dormant":
        return "silent"
    if intent.origin != "explicit":
        return "confirm_intent"
    kinds = {item["kind"] for item in event["evidence"]}
    if "prohibited" in kinds:
        return "blocked"
    if intent.blocker == "public_paired_data" and {"paired", "permission"}.issubset(kinds):
        return "may_remove"
    return "observe"


def develop_opportunity(model, intent: Intent, event: dict, traces: dict | None = None) -> dict:
    if not intent.shareable or analyze_event(intent, event) != "may_remove":
        raise ValueError("이 의도와 근거는 모델 조사 조건을 충족하지 않습니다.")
    evidence = event["evidence"]
    notes = {
        "intent": Note("intent", intent.title, intent.original, tuple(item["id"] for item in evidence), True),
        **{
            item["id"]: Note(item["id"], f"{event['source']} · {item['kind']}", item["text"], ("intent",), True)
            for item in evidence
        },
    }
    traces = {} if traces is None else traces
    discovery_trace = traces.setdefault("discovery", {})
    challenge_trace = traces.setdefault("challenger", {})
    proposal = run_read_agent(
        model, notes, "보류 이유를 해소할 가능성을 검토하고 한국어 최소 검증 계획을 제안해.",
        "intent", Proposal,
        NOTEBOOK_PROMPT + " Read intent and both the paired-data manifest and the usage terms. "
        "Check counter evidence. Propose a small test with a measurable criterion. The sources are synthetic. "
        "Do not claim real licenses, novelty, or executed experiments. Do not propose using company data.",
        trace=discovery_trace,
    )
    required = {"intent"} | {item["id"] for item in evidence if item["kind"] in {"paired", "permission"}}
    if proposal.insufficient_evidence or not required.issubset(proposal.citations):
        raise ValueError("의도, 자료 목록, 이용 조건을 모두 확인한 제안이 필요합니다.")
    counter_ids = {item["id"] for item in evidence if item["kind"] == "counter"}
    critique = run_read_agent(
        model, notes, f"제안된 가설과 검증 계획을 독립적으로 검토해.\n"
        f"가설: {proposal.hypothesis}\n검증: {proposal.minimal_test}\n판정 기준: {proposal.success_criterion}",
        None, Critique,
        NOTEBOOK_PROMPT + " You are the independent challenger. Read all counter-evidence notes "
        "and use them in your critique. Recommend proceeding with the small test only when "
        "the concern is addressed. Missing information is a valid reason to wait.",
        trace=challenge_trace,
    )
    if not counter_ids.issubset(critique.citations):
        raise ValueError("독립 검토가 반대 근거를 확인하지 않았습니다.")
    return {
        "proposal": asdict(proposal), "critique": asdict(critique),
        "traces": traces,
        "recommended": critique.proceed and not critique.insufficient_evidence,
    }


class OpportunityMemory:
    def __init__(self, database: Path):
        self.database = database
        with closing(sqlite3.connect(database)) as db, db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS v5_intents (
                    id TEXT PRIMARY KEY, version INTEGER NOT NULL, data TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS v5_changes (id TEXT PRIMARY KEY, data TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS v5_opportunities (
                    event_id TEXT NOT NULL, intent_id TEXT NOT NULL, intent_version INTEGER NOT NULL,
                    state TEXT NOT NULL, report TEXT, started_at TEXT, attempt TEXT,
                    PRIMARY KEY (event_id, intent_id)
                );
                CREATE TABLE IF NOT EXISTS v5_ledger (
                    sequence INTEGER PRIMARY KEY, action TEXT NOT NULL, detail TEXT NOT NULL,
                    recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
            """)

    @staticmethod
    def _log(db, action: str, **detail) -> None:
        db.execute("INSERT INTO v5_ledger(action, detail) VALUES (?, ?)",
                   (action, json.dumps(detail, ensure_ascii=False)))

    def seed(self, intents: list[dict]) -> None:
        with closing(sqlite3.connect(self.database)) as db, db:
            db.executemany(
                "INSERT INTO v5_intents VALUES (?, 1, ?) ON CONFLICT(id) DO NOTHING",
                [(item["id"], json.dumps(item, ensure_ascii=False)) for item in intents],
            )

    def intents(self) -> list[Intent]:
        with closing(sqlite3.connect(self.database)) as db:
            rows = db.execute("SELECT data FROM v5_intents ORDER BY rowid").fetchall()
        return [Intent(**json.loads(row[0])) for row in rows]

    def save_intent(self, intent: Intent) -> None:
        if not intent.original.strip() or not intent.title.strip():
            raise ValueError("아이디어 제목과 보류 이유를 입력하세요.")
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("""
                INSERT INTO v5_intents VALUES (?, 1, ?)
                ON CONFLICT(id) DO UPDATE SET data=excluded.data, version=version + 1
            """, (intent.id, json.dumps(asdict(intent), ensure_ascii=False)))
            db.execute("""UPDATE v5_opportunities SET state='withdrawn'
                           WHERE intent_id=? AND state IN ('candidate','working','ready','held','accepted')""",
                       (intent.id,))
            self._log(db, "intent_saved", intent_id=intent.id, state=intent.state)

    def receive(self, event: dict) -> list[dict]:
        data = json.dumps(event, ensure_ascii=False, sort_keys=True)
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            previous = db.execute("SELECT data FROM v5_changes WHERE id = ?", (event["id"],)).fetchone()
            if previous:
                if previous[0] != data:
                    raise ValueError("같은 이벤트 ID에 다른 내용이 들어왔습니다.")
                self._log(db, "duplicate", event_id=event["id"])
                return []
            if supersedes := event.get("supersedes"):
                if not db.execute("SELECT 1 FROM v5_changes WHERE id = ?", (supersedes,)).fetchone():
                    raise ValueError("정정할 원본 자료가 아직 접수되지 않았습니다.")
                db.execute(
                    """UPDATE v5_opportunities SET state='withdrawn'
                       WHERE event_id=? AND state IN ('candidate','working','ready','held','accepted')""",
                    (supersedes,),
                )
                self._log(db, "withdrawn_on_correction", event_id=event["id"], supersedes=supersedes)
            db.execute("INSERT INTO v5_changes VALUES (?, ?)", (event["id"], data))
            results = []
            for version, raw in db.execute("SELECT version, data FROM v5_intents").fetchall():
                intent = Intent(**json.loads(raw))
                decision = analyze_event(intent, event)
                self._log(db, decision, event_id=event["id"], intent_id=intent.id,
                          reason=intent.state if decision == "silent" else intent.blocker,
                          evidence_ids=[entry["id"] for entry in event["evidence"]])
                if decision == "may_remove":
                    db.execute("""INSERT INTO v5_opportunities(event_id, intent_id, intent_version, state)
                                  VALUES (?, ?, ?, 'candidate')""",
                               (event["id"], intent.id, version))
                    results.append({"event_id": event["id"], "intent_id": intent.id})
        return results

    def prepare(self, model, event_id: str, intent_id: str) -> bool:
        attempt = str(uuid4())
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("""
                SELECT i.data, e.data FROM v5_opportunities o
                JOIN v5_intents i ON i.id=o.intent_id AND i.version=o.intent_version
                JOIN v5_changes e ON e.id=o.event_id
                WHERE o.event_id=? AND o.intent_id=? AND (o.state='candidate' OR
                  (o.state='working' AND julianday('now') - julianday(o.started_at) > 8.0 / 1440))
            """, (event_id, intent_id)).fetchone()
            if not row:
                return False
            intent = Intent(**json.loads(row[0]))
            if not intent.shareable:
                raise ValueError("이 의도는 로컬에만 저장하도록 설정되어 있습니다.")
            db.execute("""UPDATE v5_opportunities SET state='working', started_at=CURRENT_TIMESTAMP, attempt=?
                          WHERE event_id=? AND intent_id=?""", (attempt, event_id, intent_id))
        traces = {}
        try:
            report = develop_opportunity(model, intent, json.loads(row[1]), traces)
            state = "ready" if report["recommended"] else "challenged"
        except Exception as error:
            report = {"error_type": type(error).__name__, "traces": traces}
            state = "candidate"
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            saved = db.execute("""
                UPDATE v5_opportunities SET state=?, report=?
                WHERE event_id=? AND intent_id=? AND state='working' AND attempt=?
            """, (state, json.dumps(report, ensure_ascii=False), event_id, intent_id, attempt)).rowcount
            if saved:
                self._log(db, "model_review", event_id=event_id, intent_id=intent_id,
                          state=state, report=report)
        return saved == 1 and state != "candidate"

    def review(self, event_id: str, intent_id: str, decision: str, reason: str) -> bool:
        if decision not in {"accepted", "held", "rejected"}:
            raise ValueError("지원하지 않는 검토 결정입니다.")
        with closing(sqlite3.connect(self.database)) as db, db:
            saved = db.execute("""
                UPDATE v5_opportunities SET state=?
                WHERE event_id=? AND intent_id=? AND state IN ('ready', 'challenged')
                  AND (? != 'accepted' OR state='ready')
            """, (decision, event_id, intent_id, decision)).rowcount
            if saved:
                self._log(db, decision, event_id=event_id, intent_id=intent_id, reason=reason)
        return saved == 1

    def opportunities(self) -> list[dict]:
        with closing(sqlite3.connect(self.database)) as db:
            rows = db.execute("""
                SELECT o.event_id, o.intent_id, o.state, o.report, e.data, i.data
                FROM v5_opportunities o JOIN v5_changes e ON e.id=o.event_id
                JOIN v5_intents i ON i.id=o.intent_id ORDER BY o.rowid DESC
            """).fetchall()
        return [
            {"event_id": event, "intent_id": intent, "state": state, "report": json.loads(report) if report else None,
             "event": json.loads(event_data), "intent": json.loads(intent_data)}
            for event, intent, state, report, event_data, intent_data in rows
        ]

    def ledger(self) -> list[dict]:
        with closing(sqlite3.connect(self.database)) as db:
            rows = db.execute("SELECT action, detail, recorded_at FROM v5_ledger ORDER BY sequence DESC").fetchall()
        return [dict(json.loads(detail), action=action, recorded_at=stamp) for action, detail, stamp in rows]
