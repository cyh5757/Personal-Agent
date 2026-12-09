import json
import subprocess
import sys
import unittest
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from research_engineer.nexus.reproduction import Reproduction


ROOT = Path(__file__).resolve().parents[1]


class ReproductionTests(unittest.TestCase):
    def test_frozen_package_runs_offline_and_correction_withdraws_it(self):
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            workflow = Reproduction(folder / "test.sqlite3", ROOT / "fixtures/reproduction")
            self.assertEqual(workflow.receive("encoder"), "observe")
            self.assertIsNone(workflow.result())
            self.assertEqual(workflow.receive("split"), "prepared")
            result = workflow.result()["result"]
            self.assertEqual(result["test_count"], 3)
            self.assertGreater(result["otsu_dice"], result["fixed_dice"])
            package = folder / "package.zip"
            package.write_bytes(workflow.package())
            with ZipFile(package) as archive:
                archive.extractall(folder)
            command = [sys.executable, str(folder / "evaluate.py")]
            independently_run = json.loads(subprocess.check_output(command, text=True))
            self.assertEqual(independently_run, result)
            (folder / "dataset.json").write_text("{}", encoding="utf-8")
            changed = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(changed.returncode, 0)
            self.assertIn("Checksum mismatch", changed.stderr)
            self.assertEqual(workflow.receive("split"), "duplicate")
            self.assertEqual(workflow.receive("correction"), "withdrawn")
            self.assertIsNone(workflow.result())
            self.assertIn("Acquisition-group leakage", workflow.ledger()[0]["reason"])
            with self.assertRaises(ValueError):
                workflow.package()

    def test_correction_before_original_cannot_revoke_future_package(self):
        with TemporaryDirectory() as directory:
            workflow = Reproduction(Path(directory) / "test.sqlite3", ROOT / "fixtures/reproduction")
            with self.assertRaises(ValueError):
                workflow.receive("correction")
            self.assertEqual(workflow.receive("split"), "prepared")
            self.assertIsNotNone(workflow.result())

    @unittest.skipUnless(find_spec("deepagents"), "Deep Agents extra unavailable")
    def test_model_review_reads_failure_protocol_and_cpu_result(self):
        from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
        from langchain_core.messages import AIMessage

        class Model(FakeMessagesListChatModel):
            def bind_tools(self, tools, **kwargs):
                return self

        ids = ["goal", "past-failure", "release", "measurement"]
        model = Model(responses=[
            AIMessage(content="", tool_calls=[
                {"name": "read_note", "id": key, "args": {"note_id": key}} for key in ids
            ]),
            AIMessage(content="", tool_calls=[{
                "name": "ReproductionReview", "id": "review", "args": {
                    "next_step": "python evaluate.py", "stop_condition": "촬영 그룹이 겹치면 중단",
                    "limitation": "합성 데이터에 한정", "citations": ids, "insufficient_evidence": False,
                },
            }]),
        ])
        with TemporaryDirectory() as directory:
            workflow = Reproduction(Path(directory) / "test.sqlite3", ROOT / "fixtures/reproduction")
            workflow.receive("split")
            self.assertTrue(workflow.model_review(model))
            self.assertEqual([call["note_id"] for call in workflow.ledger()[0]["trace"]["tool_calls"]], ids)
