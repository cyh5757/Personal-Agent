"""Process research events and keep the resulting investigation in a local inbox."""

import json
import sqlite3
from contextlib import closing
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID

from ..events import AgentEvent, EventType
from .competition import prepare_report
from .notebook import ResearchProfile, notes_from_history
from .repository import NexusRepository
from .schema import load_event


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class ResearchInbox:
    def __init__(self, database: Path):
        self.database = database
        self.repository = NexusRepository(database)
        with closing(sqlite3.connect(database)) as db, db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS inbox_investigations (
                    gap_id TEXT PRIMARY KEY,
                    project_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    briefing_json TEXT NOT NULL,
                    reviewed_at TEXT
                );
                CREATE TABLE IF NOT EXISTS inbox_activity (
                    sequence INTEGER PRIMARY KEY,
                    project_id TEXT NOT NULL,
                    recorded_at TEXT NOT NULL,
                    entry_json TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS inbox_activity_project
                    ON inbox_activity(project_id, sequence);
            """)

    def bootstrap(self, fixture: Path) -> tuple[UUID, list[AgentEvent]]:
        events = [load_event(item) for item in json.loads(fixture.read_text(encoding="utf-8"))]
        project_id = events[0].project_id
        for event in events[:2]:
            self.repository.apply(event)
        return project_id, events

    def receive(self, event: AgentEvent, *, focus_mode: bool = False, model=None) -> dict:
        project = str(event.project_id)
        entry = {
            "event_id": str(event.event_id), "event_type": event.event_type,
            "source": event.source, "input": event.payload, "focus_mode": focus_mode,
        }

        def record(db: sqlite3.Connection, assessment: dict) -> None:
            decision = assessment["decision"]
            action = "prepare" if decision == "notify" and focus_mode else decision
            entry.update(action=action, assessment=assessment)
            if closed := assessment.get("closed_gap"):
                db.execute(
                    """UPDATE inbox_investigations SET status = ?, reviewed_at = ?
                       WHERE gap_id = ? AND status IN ('pending', 'approved')""",
                    (closed["status"], _now(), closed["id"]),
                )
            self._log(db, project, entry)
            if decision == "notify":
                draft = self._draft(self._snapshot(db, project), action)
                db.execute(
                    "INSERT INTO inbox_investigations VALUES (?, ?, 'pending', ?, NULL)",
                    (assessment["gap_id"], project, json.dumps(draft, ensure_ascii=False)),
                )

        assessment = self.repository.apply(event, record=record)
        if assessment["decision"] == "notify" and model is not None:
            self.enrich(event.project_id, assessment["gap_id"], model)
        return entry

    @staticmethod
    def _draft(snapshot: dict, action: str) -> dict:
        gap, measurement, target = snapshot["gap"], snapshot["measurement"], snapshot["target"]
        return {
            "kind": "rule",
            "action": action,
            "target_ms": target["latency_ms"], "observed_ms": measurement["latency_ms"],
            "excess_ms": gap["excess_ms"], "evidence_ids": gap["evidence_ids"],
            "experiment_id": measurement["experiment_id"],
            "next_step": "같은 모델·데이터·장비에서 측정을 반복하고, 대기 시간과 처리 시간을 분리해 p95를 비교합니다.",
        }

    def enrich(self, project_id: UUID, gap_id: str, model) -> bool:
        snapshot, investigation = self.current(project_id)
        if (not snapshot["gap"] or snapshot["gap"]["id"] != gap_id or not investigation
                or investigation["status"] != "pending"):
            return False
        draft = investigation["brief"]
        history = self.repository.history(project_id)
        version = snapshot["version"]
        notes = notes_from_history([record for record in history if record["snapshot"]["version"] <= version])
        try:
            answer, trace = prepare_report(model, draft, notes)
        except Exception as error:
            with closing(sqlite3.connect(self.database)) as db, db:
                self._log(db, str(project_id), {
                    "action": "briefing_failed", "event_id": gap_id, "error_type": type(error).__name__,
                })
            return False
        enriched = dict(draft, kind="deepagents", report=asdict(answer), trace=trace)
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            active = self._snapshot(db, str(project_id))["gap"]
            if not active or active["id"] != gap_id:
                return False
            result = db.execute(
                """UPDATE inbox_investigations SET briefing_json = ?
                   WHERE gap_id = ? AND status = 'pending'
                   AND json_extract(briefing_json, '$.kind') = 'rule'""",
                (json.dumps(enriched, ensure_ascii=False), gap_id),
            )
            if not result.rowcount:
                return False
            self._log(db, str(project_id), {
                "action": "deepagents_briefing", "event_id": gap_id,
                "evidence_ids": draft["evidence_ids"], "trace": trace, "report": asdict(answer),
            })
        return True

    def review(self, project_id: UUID, gap_id: str, *, approve: bool) -> None:
        project = str(project_id)
        status = "approved" if approve else "rejected"
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            active = self._snapshot(db, project)["gap"]
            if not active or active["id"] != gap_id:
                raise ValueError("측정값 또는 목표가 바뀌어 이 조사를 확정할 수 없습니다.")
            result = db.execute(
                """UPDATE inbox_investigations SET status = ?, reviewed_at = ?
                   WHERE gap_id = ? AND project_id = ? AND status = 'pending'""",
                (status, _now(), gap_id, project),
            )
            if not result.rowcount:
                raise ValueError("이미 검토한 조사입니다.")
            self._log(db, project, {"action": status, "event_id": gap_id})

    @staticmethod
    def _snapshot(db: sqlite3.Connection, project: str) -> dict:
        row = db.execute(
            "SELECT snapshot_json FROM nexus_ledger WHERE project_id = ? ORDER BY sequence DESC LIMIT 1",
            (project,),
        ).fetchone()
        return json.loads(row[0]) if row else {}

    @staticmethod
    def _log(db: sqlite3.Connection, project: str, entry: dict) -> None:
        db.execute(
            "INSERT INTO inbox_activity(project_id, recorded_at, entry_json) VALUES (?, ?, ?)",
            (project, _now(), json.dumps(entry, ensure_ascii=False)),
        )

    def current(self, project_id: UUID) -> tuple[dict, dict | None]:
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("BEGIN")
            snapshot = self._snapshot(db, str(project_id))
            gap = snapshot.get("gap")
            if not gap:
                return snapshot, None
            row = db.execute(
                "SELECT status, briefing_json FROM inbox_investigations WHERE gap_id = ?", (gap["id"],),
            ).fetchone()
        return snapshot, {"status": row[0], "brief": json.loads(row[1])} if row else None

    def activity(self, project_id: UUID) -> list[dict]:
        with closing(sqlite3.connect(self.database)) as db:
            rows = db.execute(
                """SELECT recorded_at, entry_json FROM inbox_activity
                   WHERE project_id = ? ORDER BY sequence DESC""",
                (str(project_id),),
            ).fetchall()
        return [dict(json.loads(entry), recorded_at=timestamp) for timestamp, entry in rows]

    def apply_profile(self, project_id: UUID, profile: ResearchProfile, model=None) -> None:
        snapshot, _ = self.current(project_id)
        target = snapshot["target"]
        if target["latency_ms"] != profile.target_ms:
            self.receive(AgentEvent(
                EventType.LATENCY_TARGET_SET, "사용자가 설정한 목표", project_id,
                payload={"latency_ms": profile.target_ms, "conditions": target["conditions"]},
            ), focus_mode=profile.focus_mode, model=model)
