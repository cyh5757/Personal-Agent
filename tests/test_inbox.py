import unittest
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from research_engineer.nexus.inbox import ResearchInbox
from research_engineer.nexus.notebook_agent import NotebookAnswer


ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "fixtures" / "parcel-label-replay.json"


class InboxTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "work.sqlite3"
        self.inbox = ResearchInbox(self.path)
        self.project, self.events = self.inbox.bootstrap(FIXTURE)

    def test_new_event_prepares_once_and_duplicate_stays_silent(self):
        model = object()
        with patch("research_engineer.nexus.inbox.prepare_report") as prepare:
            prepare.return_value = NotebookAnswer("조사 브리핑", [], False), {"tool_calls": []}
            self.assertEqual(self.inbox.receive(self.events[2], model=model)["action"], "notify")
            self.assertEqual(self.inbox.receive(self.events[3], model=model)["action"], "silent")
            prepare.assert_called_once()
        self.assertEqual(self.inbox.current(self.project)[1]["brief"]["kind"], "deepagents")
        self.assertEqual([item["action"] for item in self.inbox.activity(self.project)],
                         ["silent", "deepagents_briefing", "notify"])

    def test_focus_reject_and_correction_block_stale_approval(self):
        first = self.inbox.receive(self.events[2], focus_mode=True)
        self.assertEqual(first["action"], "prepare")
        self.inbox.review(self.project, first["event_id"], approve=False)
        restarted = ResearchInbox(self.path)
        self.assertEqual(restarted.current(self.project)[1]["status"], "rejected")
        with self.assertRaises(ValueError):
            restarted.review(self.project, first["event_id"], approve=True)
        restarted.receive(self.events[4])
        snapshot, investigation = restarted.current(self.project)
        self.assertEqual(snapshot["status"], "met")
        self.assertIsNone(investigation)
        with self.assertRaises(ValueError):
            restarted.review(self.project, first["event_id"], approve=True)

    def test_model_error_preserves_offline_brief(self):
        with patch("research_engineer.nexus.inbox.prepare_report", Mock(side_effect=RuntimeError)):
            self.inbox.receive(self.events[2], model=object())
        self.assertEqual(self.inbox.current(self.project)[1]["brief"]["kind"], "rule")
        self.assertEqual(self.inbox.activity(self.project)[0]["action"], "briefing_failed")

    @unittest.skipUnless(find_spec("streamlit"), "Streamlit is unavailable")
    def test_workspace_runs_sample_approval_and_duplicate_without_api_key(self):
        from streamlit.testing.v1 import AppTest

        with patch.dict("os.environ", {"NEXUS_DATA_DIR": ""}):
            app = AppTest.from_file(str(ROOT / "app.py")).run()
            self.assertFalse(app.exception)
            next(btn for btn in app.button if btn.label.startswith("샘플 측정 접수")).click().run()
            self.assertFalse(app.exception)
            next(btn for btn in app.button if btn.label == "조사 계획 확정").click().run()
            self.assertFalse(app.exception)
            self.assertTrue(any("확정했습니다" in item.value for item in app.success))
            next(btn for btn in app.button if btn.label == "같은 이벤트 다시 보내기").click().run()
            self.assertFalse(app.exception)
            self.assertTrue(any(item.label == "중복 이벤트 · 침묵" for item in app.expander))
            next(btn for btn in app.button if btn.label.startswith("정정본 접수")).click().run()
            self.assertFalse(app.exception)
            self.assertTrue(any(item.label == "근거 변경 · 이전 조사 무효화" for item in app.expander))

    @unittest.skipUnless(find_spec("streamlit"), "Streamlit is unavailable")
    def test_local_workspace_accepts_its_own_project_and_measurement(self):
        from streamlit.testing.v1 import AppTest

        with TemporaryDirectory() as path, patch.dict("os.environ", {"NEXUS_DATA_DIR": path}):
            app = AppTest.from_file(str(ROOT / "app.py")).run()
            next(widget for widget in app.selectbox if widget.label == "프로젝트").select("personal").run()
            fields = {
                "프로젝트 이름": "야간 물류", "연구 목표": "p95 지연 목표 유지",
                "모델 또는 파이프라인 버전": "v2", "데이터셋 버전": "validation-2",
                "측정 장비": "local", "입력 크기 또는 단위": "640x640",
            }
            for item in app.text_input:
                if item.label in fields:
                    item.set_value(fields[item.label])
            next(btn for btn in app.button if btn.label == "프로젝트 만들기").click().run()
            self.assertFalse(app.exception)
            for item in app.text_input:
                if item.label in {"실험 이름", "커밋 또는 빌드 식별자"}:
                    item.set_value("manual-test")
            next(btn for btn in app.button if btn.label == "새 측정 접수").click().run()
            self.assertFalse(app.exception)
            self.assertTrue(any(item.label == "목표 초과 감지" for item in app.expander))
