import json
import sqlite3
from contextlib import closing
from dataclasses import asdict
from pathlib import Path

from .agents import MasterAgent, ResearchContext, Verifier
from .events import EventType
from .policy import Outcome, Policy


class ResearchWorkflow:
    def __init__(self, database: Path, master: MasterAgent, verifier: Verifier, policy: Policy):
        self.database = database
        self.master = master
        self.verifier = verifier
        self.policy = policy
        with closing(sqlite3.connect(database)) as db, db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS decisions (
                    id INTEGER PRIMARY KEY,
                    event_id TEXT NOT NULL UNIQUE,
                    paper_key TEXT NOT NULL,
                    event_json TEXT NOT NULL,
                    decision_json TEXT NOT NULL,
                    approval TEXT CHECK (approval IN ('pending', 'approved', 'rejected'))
                );
                CREATE INDEX IF NOT EXISTS decisions_paper ON decisions(paper_key);
            """)

    def process(self, context: ResearchContext) -> dict:
        event = context.event
        paper_id = event.payload.get("paper_id")
        if event.event_type != EventType.PAPER_PUBLISHED or event.project_id is None:
            raise ValueError("Expected a paper publication linked to a project")
        if not isinstance(paper_id, str) or not paper_id.strip():
            raise ValueError("A stable paper_id is required")

        paper_key = json.dumps([str(event.project_id), paper_id.strip()])
        event_id = str(event.event_id)
        with closing(sqlite3.connect(self.database)) as db:
            existing = self._find_event(db, event_id)
            if existing:
                return existing
            previous = db.execute(
                "SELECT 1 FROM decisions WHERE paper_key = ?", (paper_key,),
            ).fetchone()

        candidate = None if previous else self._analyze(context)

        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            existing = self._find_event(db, event_id)
            if existing:
                return existing

            duplicate = db.execute(
                "SELECT 1 FROM decisions WHERE paper_key = ?", (paper_key,),
            ).fetchone()
            result = (
                {"outcome": Outcome.SILENT, "reason": "duplicate_paper"}
                if duplicate else candidate
            )
            approval = "pending" if result["outcome"] == Outcome.APPROVAL else None
            decision_json = json.dumps(result)
            cursor = db.execute(
                """INSERT INTO decisions(event_id, paper_key, event_json, decision_json, approval)
                   VALUES (?, ?, ?, ?, ?)""",
                (event_id, paper_key, json.dumps(asdict(event), default=str),
                 decision_json, approval),
            )
            return dict(json.loads(decision_json), id=cursor.lastrowid, approval=approval)

    @staticmethod
    def _find_event(db: sqlite3.Connection, event_id: str) -> dict | None:
        row = db.execute(
            "SELECT id, decision_json, approval FROM decisions WHERE event_id = ?", (event_id,),
        ).fetchone()
        if row is None:
            return None
        decision_id, data, approval = row
        return dict(json.loads(data), id=decision_id, approval=approval)

    def _analyze(self, context: ResearchContext) -> dict:
        proposal = self.master.propose(context)
        verification = self.verifier.verify(context, proposal)
        decision = self.policy.evaluate(
            proposal.signals, requires_approval=True, prohibited=not verification.passed,
        )
        return {
            "outcome": decision.outcome,
            "score": decision.score,
            "proposal": asdict(proposal),
            "verification": asdict(verification),
        }

    def review(self, decision_id: int, *, approve: bool) -> str:
        status = "approved" if approve else "rejected"
        with closing(sqlite3.connect(self.database)) as db, db:
            updated = db.execute(
                "UPDATE decisions SET approval = ? WHERE id = ? AND approval = 'pending'",
                (status, decision_id),
            )
            if updated.rowcount != 1:
                raise ValueError("Decision has no pending approval")
        return status

    def history(self, *, limit: int = 10) -> list[dict]:
        if not 1 <= limit <= 100:
            raise ValueError("History limit must be between 1 and 100")
        with closing(sqlite3.connect(self.database)) as db:
            rows = db.execute(
                """SELECT id, event_id, event_json, decision_json, approval
                   FROM decisions ORDER BY id DESC LIMIT ?""",
                (limit,),
            ).fetchall()
        return [
            dict(json.loads(decision), id=decision_id, event_id=event_id,
                 event=json.loads(event), approval=approval)
            for decision_id, event_id, event, decision, approval in rows
        ]
