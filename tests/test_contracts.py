import unittest
from datetime import datetime

from research_engineer.agents import AgentConfig
from research_engineer.events import AgentEvent, EventType
from research_engineer.ontology import ObjectType, OntologyObject, OntologyRelation
from research_engineer.policy import Outcome, PolicyConfig, PriorityPolicy, Signals


class ContractTests(unittest.TestCase):
    def test_event_preserves_instruction_and_uses_unique_defaults(self):
        instructions = "  원문을 그대로 보존\n"
        first = AgentEvent(EventType.USER_REQUEST, "cli", original_instruction=instructions)
        second = AgentEvent(EventType.USER_REQUEST, "cli")
        self.assertEqual(first.original_instruction, instructions)
        self.assertNotEqual(first.event_id, second.event_id)
        self.assertIsNot(first.payload, second.payload)
        self.assertIsNotNone(first.created_at.utcoffset())

    def test_invalid_event_rejected(self):
        with self.assertRaises(ValueError):
            AgentEvent(EventType.USER_REQUEST, " ")
        with self.assertRaises(ValueError):
            AgentEvent(EventType.USER_REQUEST, "cli", created_at=datetime(2026, 12, 9))

    def test_relation_checks_endpoint_types(self):
        project = OntologyObject(ObjectType.PROJECT, "Project")
        paper = OntologyObject(ObjectType.PAPER, "Paper")
        self.assertEqual(OntologyRelation(project, paper, "references").target, paper)
        with self.assertRaises(ValueError):
            OntologyRelation(paper, project, "references")
        with self.assertRaises(ValueError):
            OntologyRelation(project, paper, "unknown")

    def test_invalid_configuration_and_signals_rejected(self):
        with self.assertRaises(ValueError):
            PolicyConfig(silent_below=0.9)
        with self.assertRaises(ValueError):
            AgentConfig("openai:test", max_attempts=0)
        with self.assertRaises(ValueError):
            Signals(0, 0, 0, float("nan"), 0)

    def test_policy_thresholds_and_precedence(self):
        policy = PriorityPolicy()
        cases = [
            (1.00, {"prohibited": True, "duplicate": True}, Outcome.REJECT),
            (1.00, {"duplicate": True, "requires_approval": True}, Outcome.SILENT),
            (0.39, {}, Outcome.SILENT),
            (0.40, {}, Outcome.BATCH),
            (0.65, {}, Outcome.NOTIFY),
            (0.80, {}, Outcome.PROPOSE_ACTION),
            (0.80, {"requires_approval": True}, Outcome.APPROVAL),
        ]
        for value, flags, expected in cases:
            with self.subTest(value=value, flags=flags):
                result = policy.evaluate(Signals(value, value, value, value, value), **flags)
                self.assertEqual(result.outcome, expected)
                self.assertEqual(result.score, value)
