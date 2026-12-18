"""End-to-end tests of iterative LangGraph editions, entirely on synthetic data."""
from contextlib import redirect_stdout
from importlib.util import find_spec
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from uuid import uuid4

from nexus_resume import wiki, wiki_growth
from nexus_resume.research_protocol import digest, inventory, read
from test_wiki_network import sample


TOPIC = "표본 평균만으로 집단 간 차이를 설명할 수 있는가?"
AUTHORS = ["Ji Kim", "Min Lee", "Sun Park", "Alex Chan"]
ANCHORS = [
    "A group average is sufficient",
    "Paired samples contradict the sufficiency assumption",
    "The new sample reveals considerable variation",
]


def discover(uid, *, online, include_overlap):
    """Each inquiry reveals one more citing work: W1 <- W2 <- W3 <- W4."""
    if online is not True or include_overlap is not True:
        raise AssertionError("Expected explicit OpenAlex lookup with overlap checking")
    i = int(uid[1:])
    response = sample(i, refs=[i-1] if i > 1 else [], citing=[i+1] if i < 4 else [])
    for node in response["nodes"]:
        n = int(node["id"][1:])
        node.update(doi=f"10.18653/v1/{2019+n}.fixture.{n}", year=2019+n,
                    authors=[AUTHORS[n-1]], title=f"Group averages in sample {n}")
    return response


def paper(i):
    # W2 explicitly challenges W1. W3 cites W2, but the selected passage does
    # not name W2 or target its argument. The model will call both refutations.
    prefix = "Kim (2020) relies on group averages. " if i == 2 else ""
    paragraphs = [prefix + ANCHORS[i-1] + ".", f"Variation remains within each category in sample {i}."]
    return dict(id=f"acl-{2019+i}.fixture.{i}", title=f"Group averages in sample {i}", author=AUTHORS[i-1],
                year=2019+i, doi=f"10.18653/v1/{2019+i}.fixture.{i}", source="synthetic",
                url=f"https://example.org/{i}", paragraphs=paragraphs, sha256=digest(paragraphs))


def simulated_model(scenario="three"):
    from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
    from langchain_core.messages import AIMessage

    class Offline(FakeMessagesListChatModel):
        def bind_tools(self, tools, **kwargs):
            return self

    def call(name, **args):
        return AIMessage(content="", tool_calls=[dict(name=name, args=args, id=uuid4().hex)])

    def answer(**args):
        return AIMessage(content=json.dumps(args))

    def plan(follow, readings):
        return [
            call("write_todos", todos=[dict(content="검토할 연구 선택", status="in_progress")]),
            call("plan_branch", follow=follow, read=readings, why="평균의 한계를 다룬 후속 연구를 확인합니다."),
            call("write_todos", todos=[dict(content="검토할 연구 선택", status="completed")]),
            answer(finding="검토 후보를 정했습니다.", limitation="소규모 표본", next_test="집단별 비교"),
        ]

    def reading(i):
        return answer(method="표본 비교", thesis=f"표본 {i}의 평균 분석", limit="표본 구성 차이",
                      unit1=1, anchor1=ANCHORS[i-1], claim1="표본 평균의 설명력",
                      unit2=2, anchor2="Variation remains within each category", claim2="집단 내 분산")

    def challenge():
        return [
            answer(kind="refutes", source_point=0, target_point=0, rationale="선행 연구의 평균 충분성 가정에 반박합니다."),
            call("inspect_passages"), call("inspect_proposal"),
            answer(accepted=True, reason="가정을 비판합니다.", challenge="다른 모집단에서는 결과가 달라질 수 있습니다."),
        ]

    if scenario == "missing":
        return Offline(responses=[*plan([], ["W1", "W2"]), reading(1)])
    if scenario == "retry":
        return Offline(responses=[*plan([], ["W2"]), reading(2), *challenge()])
    if scenario == "interrupted":
        return Offline(responses=[*plan([], ["W1", "W2"]), reading(1), reading(2)])
    if scenario == "review":
        return Offline(responses=challenge())
    return Offline(responses=[*plan(["W2"], ["W1", "W2"]), reading(1), reading(2), *challenge(),
                              *plan([], ["W3"]), reading(3), *challenge()])


@unittest.skipUnless(find_spec("langgraph"), "LangGraph required")
class WikiGrowth(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(redirect_stdout(StringIO()))
        self.lookup = self.enterContext(patch("nexus_resume.citations.discover", side_effect=discover))
        self.enterContext(patch("nexus_resume.agent.live_model", side_effect=AssertionError("no paid calls")))

    def test_local_editions_and_resume_preserve_the_original(self):
        folder = self.root / "original"
        state = wiki_growth.build("W1", TOPIC, folder, online=True, max_depth=2, max_expansions=4)
        self.assertEqual(state["status"], "metadata")
        self.assertEqual(state["graph"]["expanded"], ["W1", "W2"])
        self.assertEqual([n["depth"] for n in state["graph"]["nodes"]], [0, 1, 2])
        self.assertEqual(state["readings"], [])
        self.assertEqual(state["relations"], [])
        self.assertEqual(wiki.verify(folder), "metadata")
        checkpoint = folder / "editions" / "001"
        self.assertEqual(wiki.verify(checkpoint), "metadata")
        parent = read(checkpoint / "study.json")
        before = inventory(folder)
        dest = self.root / "resumed"
        extended = wiki_growth.build(None, None, dest, online=True, resume=checkpoint, max_depth=4, max_expansions=1)
        self.assertEqual(inventory(folder), before)
        self.assertEqual(extended["graph"]["history"][:2], parent["graph"]["history"])
        self.assertEqual(extended["runs"][1]["parent_sha256"], digest(parent))
        self.assertEqual(extended["graph"]["expanded"], ["W1", "W2", "W3"])
        self.assertEqual(extended["graph"]["nodes"][-1]["depth"], 3)
        self.assertEqual([c.args[0] for c in self.lookup.call_args_list], ["W1", "W2", "W3"])
        self.lookup.side_effect = AssertionError("verification must be offline")
        self.assertEqual(wiki.verify(dest / "editions" / "002"), "metadata")
        self.assertEqual(wiki.verify(dest), "metadata")
        with self.assertRaises(ValueError):
            wiki_growth.build(None, "다른 질문", self.root / "changed", online=True, resume=dest)

    def test_rehashed_tampering_fails_verification_and_resume(self):
        folder = self.root / "wiki"
        state = wiki_growth.build("W1", TOPIC, folder, online=True, max_depth=3)
        self.assertEqual(len(state["rounds"]), 2)
        self.lookup.side_effect = AssertionError("reject changes before lookup")
        for mutate in [
            lambda s: s["graph"]["nodes"][-1].update(depth=1),
            lambda s: s["graph"]["edges"][-1].update(proof="forged reference"),
            lambda s: s["rounds"][0]["route"].update(follow=["W3"]),
            lambda s: s["runs"][0].update(max_expansions=1),
        ]:
            with self.subTest(mutation=mutate):
                changed = json.loads(json.dumps(state))
                mutate(changed)
                (folder / "study.json").write_text(json.dumps(changed), encoding="utf8")
                (folder / "checksums.json").write_text(json.dumps(inventory(folder)), encoding="utf8")
                with self.assertRaises(ValueError):
                    wiki.verify(folder)
                with self.assertRaises(ValueError):
                    wiki_growth.build(None, None, self.root / "bad", resume=folder, online=True)
                self.assertFalse((self.root / "bad").exists())

    def test_authorization_and_limits_precede_discovery(self):
        folder = self.root / "wiki"
        with self.assertRaises(PermissionError):
            wiki_growth.build("W1", TOPIC, folder, online=1)
        for bad in [dict(max_depth=7), dict(max_reads=True), dict(max_expansions=21)]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                wiki_growth.build("W1", TOPIC, folder, online=True, **bad)
        self.lookup.assert_not_called()
        self.assertFalse(folder.exists())

    @unittest.skipUnless(find_spec("deepagents") and find_spec("langchain_openai"), "Deep Agents SDK required")
    def test_failed_reader_counts_against_limit_and_requires_explicit_retry(self):
        folder = self.root / "missing"
        with patch("nexus_resume.wiki_growth.fetch_work", side_effect=[paper(1), OSError("private detail")]):
            state = wiki_growth.build("W1", TOPIC, folder, model=simulated_model("missing"), online=True,
                                      max_depth=1, max_reads=2)
        self.assertEqual(state["status"], "blocked")
        self.assertEqual([r["id"] for r in state["gaps"]], ["W2"])
        self.assertNotIn("private detail", json.dumps(state))
        self.lookup.side_effect = AssertionError("already resolved")
        with patch("nexus_resume.wiki_growth.fetch_work", side_effect=AssertionError("no automatic retry")):
            unchanged = wiki_growth.build(None, None, self.root / "unchanged", resume=folder,
                                          model=simulated_model("retry"), online=True, max_depth=1)
        self.assertEqual(unchanged["rounds"], state["rounds"])
        dest = self.root / "recovered"
        with patch("nexus_resume.wiki_growth.fetch_work", return_value=paper(2)) as fetch, \
                patch("nexus_resume.wiki_read.fetch", side_effect=lambda uid, **kw: paper(int(uid[-1]))):
            resumed = wiki_growth.build(None, None, dest, resume=folder, retry_gaps=True,
                                        model=simulated_model("retry"), online=True, max_depth=1, max_reads=1)
            self.assertEqual(fetch.call_count, 1)
            self.assertEqual(fetch.call_args.args[0]["id"], "W2")
            self.assertEqual(resumed["gaps"], [])
            self.assertEqual(wiki.verify(dest, originals=True), "reviewed")

    @unittest.skipUnless(find_spec("deepagents") and find_spec("langchain_openai"), "Deep Agents SDK required")
    def test_budget_interruption_preserves_evidence_and_retries_only_the_unfinished_review(self):
        folder = self.root / "interrupted"
        with patch("nexus_resume.wiki_growth.fetch_work", side_effect=[paper(1), paper(2)]), \
                patch("nexus_resume.wiki_growth.assess", side_effect=PermissionError("budget exhausted")):
            state = wiki_growth.build("W1", TOPIC, folder, model=simulated_model("interrupted"),
                                      online=True, max_depth=1, max_reads=2)
        self.assertEqual(wiki.verify(folder), "blocked")
        self.assertIn("비용", state["stop_reason"])
        self.assertEqual(len(state["readings"]), 2)
        self.assertFalse(state["relations"])
        self.lookup.side_effect = AssertionError("already resolved")
        dest = self.root / "reviewed"
        with patch("nexus_resume.wiki_growth.fetch_work", side_effect=AssertionError("already read")), \
                patch("nexus_resume.wiki_read.fetch", side_effect=lambda uid, **kw: paper(int(uid[-1]))):
            resumed = wiki_growth.build(None, None, dest, resume=folder, model=simulated_model("review"),
                                        online=True, max_depth=1)
            self.assertEqual(resumed["readers"], state["readers"])
            self.assertEqual(wiki.verify(dest, originals=True), "reviewed")

    @unittest.skipUnless(find_spec("deepagents") and find_spec("langchain_openai"), "Deep Agents SDK required")
    def test_three_readers_and_independent_reviews_do_not_infer_refutation_from_a_citation(self):
        folder = self.root / "research"
        docs = {doc["id"]: doc for doc in map(paper, (1, 2, 3))}

        def cached(uid, *, online):
            self.assertIs(online, False)
            return docs[uid]

        with patch("nexus_resume.wiki_growth.fetch_work", side_effect=lambda n, **kw: paper(int(n["id"][1:]))), \
                patch("nexus_resume.wiki_read.fetch", side_effect=cached):
            state = wiki_growth.build("W1", TOPIC, folder, model=simulated_model(), online=True,
                                      max_depth=2, max_reads=3, max_expansions=1)
            self.lookup.side_effect = AssertionError("verification must be offline")
            self.assertEqual([n["linked_work"] for n in state["readings"]], ["W1", "W2", "W3"])
            self.assertEqual([r["totals"]["reads"] for r in state["rounds"]], [2, 3])
            self.assertEqual(wiki.verify(folder / "editions" / "001", originals=True), "reviewed")
            self.assertEqual(wiki.verify(folder / "editions" / "002", originals=True), "contested")
            self.assertEqual(wiki.verify(folder, originals=True), "contested")
            self.assertEqual(state["human_review"], "pending")
            first, second = state["relations"]
            self.assertEqual([(r["source"], r["target"]) for r in state["relations"]],
                             [("W2", "W1"), ("W3", "W2")])
            self.assertTrue(first["cited"] and first["named"] and first["accepted"])
            self.assertTrue(second["decision"]["accepted"] and second["cited"])
            self.assertFalse(second["named"])
            self.assertFalse(second["accepted"])
            ids = [r["id"] for r in state["readers"]]
            ids += [r["agent"]["contexts"][0]["id"] for r in state["rounds"]]
            for relation in state["relations"]:
                ids.extend([relation["organizer"]["id"], relation["audit"]["contexts"][0]["id"]])
                self.assertEqual([a["tool"] for a in relation["audit"]["calls"]],
                                 ["inspect_passages", "inspect_proposal"])
            self.assertEqual(len(set(ids)), 9)
            docs[paper(3)["id"]]["paragraphs"][0] = "Changed evidence"
            with self.assertRaises(ValueError):
                wiki.verify(folder, originals=True)
