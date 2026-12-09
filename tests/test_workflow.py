import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from research_engineer.agents import Verification
from research_engineer.demo import DemoMaster, DemoVerifier, demo_context
from research_engineer.policy import Outcome, PriorityPolicy
from research_engineer.workflow import ResearchWorkflow


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.database = Path(directory.name) / "research.sqlite3"
        self.master = Mock(wraps=DemoMaster())
        self.verifier = Mock(wraps=DemoVerifier())
        self.workflow = ResearchWorkflow(self.database, self.master, self.verifier, PriorityPolicy())

    def test_restart_preserves_approval_and_suppresses_duplicate_paper(self):
        context = demo_context()
        first = self.workflow.process(context)
        self.assertEqual(first["outcome"], Outcome.APPROVAL)
        self.assertEqual(first["approval"], "pending")
        restarted = ResearchWorkflow(self.database, self.master, self.verifier, PriorityPolicy())
        self.assertEqual(restarted.review(first["id"], approve=True), "approved")
        replay = restarted.process(context)
        self.assertEqual(replay["id"], first["id"])
        self.assertEqual(replay["approval"], "approved")
        duplicate = restarted.process(demo_context())
        self.assertEqual(duplicate["outcome"], Outcome.SILENT)
        self.assertIsNone(duplicate["approval"])
        recent = restarted.history(limit=2)
        self.assertEqual([item["id"] for item in recent], [duplicate["id"], first["id"]])
        self.assertEqual(recent[1]["approval"], "approved")
        self.assertEqual(recent[1]["event"]["payload"]["paper_id"], "demo:local-attention")
        self.assertEqual(restarted.history(limit=1), recent[:1])
        with self.assertRaises(ValueError):
            restarted.history(limit=0)
        self.master.propose.assert_called_once()
        with self.assertRaises(ValueError):
            restarted.review(first["id"], approve=False)

    def test_failed_verification_cannot_be_approved(self):
        self.verifier.verify.return_value = Verification(False, ("Missing evidence",))
        result = self.workflow.process(demo_context())
        self.assertEqual(result["outcome"], Outcome.REJECT)
        with self.assertRaises(ValueError):
            self.workflow.review(result["id"], approve=True)
