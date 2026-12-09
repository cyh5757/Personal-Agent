import unittest
from importlib.util import find_spec

from research_engineer.deep_master import DeepMaster
from research_engineer.demo import DemoVerifier, demo_context


@unittest.skipUnless(find_spec("deepagents"), "Deep Agents extra is unavailable")
class DeepMasterTests(unittest.TestCase):
    def test_sdk_produces_a_structured_proposal_and_reports_usage(self):
        from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
        from langchain_core.messages import AIMessage

        class ToolCallingModel(FakeMessagesListChatModel):
            def bind_tools(self, tools, **kwargs):
                return self

        response = AIMessage(
            content="",
            tool_calls=[{
                "name": "Proposal",
                "id": "proposal-1",
                "args": {
                    "hypothesis": "Continuous position bias may preserve Dice at higher resolutions.",
                    "evidence": ["arxiv:2111.09883", "demo:baseline-v1"],
                    "steps": ["Run the baseline", "Change only position bias", "Compare Dice"],
                    "evaluation_metrics": ["Dice"],
                    "signals": {
                        "relevance": 0.9, "impact": 0.8, "urgency": 0.8,
                        "novelty": 0.9, "confidence": 0.8,
                    },
                },
            }],
            usage_metadata={"input_tokens": 100, "output_tokens": 40, "total_tokens": 140},
        )
        context = demo_context(public_paper=True)
        proposal = DeepMaster(ToolCallingModel(responses=[response])).propose(context)
        self.assertTrue(DemoVerifier().verify(context, proposal).passed)
        self.assertEqual(proposal.usage["total_tokens"], 140)
