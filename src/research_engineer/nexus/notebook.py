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
        notes = project_notes(repository.history(events[0].project_id))
        titles = {key: unescape(lines[0].removeprefix("# ")) for key, lines in notes.items()}
        link_pattern = re.compile(r"\[\[([^\]]+)\]\]")
        with closing(sqlite3.connect(self.database)) as db, db:
            for key, lines in notes.items():
                body = unescape("\n".join(lines[2:]))
                links = [f"sample-{target}" for target in link_pattern.findall(body)]
                text = link_pattern.sub(lambda match: titles[match[1]], body)
                db.execute(
                    """INSERT INTO notebook_notes VALUES (?, ?, ?, ?, 1)
                       ON CONFLICT(id) DO NOTHING""",
                    (f"sample-{key}", titles[key], text, json.dumps(list(dict.fromkeys(links)))),
                )
        return "sample-Project"
