import json
import sqlite3
from collections.abc import Callable
from contextlib import closing
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID

from ..events import AgentEvent
from .schema import LatencyMeasurement, LatencyTarget, ProjectRegistration, parse_payload


class NexusRepository:
    def __init__(self, database: Path):
        self.database = database
        with closing(sqlite3.connect(database)) as db, db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS nexus_ledger (
                    sequence INTEGER PRIMARY KEY,
                    event_id TEXT NOT NULL UNIQUE,
                    project_id TEXT NOT NULL,
                    event_json TEXT NOT NULL,
                    decision_json TEXT NOT NULL,
                    snapshot_json TEXT NOT NULL,
                    recorded_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS nexus_ledger_project
                    ON nexus_ledger(project_id, sequence);
                CREATE TABLE IF NOT EXISTS nexus_observations (
                    event_id TEXT NOT NULL PRIMARY KEY,
                    project_id TEXT NOT NULL,
                    observed_at TEXT NOT NULL,
                    supersedes_id TEXT UNIQUE REFERENCES nexus_observations(event_id),
                    observation_json TEXT NOT NULL,
                    FOREIGN KEY (event_id) REFERENCES nexus_ledger(event_id)
                        DEFERRABLE INITIALLY DEFERRED
                );
                CREATE INDEX IF NOT EXISTS nexus_observations_project
                    ON nexus_observations(project_id, observed_at);
            """)

    def apply(
        self, event: AgentEvent, *, record: Callable[[sqlite3.Connection, dict], None] | None = None,
    ) -> dict:
        payload = parse_payload(event)
        project_id, event_id = str(event.project_id), str(event.event_id)
        event_data = {
            **asdict(event), "event_id": event_id, "project_id": project_id,
            "created_at": event.created_at.astimezone(timezone.utc).isoformat(),
            "payload": asdict(payload),
        }
        event_json = json.dumps(event_data, sort_keys=True)
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("PRAGMA foreign_keys = ON")
            db.execute("BEGIN IMMEDIATE")
            existing = db.execute(
                "SELECT event_json, snapshot_json FROM nexus_ledger WHERE event_id = ?", (event_id,),
            ).fetchone()
            if existing is not None:
                if existing[0] != event_json:
                    raise ValueError(f"Event ID {event_id} already has different content")
                version = json.loads(existing[1])["version"]
                decision = {"event_id": event_id, "decision": "silent", "reason": "duplicate_event",
                            "original_snapshot_version": version}
                if record:
                    record(db, decision)
                return decision

            recorded_at = datetime.now(timezone.utc).isoformat()
            previous = db.execute(
                """SELECT snapshot_json FROM nexus_ledger WHERE project_id = ?
                   ORDER BY sequence DESC LIMIT 1""", (project_id,),
            ).fetchone()
            snapshot = json.loads(previous[0]) if previous else {
                "project": None, "version": 0, "target": None, "measurement": None, "gap": None,
            }
            if isinstance(payload, ProjectRegistration):
                if previous:
                    raise ValueError(f"Project {project_id} is already registered")
                snapshot["project"] = {"id": project_id, **event_data["payload"]}
            elif previous is None:
                raise ValueError(f"Register project {project_id} first")
            elif isinstance(payload, LatencyMeasurement):
                self._record_observation(db, event_data, payload, recorded_at)
                snapshot["measurement"] = self._latest_observation(db, project_id)
            elif isinstance(payload, LatencyTarget):
                snapshot["target"] = {
                    "id": event_id, "source": event.source, **event_data["payload"],
                }

            snapshot["version"] += 1
            decision = self._assess(snapshot, event_id)
            db.execute(
                """INSERT INTO nexus_ledger
                   (event_id, project_id, event_json, decision_json, snapshot_json, recorded_at)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (event_id, project_id, event_json, json.dumps(decision),
                 json.dumps(snapshot), recorded_at),
            )
            if record:
                record(db, decision)
        return decision

    @staticmethod
    def _record_observation(
        db: sqlite3.Connection, event: dict, measurement: LatencyMeasurement, recorded_at: str,
    ) -> None:
        if measurement.supersedes_id:
            previous = db.execute(
                """SELECT observation_json FROM nexus_observations AS original
                   WHERE event_id = ? AND project_id = ?
                   AND NOT EXISTS (
                       SELECT 1 FROM nexus_observations WHERE supersedes_id = original.event_id
                   )""",
                (measurement.supersedes_id, event["project_id"]),
            ).fetchone()
            if previous is None:
                raise ValueError("Correction must reference an unsuperseded observation in this project")
            original = json.loads(previous[0])
            for key in ("observed_at", "conditions", "experiment_id", "commit_hash"):
                if original[key] != event["payload"][key]:
                    raise ValueError(f"Correction must preserve the original {key}")
        observation = {
            "id": event["event_id"], "source": event["source"], "recorded_at": recorded_at,
            **event["payload"],
        }
        db.execute(
            """INSERT INTO nexus_observations
               (event_id, project_id, observed_at, supersedes_id, observation_json)
               VALUES (?, ?, ?, ?, ?)""",
            (event["event_id"], event["project_id"], measurement.observed_at,
             measurement.supersedes_id, json.dumps(observation)),
        )

    @staticmethod
    def _latest_observation(db: sqlite3.Connection, project_id: str) -> dict | None:
        row = db.execute(
            """SELECT observation_json FROM nexus_observations AS observation
               WHERE project_id = ?
               AND NOT EXISTS (
                   SELECT 1 FROM nexus_observations WHERE supersedes_id = observation.event_id
               )
               ORDER BY observed_at DESC, rowid DESC LIMIT 1""",
            (project_id,),
        ).fetchone()
        return json.loads(row[0]) if row else None

    @staticmethod
    def _assess(snapshot: dict, event_id: str) -> dict:
        target, measurement, previous_gap = (
            snapshot["target"], snapshot["measurement"], snapshot["gap"],
        )
        evidence = [item["id"] for item in (target, measurement) if item]
        decision = {
            "event_id": event_id, "snapshot_version": snapshot["version"],
            "decision": "record", "evidence_ids": evidence,
        }
        if target is None:
            status = "awaiting_target"
        elif measurement is None:
            status = "awaiting_measurement"
        elif target["conditions"] != measurement["conditions"]:
            status = "incomparable"
            decision["decision"] = "observe"
            decision["different_conditions"] = [
                key for key, value in target["conditions"].items()
                if value != measurement["conditions"][key]
            ]
        elif measurement["latency_ms"] <= target["latency_ms"]:
            status = "met"
        else:
            status = "violated"
        snapshot["status"] = decision["status"] = status

        if previous_gap and previous_gap["evidence_ids"] == evidence:
            decision["gap_id"] = previous_gap["id"]
            return decision
        if previous_gap:
            recovered = (
                status == "met" and target["id"] == previous_gap["evidence_ids"][0]
                and measurement["supersedes_id"] is None
            )
            decision["closed_gap"] = {
                "id": previous_gap["id"], "status": "resolved" if recovered else "invalidated",
            }
            snapshot["gap"] = None

        if status == "violated":
            snapshot["gap"] = {
                "id": event_id,
                "excess_ms": measurement["latency_ms"] - target["latency_ms"],
                "evidence_ids": evidence,
                "investigation": {
                    "status": "proposed",
                    "objective": "investigate_latency_gap",
                    "snapshot_version": snapshot["version"],
                    "evidence_ids": evidence,
                    "pattern": "builder_verifier",
                    "requested_tools": ["query_ontology", "read_benchmark"],
                },
            }
            decision.update(
                decision="notify", gap_id=event_id, excess_ms=snapshot["gap"]["excess_ms"],
            )
        return decision

    def history(self, project_id: UUID) -> list[dict]:
        with closing(sqlite3.connect(self.database)) as db:
            rows = db.execute(
                """SELECT event_json, decision_json, snapshot_json, recorded_at
                   FROM nexus_ledger WHERE project_id = ? ORDER BY sequence""",
                (str(project_id),),
            ).fetchall()
        return [
            {"event": json.loads(event), "decision": json.loads(decision),
             "snapshot": json.loads(snapshot), "recorded_at": recorded_at}
            for event, decision, snapshot, recorded_at in rows
        ]
