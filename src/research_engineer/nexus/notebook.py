import json
import re
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from html import unescape
from pathlib import Path
from uuid import uuid4

from .repository import NexusRepository
from .schema import load_event
from .vault import project_notes


@dataclass(frozen=True)
class Note:
    id: str
    title: str
    body: str
    links: tuple[str, ...] = ()
    shareable: bool = False


@dataclass(frozen=True)
class ResearchProfile:
    target_ms: int = 100
    focus_mode: bool = False

    def __post_init__(self) -> None:
        if type(self.target_ms) is not int or self.target_ms < 1:
            raise ValueError("지연시간 목표는 1ms 이상의 정수여야 합니다.")
        if type(self.focus_mode) is not bool:
            raise ValueError("집중 여부를 선택하세요.")


def notes_from_history(history: list[dict]) -> dict[str, Note]:
    projected = project_notes(history)
    titles = {key: unescape(lines[0].removeprefix("# ")) for key, lines in projected.items()}
    pattern = re.compile(r"\[\[([^\]]+)\]\]")
    notes = {}
    for key, lines in projected.items():
        body = "\n".join(lines[2:])
        links = tuple(dict.fromkeys(pattern.findall(body)))
        text = unescape(pattern.sub(lambda match: titles[match[1]], body))
        notes[key] = Note(key, titles[key], text, links, shareable=True)
    return notes


class Notebook:
    def __init__(self, database: Path):
        self.database = database
        with closing(sqlite3.connect(database)) as db, db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS notebook_notes (
                    id TEXT PRIMARY KEY, title TEXT NOT NULL, body TEXT NOT NULL,
                    links TEXT NOT NULL, shareable INTEGER NOT NULL
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS notebook_profile (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    target_ms INTEGER NOT NULL,
                    focus_mode INTEGER NOT NULL
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS notebook_profiles (
                    case_id TEXT PRIMARY KEY,
                    target_ms INTEGER NOT NULL,
                    focus_mode INTEGER NOT NULL
                )
            """)
            db.execute("""
                INSERT OR IGNORE INTO notebook_profiles
                SELECT 'parcel', target_ms, focus_mode FROM notebook_profile WHERE id = 1
            """)

    def profile(self, case_id: str = "parcel", *, default_target: int = 100) -> ResearchProfile:
        with closing(sqlite3.connect(self.database)) as db:
            row = db.execute(
                "SELECT target_ms, focus_mode FROM notebook_profiles WHERE case_id = ?", (case_id,),
            ).fetchone()
        return ResearchProfile(row[0], bool(row[1])) if row else ResearchProfile(default_target)

    def save_profile(self, profile: ResearchProfile, case_id: str = "parcel") -> None:
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute(
                """INSERT INTO notebook_profiles VALUES (?, ?, ?)
                   ON CONFLICT(case_id) DO UPDATE SET
                       target_ms=excluded.target_ms, focus_mode=excluded.focus_mode""",
                (case_id, profile.target_ms, profile.focus_mode),
            )

    def notes(self) -> dict[str, Note]:
        with closing(sqlite3.connect(self.database)) as db:
            rows = db.execute(
                "SELECT id, title, body, links, shareable FROM notebook_notes ORDER BY title, id",
            ).fetchall()
        return {
            key: Note(key, title, body, tuple(json.loads(links)), bool(shareable))
            for key, title, body, links, shareable in rows
        }

    def save(
        self, title: str, body: str, links: list[str], *, shareable: bool, note_id: str | None = None,
    ) -> str:
        title, body = title.strip(), body.strip()
        if not title or not body:
            raise ValueError("제목과 내용을 입력하세요.")
        key = note_id or str(uuid4())
        links = list(dict.fromkeys(links))
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            known = {row[0] for row in db.execute("SELECT id FROM notebook_notes")}
            if note_id is not None and note_id not in known:
                raise ValueError("노트를 찾을 수 없습니다.")
            if key in links or not set(links).issubset(known):
                raise ValueError("연결은 다른 기존 노트를 가리켜야 합니다.")
            db.execute(
                """INSERT INTO notebook_notes VALUES (?, ?, ?, ?, ?)
                   ON CONFLICT(id) DO UPDATE SET
                       title=excluded.title, body=excluded.body, links=excluded.links,
                       shareable=excluded.shareable""",
                (key, title, body, json.dumps(links), shareable),
            )
        return key

    def load_sample(self, fixture: Path) -> str:
        events = [load_event(item) for item in json.loads(fixture.read_text(encoding="utf-8"))]
        repository = NexusRepository(self.database)
        for event in events:
            repository.apply(event)
        notes = notes_from_history(repository.history(events[0].project_id))
        prefix = f"sample-{events[0].project_id}-"
        with closing(sqlite3.connect(self.database)) as db, db:
            for key, note in notes.items():
                links = [prefix + target for target in note.links]
                db.execute(
                    """INSERT INTO notebook_notes VALUES (?, ?, ?, ?, 1)
                       ON CONFLICT(id) DO NOTHING""",
                    (prefix + key, note.title, note.body, json.dumps(links)),
                )
        return prefix + "Project"
