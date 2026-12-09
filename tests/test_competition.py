import csv
import json
import unittest
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from research_engineer.nexus.competition import prepare_report, replay_competition
from research_engineer.nexus.notebook import Notebook, ResearchProfile


ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "fixtures" / "parcel-label-replay.json"


class CompetitionTests(unittest.TestCase):
    def test_same_policy_applies_to_each_demo_with_its_own_values(self):
        cases = [
            ("parcel-label", 100, 160, 90, 200),
            ("lecture-captions", 300, 460, 270, 500),
            ("knowledge-search", 700, 980, 620, 1100),
        ]
        projects = set()
        for name, target, measurement, correction, relaxed in cases:
            with self.subTest(name=name):
                rows, notes = replay_competition(FIXTURE.parent / f"{name}-replay.json")
                self.assertEqual([row["action"] for row in rows],
                                 ["notify", "silent", "invalidate", "prepare", "record", "notify"])
                self.assertEqual(rows[0]["profile"]["target_ms"], target)
                self.assertEqual(rows[0]["event"]["latency_ms"], measurement)
                self.assertEqual(rows[2]["event"]["latency_ms"], correction)
                self.assertEqual(rows[4]["profile"]["target_ms"], relaxed)
                self.assertEqual(rows[4]["event"]["id"], rows[0]["event"]["id"])
                projects.add(rows[0]["event"]["project_id"])
                self.assertTrue(notes["Project"].title)
        self.assertEqual(len(projects), len(cases))

    def test_parcel_replay_values_match_synthetic_raw_samples(self):
        events = json.loads(FIXTURE.read_text(encoding="utf-8"))
        with (FIXTURE.parent / "parcel-line-a-03-samples.csv").open(newline="", encoding="utf-8") as file:
            rows = list(csv.DictReader(file))
        self.assertEqual(len(rows), 100)
        self.assertTrue(all(
            int(row["inference_ms"]) + int(row["queue_wait_ms"]) == int(row["initial_reported_ms"])
            for row in rows
        ))
        self.assertEqual(sorted(int(row["initial_reported_ms"]) for row in rows)[94],
                         events[2]["payload"]["latency_ms"])
        self.assertEqual(sorted(int(row["inference_ms"]) for row in rows)[94],
                         events[4]["payload"]["latency_ms"])

    def test_same_event_changes_action_with_profile(self):
        profile = ResearchProfile(125, focus_mode=True)
        with TemporaryDirectory() as directory:
            database = Path(directory) / "notes.sqlite3"
            Notebook(database).save_profile(profile)
            rows, notes = replay_competition(FIXTURE, Notebook(database).profile())
        self.assertEqual([row["action"] for row in rows],
                         ["notify", "silent", "invalidate", "prepare", "record", "prepare"])
        first, repeat, corrected, focused, relaxed, own = rows
        self.assertEqual(first["event"], repeat["event"])
        self.assertEqual(first["event"], focused["event"])
        self.assertEqual(first["event"], relaxed["event"])
        self.assertEqual(first["event"], own["event"])
        self.assertEqual(corrected["event"]["supersedes_id"], first["event"]["id"])
        self.assertEqual(own["assessment"]["excess_ms"], 35)
        self.assertIn("125 ms", notes[f"Requirement-{own['evidence_ids'][0]}"].title)
        self.assertNotIn("trace", own)

    @unittest.skipUnless(find_spec("deepagents"), "Deep Agents extra is unavailable")
    def test_brief_reads_current_requirement_and_observation(self):
        from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
        from langchain_core.messages import AIMessage

        class ToolModel(FakeMessagesListChatModel):
            def bind_tools(self, tools, **kwargs):
                return self

        def tool(name, run_id, arguments):
            return AIMessage(
                content="", tool_calls=[{"name": name, "id": run_id, "args": arguments}],
                usage_metadata={"input_tokens": 10, "output_tokens": 2, "total_tokens": 12},
            )

        rows, notes = replay_competition(FIXTURE, ResearchProfile())
        target, observation = rows[-1]["evidence_ids"]
        cites = [f"Requirement-{target}", f"Measurement-{observation}"]
        response = {
            "answer": "100ms 목표 대비 160ms 관측입니다. 같은 조건으로 재측정합니다.",
            "citations": cites, "insufficient_evidence": False,
        }
        model = ToolModel(responses=[
            tool("read_note", "target", {"note_id": cites[0]}),
            tool("read_note", "observation", {"note_id": cites[1]}),
            tool("NotebookAnswer", "answer", response),
        ])
        answer, trace = prepare_report(model, rows[-1], notes)
        self.assertEqual(answer.citations, cites)
        self.assertEqual([call["note_id"] for call in trace["tool_calls"]], cites)
        self.assertEqual(trace["usage"]["total_tokens"], 36)

        incomplete = ToolModel(responses=[
            tool("read_note", "target", {"note_id": cites[0]}),
            tool("NotebookAnswer", "answer", dict(response, citations=cites[:1])),
        ])
        with self.assertRaisesRegex(ValueError, "목표와 관측"):
            prepare_report(incomplete, rows[-1], notes)

    @unittest.skipUnless(find_spec("streamlit"), "Streamlit is unavailable")
    def test_competition_screen_replays_without_model_credentials(self):
        from streamlit.testing.v1 import AppTest

        with patch.dict("os.environ", {"NEXUS_DATA_DIR": ""}):
            app = AppTest.from_file(str(ROOT / "app.py")).run()
            next(widget for widget in app.number_input if widget.label == "내 지연시간 목표 (ms)").set_value(200)
            run = next(button for button in app.button if button.label == "프로필 저장 및 사례 재생")
            run.click().run()
            self.assertFalse(app.exception)
            self.assertIn("기록만", " ".join(item.value for item in app.markdown))
            self.assertEqual(app.session_state.competition_replays["parcel"][0][-1]["action"], "record")
            case = next(widget for widget in app.selectbox if widget.label == "프로젝트")
            case.select("captions").run()
            self.assertFalse(app.exception)
            self.assertEqual(next(widget.value for widget in app.number_input if widget.label ==
                                  "내 지연시간 목표 (ms)"), 300)
            self.assertEqual(app.session_state.competition_replays["captions"][0][0]["event"]["latency_ms"],
                             460)
            case = next(widget for widget in app.selectbox if widget.label == "프로젝트")
            case.select("parcel").run()
            self.assertEqual(next(widget.value for widget in app.number_input if widget.label ==
                                  "내 지연시간 목표 (ms)"), 200)
