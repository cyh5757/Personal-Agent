"""Small adversarial grounding and follow-up checks with no provider or external calls."""
from unittest import TestCase
from unittest.mock import patch
from pathlib import Path

from nexus_resume import wiki_web as web, wiki_chat as chat


def snapshot():
    notes = [dict(linked_work="W1", title="Seed", thesis="번역 병렬화", points=[
        dict(claim="순차 연산 O(1)", url="https://example.org/p1", label="6쪽")]),
        dict(linked_work="W2", title="Other", thesis="다른 연구", points=[
        dict(claim="병렬 학습의 번역 품질과 성능에 대한 실험 결과를 알려줘",
             url="https://example.org/p2", label="2쪽")])]
    nodes = [dict(id=n["linked_work"], title=n["title"]) for n in notes]
    pair = dict(accepted=True, source="W2", target="W1", kind="supports", rationale="두 결과의 공통점",
                expanded_points=dict(source=notes[1]["points"][0], target=notes[0]["points"][0]))
    return dict(nodes=nodes, readings=notes, relations=[pair], status="done")


class Search(TestCase):
    def test_greetings_unknown_terms_selected_paper_and_direction(self):
        s=snapshot()
        with patch.object(chat,"structured") as call:
            for q in ("안녕","안녕하세요!","hello","감사합니다","망고스틴"):
                self.assertFalse(chat.respond(s,q,model=object())["sources"])
            call.assert_not_called()
        self.assertIn("안녕",chat.respond(s,"안녕")["answer"])
        self.assertIn("다른 연구",chat.respond(s,"핵심 기여",focus="W2")["answer"])
        s["edges"]=[dict(kind="cites",source="W2",target="W1")]
        self.assertIn("선행",chat.respond(s,"인용 흐름",focus="W2")["papers"][0]["label"])
        self.assertIn("인용한 연구",chat.respond(s,"인용 흐름")["papers"][0]["label"])

    def test_seed_question_never_substitutes_a_better_keyword_match(self):
        s = snapshot()
        q = "기준 논문에서 병렬 학습과 번역 성능을 뒷받침하는 실험 결과를 알려줘"
        result = chat.respond(s, q)
        self.assertEqual([r["id"] for r in result["sources"]], ["W1"])
        s["readings"].pop(0)
        self.assertFalse(chat.respond(s, q)["sources"])

    def test_held_is_not_support_and_no_call_without_evidence(self):
        s = snapshot()
        self.assertEqual(len(chat.respond(s, "지지 논문")["sources"]), 2)
        s["relations"][0]["accepted"] = False
        with patch.object(chat, "structured") as call:
            self.assertFalse(chat.respond(s, "지지 논문", model=object())["sources"])
            call.assert_not_called()

    def test_out_of_bounds_one_sided_and_malformed_citations_fall_back(self):
        for indices in ([77], [1], [False], []):
            with self.subTest(indices=indices), patch.object(chat, "structured", return_value=(
                    dict(statements=[dict(text="확정했다", cites=indices)]), {})):
                result = chat.respond(snapshot(), "지지 논문", model=object())
                self.assertFalse(result["model"])
                self.assertNotIn("확정했다", result["answer"])

    def test_valid_citations_are_renumbered_with_sources(self):
        row = dict(text="두 주장이 같은 방향입니다.", cites=[2, 1])
        with patch.object(chat, "structured", return_value=(dict(statements=[row]), {})):
            result = chat.respond(snapshot(), "지지 관계", model=object())
            self.assertTrue(result["model"])
            self.assertEqual([p["id"] for p in result["sources"]], ["W1", "W2"])
            self.assertIn("[1][2]", result["answer"])

    def test_unread_options_and_changes_use_evidence_not_edge_count(self):
        s = snapshot()
        prior = dict(readings=s["readings"][:1], relations=[])
        s["graph"] = dict(seed="W1", nodes=s["nodes"] + [dict(id="W3", title="Follow-up")],
                          edges=[dict(source="W3", target="W1", kind="cites")])
        s["focus"] = dict(why="비교", selected=["W2"])
        s["coverage"] = [dict(id="W1", status="read", edition="PDF"),
                         dict(id="W3", status="pending", edition="PDF"),
                         dict(id="W4", status="failed", edition="")]
        step = web.reading_steps(s, Path("parent"), prior, 2)
        self.assertEqual([n["id"] for n in step["options"]], ["W3"])
        self.assertEqual((step["prior"], step["added"], step["round"]), (1, 1, 2))
        self.assertIn("동의 1쌍", step["change"])
        self.assertEqual(step["previous"], "/result/parent/index.html")
