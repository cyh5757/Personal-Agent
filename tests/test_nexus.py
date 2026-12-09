import json
import re
import unittest
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from research_engineer.nexus.repository import NexusRepository
from research_engineer.nexus.schema import load_event
from research_engineer.nexus.vault import export_vault


class NexusReplayTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.database = self.root / "research.sqlite3"
        self.repository = NexusRepository(self.database)
        fixture = Path(__file__).resolve().parents[1] / "fixtures" / "nexus-latency-replay.json"
        self.events = [load_event(item) for item in json.loads(fixture.read_text(encoding="utf-8"))]
        self.project_id = self.events[0].project_id

    def apply_fixture(self):
        return [self.repository.apply(event) for event in self.events]

    def test_replay_finds_gap_closes_stale_work_and_keeps_original_evidence(self):
        results = self.apply_fixture()
        gap, duplicate, correction = results[2:5]
        self.assertEqual((gap["decision"], gap["excess_ms"]), ("notify", 60))
        self.assertEqual((duplicate["decision"], duplicate["reason"]), ("silent", "duplicate_event"))
        self.assertEqual(correction["closed_gap"], {"id": gap["gap_id"], "status": "invalidated"})
        self.assertEqual(results[6]["closed_gap"]["status"], "resolved")
        self.assertEqual((results[-1]["status"], results[-1]["closed_gap"]["status"]),
                         ("met", "invalidated"))
        records = NexusRepository(self.database).history(self.project_id)
        self.assertEqual([row["snapshot"]["version"] for row in records], list(range(1, 9)))
        self.assertEqual(records[2]["snapshot"]["measurement"]["latency_ms"], 160)
        self.assertEqual(records[3]["snapshot"]["measurement"]["latency_ms"], 90)
        self.assertEqual(records[2]["snapshot"]["gap"]["investigation"]["status"], "proposed")
        self.assertEqual(records[-1]["snapshot"]["target"]["latency_ms"], 200)
        self.assertIsNone(records[-1]["snapshot"]["gap"])

    def test_incomparable_conditions_do_not_generate_a_gap(self):
        registration, target, measurement = self.events[:3]
        self.repository.apply(registration)
        self.repository.apply(target)
        changed = dict(measurement.payload)
        changed["conditions"] = dict(changed["conditions"], hardware="different-gpu")
        decision = self.repository.apply(replace(measurement, payload=changed))
        self.assertEqual((decision["decision"], decision["status"]), ("observe", "incomparable"))
        self.assertEqual(decision["different_conditions"], ["hardware"])
        self.assertNotIn("gap_id", decision)

    def test_reused_event_id_and_stale_correction_leave_history_unchanged(self):
        self.apply_fixture()
        event = self.events[2]
        correction = self.events[4]
        before = self.repository.history(self.project_id)
        with self.assertRaisesRegex(ValueError, "different content"):
            self.repository.apply(replace(event, payload=dict(event.payload, latency_ms=90)))
        with self.assertRaisesRegex(ValueError, "unsuperseded"):
            self.repository.apply(replace(correction, event_id=uuid4()))
        self.assertEqual(self.repository.history(self.project_id), before)

    def test_late_observation_does_not_replace_newer_evidence(self):
        registration, target, measurement = self.events[:3]
        for event in (registration, target, measurement):
            self.repository.apply(event)
        older = dict(measurement.payload, observed_at="2026-12-09T00:02:00Z", latency_ms=90)
        decision = self.repository.apply(replace(measurement, event_id=uuid4(), payload=older))
        self.assertEqual(decision["decision"], "record")
        self.assertEqual(decision["status"], "violated")
        self.assertEqual(decision["evidence_ids"][-1], str(measurement.event_id))

    def test_concurrent_deliveries_save_one_observation(self):
        for event in self.events[:2]:
            self.repository.apply(event)
        reading = self.events[2]
        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(self.repository.apply, [reading, reading]))
        self.assertCountEqual([item["decision"] for item in results], ["notify", "silent"])
        self.assertEqual(len(self.repository.history(self.project_id)), 3)

    def test_vault_links_resolve_and_existing_notes_are_preserved(self):
        self.apply_fixture()
        history = self.repository.history(self.project_id)
        path = self.root / "vault"
        count = export_vault(history, path)
        notes = list(path.glob("*.md"))
        self.assertEqual(count, len(notes))
        self.assertTrue((path / "Project.md").is_file())
        for note in notes:
            links = re.findall(r"\[\[([^\]]+)\]\]", note.read_text(encoding="utf-8"))
            self.assertTrue(links, note.name)
            for link in links:
                self.assertTrue((path / f"{link}.md").is_file(), f"{note.name} -> {link}")
        project = path / "Project.md"
        project.write_text("My manual edit", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            export_vault(history, path)
        self.assertEqual(project.read_text(encoding="utf-8"), "My manual edit")
