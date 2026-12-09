import hashlib
import io
import json
import sqlite3
from contextlib import closing
from dataclasses import asdict, dataclass
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from .notebook import Note
from .notebook_agent import NOTEBOOK_PROMPT, run_read_agent
from .reproduction_runner import evaluate


SIGNALS = {
    "encoder": "관련 인코더 공개",
    "split": "벤치마크 분할과 검증 설정 공개",
    "correction": "분할 정정 · 촬영 그룹 중복",
}
PAPER = "https://doi.org/10.1109/TSMC.1979.4310076"


def json_bytes(value) -> bytes:
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


@dataclass
class ReproductionReview:
    next_step: str
    stop_condition: str
    limitation: str
    citations: list[str]
    insufficient_evidence: bool


class Reproduction:
    def __init__(self, database: Path, fixtures: Path):
        self.database = database
        self.dataset = json.loads((fixtures / "parcel-masks.json").read_text(encoding="utf-8"))
        self.protocol = json.loads((fixtures / "protocol-v1.json").read_text(encoding="utf-8"))
        self.runner = Path(__file__).with_name("reproduction_runner.py").read_bytes()
        with closing(sqlite3.connect(database)) as db, db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS reproduction_events(
                    signal TEXT PRIMARY KEY, action TEXT NOT NULL, content TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS reproduction_log(
                    seq INTEGER PRIMARY KEY, action TEXT NOT NULL, content TEXT NOT NULL,
                    recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
            """)

    def receive(self, signal: str) -> str:
        if signal not in SIGNALS:
            raise ValueError("알 수 없는 소식입니다.")
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM reproduction_events WHERE signal=?", (signal,)).fetchone():
                self._log(db, "duplicate", {"signal": signal})
                return "duplicate"
            output = {"signal": signal, "source": "synthetic_replay"}
            if signal == "encoder":
                action = "observe"
                output["reason"] = "인코더 공개는 고정 평가 분할을 제공하지 않습니다."
            elif signal == "split":
                action = "prepared"
                output.update(
                    inputs=self._checksums(), test_groups_disjoint=True,
                    result=evaluate(self.dataset, self.protocol),
                )
            else:
                if not db.execute("SELECT 1 FROM reproduction_events WHERE signal='split'").fetchone():
                    raise ValueError("정정의 원본 분할을 먼저 접수하세요.")
                action = "withdrawn"
                corrected = dict(self.protocol, test_ids=["dim-retake", "lane-b", "lane-c"])
                try:
                    evaluate(self.dataset, corrected)
                except ValueError as error:
                    output["reason"] = str(error)
                else:
                    raise ValueError("정정 자료에 분할 오류가 없습니다.")
            db.execute("INSERT INTO reproduction_events VALUES (?, ?, ?)",
                       (signal, action, json.dumps(output, ensure_ascii=False)))
            self._log(db, action, output)
            return action

    @staticmethod
    def _log(db, action, content):
        db.execute("INSERT INTO reproduction_log(action, content) VALUES (?, ?)",
                   (action, json.dumps(content, ensure_ascii=False)))

    def ledger(self) -> list[dict]:
        with closing(sqlite3.connect(self.database)) as db:
            rows = db.execute("SELECT action, content, recorded_at FROM reproduction_log ORDER BY seq DESC").fetchall()
        return [dict(json.loads(content), action=action, recorded_at=at) for action, content, at in rows]

    def result(self) -> dict | None:
        with closing(sqlite3.connect(self.database)) as db:
            row = db.execute("""
                SELECT content FROM reproduction_events WHERE signal='split'
                  AND NOT EXISTS (SELECT 1 FROM reproduction_events WHERE signal='correction')
            """).fetchone()
        if row:
            result = json.loads(row[0])
            if result["inputs"] == self._checksums():
                return result
        return None

    def _inputs(self) -> dict[str, bytes]:
        return {"dataset.json": json_bytes(self.dataset), "protocol.json": json_bytes(self.protocol),
                "evaluate.py": self.runner}

    def _checksums(self) -> dict[str, str]:
        return {name: hashlib.sha256(data).hexdigest() for name, data in self._inputs().items()}

    def package(self) -> bytes:
        result = self.result()
        if not result:
            raise ValueError("현재 승인할 수 있는 평가 분할이 없습니다.")
        output = io.BytesIO()
        with ZipFile(output, "w", ZIP_DEFLATED) as archive:
            for name, data in self._inputs().items():
                archive.writestr(name, data)
            archive.writestr("checksums.json", json_bytes(result["inputs"]))
            archive.writestr("expected-result.json", json_bytes(result["result"]))
            archive.writestr("README.md", (
                "# ParcelSight reproduction exercise\n\n"
                f"Method reference: {PAPER}\n\n"
                "This local benchmark uses synthetic samples. It is not an original paper benchmark.\n\n"
                "Run `python evaluate.py` (Python 3.11+). The runner verifies the input and script hashes "
                "and validates the held-out split. Compare stdout with expected-result.json.\n"
            ).encode())
        return output.getvalue()

    def model_review(self, model) -> bool:
        evidence = self.result()
        if not evidence:
            return False
        notes = {
            "goal": Note("goal", "연구 질문", "같은 평가 분할에 고정 임계값과 Otsu를 적용해 재현 가능한 기준선을 만든다.",
                         ("past-failure", "release", "measurement"), True),
            "past-failure": Note("past-failure", "이전에 재현을 멈춘 이유",
                                 "개발용 촬영 그룹이 평가에도 섞였다. 기존 표는 독립 검증으로 쓸 수 없다.", ("release",), True),
            "release": Note("release", "합성 벤치마크 분할",
                            json.dumps(self.protocol, ensure_ascii=False), ("measurement",), True),
            "measurement": Note("measurement", "CPU 검증 관측", json.dumps(evidence["result"]),
                                ("release",), True),
        }
        trace = {}
        review = run_read_agent(
            model, notes, "실패 원인과 새 분할을 대조해, 재현 확인 명령과 중단 조건을 한국어로 적어줘.",
            "past-failure", ReproductionReview,
            NOTEBOOK_PROMPT + " Read all four notes and cite them. The only permitted "
            "command for the verified ZIP is python evaluate.py. These are synthetic "
            "results. Explain that they do not establish real-data accuracy.",
            trace=trace,
        )
        if review.insufficient_evidence or not notes.keys() <= set(review.citations):
            raise ValueError("목표, 과거 실패, 새 분할, CPU 관측을 모두 확인해야 합니다.")
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM reproduction_events WHERE signal='correction'").fetchone():
                return False
            self._log(db, "model_review", {"review": asdict(review), "trace": trace})
        return True
