"""Offline v4 acceptance tests. Real LangGraph, Deep Agents, JSON workers and wiki renderer."""
from collections import Counter
from contextlib import redirect_stdout
from copy import deepcopy
from importlib.util import find_spec
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from uuid import uuid4

from nexus_resume import wiki, wiki_connections, wiki_corpus, wiki_harness, wiki_queue
from nexus_resume.research_protocol import digest, inventory, read
from test_wiki_growth import TOPIC, discover, paper
from test_wiki_network import sample

ONTOLOGY = dict(categories=["자료 해석", "방법 비교", "논증 검토"],
                concepts=["표본", "평균", "분산", "비교", "모집단", "추정"],
                question="표본의 평균과 분산은 무엇을 설명하는가?")


def publication(i):
    if i < 4:
        doc = paper(i)
        if i == 3:
            # The source names Kim (W1), not Lee (W2), even though W3 cites W2 in the index.
            doc["paragraphs"][0] = "Kim (2020) is discussed. " + doc["paragraphs"][0]
            doc["sha256"] = digest(doc["paragraphs"])
        return doc
    paragraphs = [f"Sample number {i} exhibits variation.", f"We compare {i} group averages."]
    return dict(id=f"acl-2023.fixture.{i}", title=f"Group averages in sample {i}", author=f"J. Author{i}",
                year=2023, doi=f"10.18653/v1/2023.fixture.{i}", source="synthetic",
                url=f"https://example.org/{i}", paragraphs=paragraphs, sha256=digest(paragraphs))


def many_works(uid, *, online, include_overlap):
    assert online and include_overlap and uid == "W1"
    data = sample(1, refs=range(2, 8), citing=range(8, 14), related=range(14, 19))
    for node in data["nodes"]:
        doc = publication(int(node["id"][1:]))
        node.update(doi=doc["doi"], title=doc["title"], year=doc["year"], authors=[doc["author"]])
    return data


def offline_model(events, *, reject_initial=False, same_target=True):
    """Route by request, so thread scheduling cannot change synthetic worker responses."""
    from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
    from langchain_core.messages import AIMessage
    from langchain_core.outputs import ChatGeneration, ChatResult

    def tool(name, args):
        return AIMessage(content="", tool_calls=[dict(name=name, args=args, id=uuid4().hex)])

    def answer(**obj):
        return AIMessage(content=json.dumps(obj, ensure_ascii=False))

    def master(payload, turn):
        if turn in (0, 2):
            return tool("write_todos", dict(todos=[dict(content="표본 비교",
                         status="completed" if turn else "in_progress")]))
        if turn == 1:
            if "choices" in payload:
                if payload["choices"].get("focus"):
                    choices = payload["choices"]
                    selected = choices["read"][:choices["read_limit"]]
                    return tool("plan_branch", dict(follow=[], read=selected,
                                why="표본의 평균을 재검토하는 직접 인용과 후속 검증을 우선합니다."))
                return tool("plan_branch", dict(follow=[payload["choices"]["follow"][0]], read=[],
                                                why="평균 가정을 검토한 피인용 논문을 탐색합니다."))
            return tool("set_ontology", ONTOLOGY)
        if turn == 3:
            return answer(finding="분석 범주를 정했습니다.", limitation="표본 크기", next_test="분산을 비교합니다.")
        raise AssertionError("Unexpected planning turn")

    def worker(name, payload):
        if name == "reader":
            blocks = payload["blocks"]
            return answer(category="자료 해석", concepts=["평균", "표본"], method="표본 통계 비교",
                          thesis="평균과 분산을 대조합니다.", limit="표본 선택",
                          block1=blocks[0][0], claim1="평균의 설명력을 평가합니다.",
                          block2=blocks[-1][0], claim2="표본 내 차이를 확인합니다.")
        if name == "organizer":
            pair = tuple(payload[k]["title"].split()[-1] for k in ("source", "target"))
            kind = "refutes" if pair in (("2", "1"), ("3", "2")) else "complements"
            return answer(kind=kind, left=0, right=0, source_claim="표본 분산을 비교합니다.",
                          target_claim="평균을 비교합니다.", rationale="평균만으로 알 수 없는 분산을 검토합니다.")
        if name == "referee":
            # Deliberately approves a misattribution, to exercise the host's independent check.
            assert all(len(payload[k]["passages"]) == 1 for k in ("source", "target"))
            return answer(accepted=not reject_initial, reason="표본들을 비교했습니다.",
                          challenge="다른 모집단에서는 달라질 수 있습니다.")
        if name in ("voice","warrant"):
            assert "proposal" not in payload
            assert ("passages" in payload["target"]) == (name=="warrant")
            more=dict(target_id=0,target_claim="평균만으로 충분합니다.") if name=="warrant" else {}
            return answer(describes=True,objects=same_target,evidence=False,reason="표본 분산",
                          challenge="다른 집단의 검증 필요",**more)
        if name in ("speaker", "attribution"):
            assert "proposal" not in payload and "decision" not in payload
            assert "Kim (2020)" in payload["source"]["text"]
            return answer(act="refutes", target_id=0 if same_target or name == "speaker" else 1,
                          source_claim="평균만으로는 부족합니다.", target_claim="평균만으로 충분합니다.",
                          reason="선행 논문의 충분성 가정에 이의를 제기했습니다.", limit="표본의 범위가 다릅니다.")
        raise AssertionError("Unexpected worker")

    class Offline(FakeMessagesListChatModel):
        def bind_tools(self, tools, **kwargs):
            return self

        def _generate(self, messages, stop=None, run_manager=None, **kwargs):
            name = kwargs.get("response_format", {}).get("json_schema", {}).get("name", "master")
            payload = json.loads(next(m.content for m in messages if m.type == "human"))
            events.append(name)
            reply = (master(payload, sum(m.type == "ai" for m in messages)) if name == "master"
                     else worker(name, payload))
            return ChatResult(generations=[ChatGeneration(message=reply)])

    return Offline(responses=[])


@unittest.skipUnless(all(find_spec(s) for s in ("deepagents", "langchain_openai", "langgraph")),
                     "Deep Agents SDK required")
class Harness(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(redirect_stdout(StringIO()))
        for module in (wiki, wiki_queue):
            self.enterContext(patch.object(module, "ROOT", self.root))
        for name in ("socket.socket.connect", "nexus_resume.agent.live_model",
                     "nexus_resume.wiki_provider._credential"):
            self.enterContext(patch(name, side_effect=AssertionError("offline test")))
        self.lookup = self.enterContext(patch("nexus_resume.citations.discover", side_effect=discover))
        self.acquire = self.enterContext(patch.object(wiki_harness, "acquire", side_effect=self.get_doc))
        self.events = []
        self.model = offline_model(self.events)
        self.first = self.root / "first"

    @staticmethod
    def get_doc(node, *, online):
        return publication(int(node["id"][1:]))

    def start(self, **options):
        params = dict(model=self.model, online=True, max_expansions=1, neighbors=3, max_rechecks=0)
        return wiki_harness.build("W1", TOPIC, self.first, **{**params, **options})

    def resume(self, folder, **options):
        params = dict(model=self.model, online=True, resume=self.first, max_expansions=0, max_rechecks=0,
                      cached_only=True)
        return wiki_harness.build(None, None, self.root / folder, **{**params, **options})

    def test_graph_plans_reads_and_checks_target_before_publication(self):
        state = self.start()
        self.assertEqual((state["version"], state["mode"]), (4, "test"))
        self.assertEqual([x.args[0] for x in self.lookup.call_args_list], ["W1", "W2"])
        self.assertEqual(Counter(self.events), dict(master=8, reader=3, organizer=3, referee=3))
        self.assertEqual(state["ontology"], ONTOLOGY)
        self.assertIn("[[reading-3]]", state["wiki"]["topics/concept-2.md"])
        self.assertEqual([c["status"] for c in state["coverage"]], ["read"]*3)
        self.assertEqual(state["pair_count"], 3)
        rows = {(r["source"], r["target"]): r for r in state["relations"]}
        self.assertTrue(rows["W2", "W1"]["accepted"])
        self.assertTrue(rows["W3", "W2"]["decision"]["accepted"])
        self.assertFalse(rows["W3", "W2"]["named"])
        self.assertFalse(rows["W3", "W2"]["accepted"])
        self.assertEqual(rows["W3", "W1"]["kind"], "complements")
        self.assertIn("공통 개념", rows["W3", "W1"]["basis"])
        self.assertEqual(wiki.verify(self.first, originals=True), "contested")
        self.assertTrue((self.first / "index.html").is_file())

    def test_frozen_cli_resume_reuses_verified_work_without_any_new_model_calls(self):
        first = self.start(neighbors=0)
        self.assertEqual(len(first["relations"]), 2)
        previous = inventory(self.first)
        self.events.clear()
        self.acquire.reset_mock()
        self.lookup.side_effect = AssertionError("frozen index must be reused")
        with patch("nexus_resume.wiki_provider.provider", return_value=self.model):
            wiki.main(["--resume", str(self.first), "--public-search", "--approve-research-usd-5",
                       "--max-expansions", "0", "--cached-only", "--neighbors", "0", "--max-rechecks", "0"])
        dest, = (self.root / "runs").iterdir()
        new = read(dest / "study.json")
        self.assertEqual(new["runs"][0]["parent_sha256"], digest(first))
        self.assertEqual(new["readers"], first["readers"])
        self.assertEqual(new["relations"], first["relations"])
        self.assertEqual(self.events, [])
        self.assertFalse(any(c.kwargs["online"] for c in self.acquire.call_args_list))
        self.assertEqual(inventory(self.first), previous)
        extra = self.resume("more", neighbors=1)
        self.assertEqual(len(extra["relations"]), 3)
        self.assertEqual(Counter(self.events), {"organizer": 1, "referee": 1})
        with self.assertRaises(ValueError):
            wiki_harness.build(None, "바뀐 연구 질문", self.root / "other", resume=self.first,
                               model=self.model, online=True, max_expansions=0)

    def test_missing_and_mismatched_papers_are_gaps_then_eligible_on_resume(self):
        def interrupted(node, *, online):
            if node["id"] == "W2":
                raise OSError("do not publish the raw exception")
            # The W3 request receives a W2 original, which must fail ID verification.
            return publication(2 if node["id"] == "W3" else 1)
        self.acquire.side_effect = interrupted
        state = self.start()
        self.assertEqual(state["status"], "blocked")
        self.assertEqual([g["id"] for g in state["gaps"]], ["W2", "W3"])
        self.assertNotIn("raw exception", json.dumps(state))
        self.assertEqual(self.events.count("reader"), 1)
        self.acquire.side_effect = self.get_doc
        self.events.clear()
        limited = self.resume("limited", max_reads=1)
        self.assertEqual([c["status"] for c in limited["coverage"]], ["read", "read", "pending"])
        self.assertEqual(self.events.count("reader"), 1)
        self.events.clear()
        recovered = self.resume("full", resume=self.root / "limited")
        self.assertEqual(recovered["gaps"], [])
        self.assertEqual(self.events.count("reader"), 1)
        self.assertEqual(wiki.verify(self.root / "full", originals=True), "contested")

    def test_tamper_even_after_checksum_refresh_and_original_substitution(self):
        first = self.start()
        for mutate in (
            lambda s: s["coverage"].pop(),
            lambda s: s["ontology"]["concepts"].append("새로 만든 개념"),
            lambda s: s["readers"][0]["parts"][0]["answer"].update(claim1="근거 없는 주장"),
            lambda s: s["relations"][0].update(target="W987"),
            lambda s: s["relations"][0]["referee"].update(id=s["relations"][0]["organizer"]["id"]),
            lambda s: s["relations"][0]["decision"].update(reason="검토한 적이 없습니다."),
            lambda s: s["relations"].pop(),
        ):
            with self.subTest(mutation=mutate):
                changed = deepcopy(first)
                mutate(changed)
                (self.first / "study.json").write_text(json.dumps(changed), encoding="utf8")
                (self.first / "checksums.json").write_text(json.dumps(inventory(self.first)), encoding="utf8")
                with self.assertRaises(ValueError):
                    wiki.verify(self.first)
        def altered(node, *, online):
            doc = self.get_doc(node, online=online)
            doc["paragraphs"][0] += " A statement from an unrelated source."
            return doc
        self.acquire.side_effect = altered
        with self.assertRaises(ValueError):
            wiki_harness.verify_harness(first, originals=True)

    def test_more_than_sixteen_papers_and_multiple_comparison_batches(self):
        self.lookup.side_effect = many_works
        state = self.start(max_expansions=0, neighbors=3)
        self.assertEqual(len(state["readings"]), 18)
        self.assertEqual(state["pair_count"], 153)
        self.assertGreater(len(state["relations"]), 36)
        steps = Counter(x["node"] for x in state["trace"])
        self.assertEqual(steps["read"], 2)
        self.assertGreater(steps["challenge"], 1)
        self.assertEqual(self.events.count("reader"), 18)
        self.assertEqual(self.events.count("referee"), len(state["relations"]))
        self.assertEqual(state["pending"], [])
        self.assertEqual(len(wiki_connections.candidates(state, 0)), 17)
        self.assertEqual(wiki.verify(self.first, originals=True), state["status"])

    def test_named_dispute_requires_two_blind_readers_to_choose_the_same_target(self):
        model = offline_model(self.events, reject_initial=True)
        state = self.start(model=model, max_expansions=0, max_rechecks=1)
        row, = state["relations"]
        self.assertTrue(row["previous"]["speaker_agreement"])
        self.assertEqual(row["act_audit"]["acts"],["문헌 소개","전제·추론에 직접 이의"])
        self.assertTrue(row["accepted"])
        self.assertTrue(row["previous"]["accepted"])
        self.assertFalse(row["previous"]["previous"]["accepted"])
        self.assertEqual(Counter(self.events), {"reader": 2, "master": 4, "organizer": 2, "referee": 2,
                                               "speaker": 1, "attribution": 1,"voice":1,"warrant":1})
        self.assertEqual(wiki.verify(self.first, originals=True), "reviewed")
        changed = deepcopy(state)
        changed["relations"][0]["previous"]["coding"][1]["answer"]["target_id"] = 1
        with self.assertRaises(ValueError):
            wiki_harness.verify_harness(changed)

    def test_agreement_on_a_label_alone_cannot_settle_the_dispute(self):
        model = offline_model(self.events, reject_initial=True, same_target=False)
        state = self.start(model=model, max_expansions=0, max_rechecks=1)
        row, = state["relations"]
        self.assertEqual([c["answer"]["act"] for c in row["coding"]], ["refutes", "refutes"])
        self.assertFalse(row["accepted"])
        self.assertFalse(row.get("speaker_agreement"))
        self.assertEqual(wiki.verify(self.first, originals=True), "blocked")

    def test_worker_retry_and_budget_stop_without_publishing_private_errors(self):
        attempted = Counter()
        def worker(i):
            attempted[i] += 1
            if i == 0 and attempted[i] == 1:
                raise ValueError("transient")
            if i == 1:
                raise PermissionError("private")
            return "complete"
        result = wiki_queue.pool(self.model, range(3), worker, "독해", threads=1)
        self.assertEqual(attempted, {0: 2, 1: 1})
        self.assertEqual(result[0], ("complete", ""))
        self.assertIsNone(result[1][0])
        self.assertIsNone(result[2][0])
        self.assertNotIn("private", str(result))

    def test_chunk_boundaries_cover_every_page_once_including_the_appendix(self):
        doc = dict(publication(1), first_page=17, paragraphs=[
            ("A representative group. " * 200).strip(), "Second page.", "Appendix and references."])
        pieces = wiki_corpus.chunks(doc, 1600)
        self.assertGreater(len(pieces), 2)
        self.assertEqual([i for part in pieces for i in part], list(range(1, 1+sum(map(len, pieces)))))
        for page, original in enumerate(doc["paragraphs"], 17):
            self.assertEqual("".join(t for piece in pieces for u, t in piece.values() if u == page), original)

    def test_unapproved_and_invalid_runs_stop_before_any_public_lookup(self):
        for params in (dict(model=None), dict(online=False), dict(online=1)):
            with self.assertRaises(PermissionError):
                self.start(**params)
        for params in (dict(max_expansions=-1), dict(neighbors=13), dict(max_reads=151), dict(cached_only=True)):
            with self.assertRaises(ValueError):
                self.start(**params)
        self.assertEqual(self.events, [])
        self.lookup.assert_not_called()
        self.assertFalse(self.first.exists())
