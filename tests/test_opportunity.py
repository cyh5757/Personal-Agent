import json
import unittest
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from research_engineer.nexus.opportunity import Intent, OpportunityMemory


ROOT = Path(__file__).resolve().parents[1]
FIXTURE = json.loads((ROOT / "fixtures/nexus-v5-opportunities.json").read_text(encoding="utf-8"))
EVENTS = FIXTURE["events"]


class OpportunityTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.database = Path(directory.name) / "v5.sqlite3"
        self.memory = OpportunityMemory(self.database)
        self.memory.seed(FIXTURE["intents"])

    def test_signal_duplicate_discarded_and_correction(self):
        self.assertFalse(self.memory.receive(EVENTS[0]))
        self.assertEqual(self.memory.opportunities(), [])
        found = self.memory.receive(EVENTS[1])
        self.assertEqual(found, [{"event_id": "paired-release", "intent_id": "microscopy-study"}])
        self.assertFalse(self.memory.receive(EVENTS[1]))
        self.memory.receive(EVENTS[2])
        reopened = OpportunityMemory(self.database)
        self.assertEqual(reopened.opportunities()[0]["state"], "withdrawn")
        actions = {row["action"] for row in reopened.ledger()}
        self.assertTrue({"observe", "silent", "may_remove", "duplicate", "blocked"}.issubset(actions))
        self.assertFalse(reopened.review("paired-release", "microscopy-study", "accepted", "진행"))

    def test_unconfirmed_and_private_intent_have_separate_gates(self):
        self.memory.save_intent(Intent("inferred", "추론 목표", "아직 확인되지 않은 생각",
                                       "microscopy", "public_paired_data", "dormant", "inferred"))
        self.memory.save_intent(Intent("local", "로컬 목표", "내부 기록",
                                       "microscopy", "public_paired_data", "dormant", "explicit"))
        found = self.memory.receive(EVENTS[1])
        self.assertNotIn("inferred", [row["intent_id"] for row in found])
        with self.assertRaisesRegex(ValueError, "로컬"):
            self.memory.prepare(None, "paired-release", "local")
        self.assertTrue(any(row["action"] == "confirm_intent" for row in self.memory.ledger()))

    @unittest.skipUnless(find_spec("deepagents"), "Deep Agents extra unavailable")
    def test_discovery_and_challenger_use_independent_read_steps(self):
        from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
        from langchain_core.messages import AIMessage

        class Model(FakeMessagesListChatModel):
            def bind_tools(self, tools, **kwargs):
                return self

        def reads(ids):
            return AIMessage(content="", tool_calls=[
                {"name": "read_note", "id": note_id, "args": {"note_id": note_id}}
                for note_id in ids
            ])

        discovery = ["intent", "manifest", "rights", "transfer-risk"]
        challenge = ["transfer-risk"]

        def answer(name, args):
            return AIMessage(content="", tool_calls=[{"name": name, "id": name, "args": args}])

        model = Model(responses=[
            reads(discovery),
            answer("Proposal", {
                "hypothesis": "소량 라벨에서도 전이가 가능하다",
                "remaining_constraint": "장비가 한 종류로 제한된다",
                "minimal_test": "촬영 세션 단위로 나눠 비교한다",
                "success_criterion": "고정 분할에서 기초선보다 Dice가 높다",
                "citations": discovery, "insufficient_evidence": False,
            }),
            reads(challenge),
            answer("Critique", {
                "proceed": False, "objection": "외부 장비 검증 자료는 없다",
                "question_to_resolve": "촬영 세션 사이의 도메인 차이는 어느 정도인가?",
                "citations": challenge, "insufficient_evidence": False,
            }),
        ])
        self.memory.receive(EVENTS[1])
        self.assertTrue(self.memory.prepare(model, "paired-release", "microscopy-study"))
        item = self.memory.opportunities()[0]
        self.assertEqual(item["state"], "challenged")
        traces = item["report"]["traces"]
        self.assertEqual([call["note_id"] for call in traces["discovery"]["tool_calls"]], discovery)
        self.assertEqual([call["note_id"] for call in traces["challenger"]["tool_calls"]], challenge)
        self.assertFalse(self.memory.review("paired-release", "microscopy-study", "accepted", "진행"))
        self.assertTrue(self.memory.review("paired-release", "microscopy-study", "rejected", "자료 부족"))

    @unittest.skipUnless(find_spec("streamlit"), "Streamlit extra unavailable")
    def test_v5_home_accepts_material_without_model(self):
        from streamlit.testing.v1 import AppTest

        with patch.dict("os.environ", {"NEXUS_DATA_DIR": ""}):
            app = AppTest.from_file(str(ROOT / "app.py")).run()
            next(item for item in app.selectbox if item.label == "재생할 자료").select("paired-release")
            next(item for item in app.button if item.label == "자료 접수").click().run()
            self.assertFalse(app.exception)
            self.assertTrue(any("제약 해소 가능성" in item.value for item in app.caption))
