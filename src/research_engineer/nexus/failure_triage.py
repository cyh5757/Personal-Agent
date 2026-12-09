"""Evidence-first investigation of an experiment completion event."""

import json
import sqlite3
from contextlib import closing
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal
from uuid import uuid4

from .notebook import Note
from .notebook_agent import NOTEBOOK_PROMPT, run_read_agent


ROLES = {"baseline": "이전 기준 평가", "control": "이전 모델 대조 평가", "candidate": "새 후보 평가"}
REQUIRED = {"baseline", "control", "candidate", "history", "protocol"}


@dataclass
class Investigation:
    attribution: Literal["evaluation", "model", "undetermined"]
    finding: str
    alternative: str
    next_check: str
    acceptance_criterion: str
    gpu_minutes: int
    citations: list[str]
    insufficient_evidence: bool


def compare_runs(case: dict) -> list[dict]:
    return [
        {
            "실험": label, "체크포인트": case[key]["checkpoint"], "평가 버전": case[key]["evaluator"],
            "일반 포장": f"{case[key]['hits'][0]}/100",
            "글로시 포장": f"{case[key]['hits'][1]}/80",
        }
        for key, label in ROLES.items()
    ]


def dossier(project: dict, case: dict) -> dict[str, Note]:
    notes = {
        key: Note(
            key, label,
            f"코호트: {project['cohort']}\n"
            f"체크포인트: {case[key]['checkpoint']}; 평가: {case[key]['evaluator']}\n"
            f"검출 성공: 일반 포장 {case[key]['hits'][0]}/100, "
            f"글로시 포장 {case[key]['hits'][1]}/80.",
            tuple(other for other in REQUIRED if other != key), True,
        )
        for key, label in ROLES.items()
    }
    notes["protocol"] = Note("protocol", "평가·모델 변경 기록",
                             case["protocol_change"] + "\n" + case["model_change"],
                             ("baseline", "control", "candidate", "history"), True)
    notes["history"] = Note("history", "내 실험 노트 · REF-07", case["history"],
                            ("control", "protocol"), True)
    return notes


def investigate(model, project: dict, case: dict, budget: int, trace: dict) -> Investigation:
    prompt = (
        NOTEBOOK_PROMPT
        + " You are investigating a new experiment, not writing a general explanation. "
        "The baseline-to-control comparison holds model checkpoint constant. The "
        "control-to-candidate comparison holds the evaluator constant. Read the "
        "five dossier notes (baseline, control, candidate, history, protocol) and "
        "cite all five. Use the numbers on the target slice to prioritize evaluation, "
        "model, or undetermined attribution. Treat attribution as a hypothesis, not proof. "
        "Mention a plausible competing explanation and prepare one discriminating next "
        "check with a measurable acceptance criterion in Korean. The GPU minute budget "
        "is a hard limit. Prefer zero-GPU checks when diagnostic. Never execute a check."
    )
    result = run_read_agent(
        model, dossier(project, case),
        f"{case['event']} 목표: {project['goal']} 대상 슬라이스: {project['target_slice']}. "
        f"조사 예산: GPU {budget}분. 배포는 사용자가 검토할 때까지 보류.",
        "candidate", Investigation, prompt, trace=trace,
    )
    if not REQUIRED.issubset(result.citations):
        raise ValueError("원인 후보를 검토하는 데 필요한 다섯 가지 근거를 확인하지 못했습니다.")
    if not 0 <= result.gpu_minutes <= budget:
        raise ValueError("제안한 조사 작업이 GPU 예산을 초과합니다.")
    if result.insufficient_evidence and result.attribution != "undetermined":
        raise ValueError("근거 부족 상태에서 원인 후보를 확정할 수 없습니다.")
    return result


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class FailureInbox:
    def __init__(self, database: Path):
        self.database = database
        with closing(sqlite3.connect(database)) as db, db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS failure_investigations (
                    event_id TEXT PRIMARY KEY, budget INTEGER NOT NULL, state TEXT NOT NULL,
                    received_at TEXT NOT NULL, updated_at TEXT NOT NULL,
                    report_json TEXT, trace_json TEXT, deliveries INTEGER NOT NULL DEFAULT 1,
                    attempt TEXT
                )
            """)

    def receive(self, event_id: str, budget: int) -> bool:
        if type(budget) is not int or budget < 0:
            raise ValueError("GPU 예산은 0 이상의 정수여야 합니다.")
        with closing(sqlite3.connect(self.database)) as db, db:
            result = db.execute(
                """INSERT INTO failure_investigations
                   (event_id, budget, state, received_at, updated_at)
                   VALUES (?, ?, 'waiting', ?, ?) ON CONFLICT(event_id) DO NOTHING""",
                (event_id, budget, _now(), _now()),
            )
            accepted = result.rowcount == 1
            if not accepted:
                db.execute("UPDATE failure_investigations SET deliveries = deliveries + 1 WHERE event_id = ?",
                           (event_id,))
        return accepted

    def get(self, event_id: str) -> dict | None:
        with closing(sqlite3.connect(self.database)) as db:
            db.row_factory = sqlite3.Row
            record = db.execute("SELECT * FROM failure_investigations WHERE event_id = ?", (event_id,)).fetchone()
        if record is None:
            return None
        entry = dict(record)
        for field in ("report", "trace"):
            payload = entry.pop(f"{field}_json")
            entry[field] = json.loads(payload) if payload else None
        entry.pop("attempt")
        return entry

    def prepare(self, model, project: dict, case: dict) -> bool:
        event_id, attempt = case["id"], str(uuid4())
        with closing(sqlite3.connect(self.database)) as db, db:
            claimed = db.execute(
                """UPDATE failure_investigations SET state = 'working', updated_at = ?, attempt = ?
                   WHERE event_id = ? AND (state IN ('waiting', 'failed') OR
                   (state = 'working' AND julianday('now') - julianday(updated_at) > 5.0 / 1440))""",
                (_now(), attempt, event_id),
            ).rowcount
        if not claimed:
            return False
        trace = {"model": getattr(model, "model_name", type(model).__name__)}
        try:
            report = asdict(investigate(model, project, case, self.get(event_id)["budget"], trace))
            state = "prepared"
        except Exception as error:
            trace["error_type"] = type(error).__name__
            report, state = None, "failed"
        with closing(sqlite3.connect(self.database)) as db, db:
            saved = db.execute(
                """UPDATE failure_investigations SET state = ?, report_json = ?, trace_json = ?, updated_at = ?
                   WHERE event_id = ? AND attempt = ? AND state = 'working'""",
                (state, json.dumps(report, ensure_ascii=False), json.dumps(trace), _now(), event_id, attempt),
            ).rowcount
        return state == "prepared" and saved == 1

    def review(self, event_id: str, *, approve: bool) -> bool:
        with closing(sqlite3.connect(self.database)) as db, db:
            saved = db.execute(
                """UPDATE failure_investigations SET state = ?, updated_at = ?
                   WHERE event_id = ? AND state = 'prepared'""",
                ("approved" if approve else "rejected", _now(), event_id),
            ).rowcount
        return saved == 1
