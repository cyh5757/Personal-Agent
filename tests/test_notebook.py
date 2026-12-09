import unittest
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from research_engineer.nexus.notebook import Note, Notebook
from research_engineer.nexus.notebook_agent import ask_notebook


class NotebookTests(unittest.TestCase):
    def test_note_edit_and_links_persist(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "test.sqlite3"
            notebook = Notebook(path)
            project = notebook.save("프로젝트", "지연시간 개선", [], shareable=False)
            finding = notebook.save("측정", "160ms", [project], shareable=True)
            notebook.save("정정", "90ms", [project], shareable=False, note_id=finding)
            saved = Notebook(path).notes()[finding]
            self.assertEqual((saved.title, saved.body, saved.links), ("정정", "90ms", (project,)))
            self.assertFalse(saved.shareable)

    @unittest.skipUnless(find_spec("deepagents"), "Deep Agents extra is unavailable")
    def test_deep_agent_reads_links_and_cites_only_visible_notes(self):
        from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
        from langchain_core.messages import AIMessage, ToolMessage

        calls = []
        tool_results = {}

        class Model(FakeMessagesListChatModel):
            def bind_tools(self, tools, **kwargs):
                calls.extend(getattr(tool, "name", "") for tool in tools)
                return self

            def _generate(self, messages, **kwargs):
                tool_results.update(
                    (message.tool_call_id, message.content) for message in messages
                    if isinstance(message, ToolMessage)
                )
                return super()._generate(messages, **kwargs)

        def tool(name, key, args):
            return AIMessage(content="", tool_calls=[{"name": name, "id": key, "args": args}])

        notes = {
            "measurement": Note("measurement", "초기 측정", "160ms", ("correction", "private"), True),
            "correction": Note("correction", "정정", "90ms", shareable=True),
            "private": Note("private", "비공개 제목", "비공개 본문"),
        }
        model = Model(responses=[
            tool("read_note", "read-initial", {"note_id": "measurement"}),
            tool("read_note", "read-private", {"note_id": "private"}),
            tool("read_note", "read-correction", {"note_id": "correction"}),
            tool("NotebookAnswer", "answer", {
                "answer": "160ms에서 90ms로 정정되었습니다.",
                "citations": ["measurement", "correction"],
                "insufficient_evidence": False,
            }),
        ])
        answer = ask_notebook(model, notes, "정정 후 얼마였어?", "measurement")
        self.assertEqual(answer.citations, ["measurement", "correction"])
        self.assertIn("correction", tool_results["read-initial"])
        self.assertNotIn("private", tool_results["read-initial"])
        self.assertIn("unavailable", tool_results["read-private"])
        self.assertIn("90ms", tool_results["read-correction"])
        self.assertTrue({"find_notes", "read_note"}.issubset(calls))
        self.assertNotIn("task", calls)
        self.assertNotIn("read_file", calls)

    @unittest.skipUnless(find_spec("streamlit"), "Streamlit is unavailable")
    def test_web_app_opens_linked_sample_note(self):
        from streamlit.testing.v1 import AppTest

        entrypoint = Path(__file__).resolve().parents[1] / "app.py"
        with patch.dict("os.environ", {"NEXUS_DATA_DIR": ""}):
            app = AppTest.from_file(str(entrypoint)).run()
            self.assertFalse(app.exception)
            next(button for button in app.button if button.label == "샘플 연구 불러오기").click().run()
            self.assertFalse(app.exception)
            selector = next(widget for widget in app.selectbox if widget.label == "열어 볼 노트")
            self.assertTrue(selector.value.endswith("-Project"))
            goal = next(button for button in app.button if button.label.startswith("컨베이어에서"))
            goal.click().run()
            self.assertFalse(app.exception)
            selector = next(widget for widget in app.selectbox if widget.label == "열어 볼 노트")
            self.assertTrue(selector.value.endswith("-Goal"))
