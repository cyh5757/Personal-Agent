import json
import unittest
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory

from research_engineer.nexus.failure_triage import FailureInbox, compare_runs, investigate


ROOT = Path(__file__).resolve().parents[1]
PROJECT = json.loads((ROOT / "fixtures/parcel-failure-cases.json").read_text(encoding="utf-8"))


@unittest.skipUnless(find_spec("deepagents"), "Deep Agents extra is unavailable")
class FailureTriageTests(unittest.TestCase):
    def model(self, attribution, *, minutes=0):
        from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
        from langchain_core.messages import AIMessage

        class ToolModel(FakeMessagesListChatModel):
            def bind_tools(self, tools, **kwargs):
                return self

        citations = ["baseline", "control", "candidate", "history", "protocol"]
        responses = [
            AIMessage(content="", tool_calls=[
                {"name": "read_note", "id": note_id, "args": {"note_id": note_id}}
                for note_id in citations
            ]),
            AIMessage(content="", tool_calls=[{
                "name": "Investigation", "id": "report", "args": {
                    "attribution": attribution, "finding": "대조 실험 비교",
                    "alternative": "검증 코호트 요인", "next_check": "누락된 샘플 점검",
                    "acceptance_criterion": "동일 조건에서 누락 수를 비교",
                    "gpu_minutes": minutes, "citations": citations, "insufficient_evidence": False,
                },
            }]),
        ]
        return ToolModel(responses=responses)

    def test_reads_dossier_and_persists_distinct_plans(self):
        with TemporaryDirectory() as directory:
            inbox = FailureInbox(Path(directory) / "research.sqlite3")
            for case, diagnosis in zip(PROJECT["cases"], ["evaluation", "model"], strict=True):
                self.assertEqual(len(compare_runs(case)), 3)
                self.assertTrue(inbox.receive(case["id"], 15))
                self.assertTrue(inbox.prepare(self.model(diagnosis), PROJECT, case))
                entry = inbox.get(case["id"])
                self.assertEqual(entry["report"]["attribution"], diagnosis)
                self.assertEqual(len(entry["trace"]["tool_calls"]), 5)
                self.assertFalse(inbox.receive(case["id"], 20))
                self.assertEqual(inbox.get(case["id"])["budget"], 15)
                self.assertTrue(inbox.review(case["id"], approve=False))
                self.assertFalse(inbox.review(case["id"], approve=True))

    def test_rejects_plan_above_saved_budget(self):
        with self.assertRaisesRegex(ValueError, "GPU 예산"):
            investigate(self.model("evaluation", minutes=10), PROJECT, PROJECT["cases"][0], 5, {})
