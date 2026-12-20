"""Attachment assessment uses two isolated, metered contexts and host-owned citations."""
from copy import deepcopy
from importlib.util import find_spec
import json
import unittest
from unittest.mock import patch

from nexus_resume import wiki_fit as fit
from nexus_resume.research_protocol import digest


QUESTION = "반복 측정이 표본 평균의 해석을 어떻게 바꾸는가?"
SEED = dict(id="W1", title="Repeated measurements and sampling")
NOTE = dict(linked_work="W1", title=SEED["title"], points=[
    dict(url="https://example.org/seed", label="기준 논문 3쪽", claim="반복 측정 자료에서 집단별 평균을 비교했다.")])
OTHER = dict(linked_work="W2", title="Other topics", points=[
    dict(url="https://example.org/other", label="5쪽", claim="이차 자료를 분석했다.")])
PAGES = ["Independent measurements across four groups were evaluated.",
         "A repeated measure changed the sample average in one group.",
         "Appendix: all unavailable observations were excluded."]
DOC = dict(title="Comparison under repeated sampling", linked_work="W8", id="upload-demo",
           url="https://example.org/article", pdf_url="https://example.org/article.pdf", paragraphs=PAGES)
STRUCTURED = fit.providers.structured


class Fit(unittest.TestCase):
    def test_blind_review_uses_original_text_locations_and_separate_pair_indices(self):
        self.run_fit()
        pairs=self.calls[-1][1]["pairs"]
        self.assertEqual([p["index"] for p in pairs],[1])
        for pair in pairs:
            self.assertTrue(1<=len(pair["anchors"])<=3)
            for anchor in pair["anchors"]:
                fit._anchor(anchor,pair["text"])
            self.assertNotIn("verdict",pair)

    def setUp(self):
        self.enterContext(patch("socket.socket.connect", side_effect=AssertionError("offline only")))
        self.enterContext(patch.object(fit.providers, "_credential", side_effect=AssertionError("no key")))
        self.enterContext(patch.object(fit.providers, "structured", side_effect=self.worker))
        self.calls, self.events = [], []
        self.reader = dict(block=2, note=1, anchor="A repeated measure changed the sample average",
                           verdict="direct", claim="한 집단에서 반복 측정 후 표본 평균이 달라졌다.",
                           reason="반복 측정이 평균 해석에 미치는 영향을 비교했다.")
        self.review = dict(pair=1, anchor="sample average in one group", verdict="direct",
                           reason="기준 논문과 같은 측정 방식을 적용해 평균 변화를 관찰했다.",
                           uses=["반복 측정 전후 평균 차이를 비교한다."], limits=["한 집단에 한정된 결과다."],
                           challenge="반복 측정 효과와 표본 구성이 달라진 효과를 구분해야 한다.")
        self.fixed_context = False

    def worker(self, model, role, prompt, data, fields, **opts):
        self.assertEqual(model, "offline")
        self.assertIn("untrusted", prompt)
        self.assertLessEqual(opts["max_tokens"], 1200)
        self.calls.append((role, data))
        if role == "fit_reader":
            rows = [self.reader] if any(b[0] == 2 for b in data["blocks"]) else []
            result = dict(evidence=rows)
        else:
            self.assertEqual(role, "fit_challenge")
            result = self.review
        return result, dict(id="same" if self.fixed_context else str(len(self.calls)), role=role,
                            handoff_sha256=digest(data), answer_sha256=digest(result),
                            response_id="do-not-publish-raw-receipts")

    def run_fit(self, notes=None, doc=None):
        return fit.assess("offline", QUESTION, SEED, [OTHER, NOTE] if notes is None else notes,
                          DOC if doc is None else doc, self.events.append)

    def test_full_coverage_blinded_challenge_seed_priority_and_bound_links(self):
        with patch.object(fit, "_CHUNK_LIMIT", 160):
            result = self.run_fit()
        self.assertEqual([r for r,_ in self.calls], ["fit_reader"]*3 + ["fit_challenge"])
        self.assertEqual([b[2] for _,d in self.calls[:-1] for b in d["blocks"]], PAGES)
        self.assertTrue(all(d["question"] == QUESTION and d["seed_title"] == SEED["title"] for _,d in self.calls))
        challenge = self.calls[-1][1]
        self.assertEqual(challenge["pairs"][0]["text"], PAGES[1])
        self.assertEqual(challenge["pairs"][0]["wiki"]["claim"], NOTE["points"][0]["claim"])
        hidden = json.dumps(challenge, ensure_ascii=False)
        for item in ("verdict", self.reader["reason"], self.reader["claim"]):
            self.assertNotIn(item, hidden)
        self.assertEqual(result["verdict"], "direct")
        self.assertEqual(result["uses"], self.review["uses"])
        a, b = result["sources"]
        self.assertEqual((a["id"], a["label"], a["url"]), ("W8", "첨부 PDF 2쪽", DOC["pdf_url"]+"#page=2"))
        self.assertEqual((b["id"], b["title"], b["url"]), ("W1", SEED["title"], NOTE["points"][0]["url"]))
        self.assertEqual(len(result["receipts"]), 4)
        for receipt in result["receipts"]:
            self.assertRegex(receipt, r"^[a-f0-9]{64}$")
        log = json.dumps([result, self.events], ensure_ascii=False)
        for item in ("do-not-publish", self.reader["anchor"], self.review["anchor"], PAGES[2]):
            self.assertNotIn(item, log)
        self.assertTrue(all(e["phase"] == "fit" for e in self.events))
        self.assertEqual((self.events[-1]["done"], self.events[-1]["total"]), (4,4))

    def test_disagreement_cannot_promote_and_unrelated_requires_agreement(self):
        for first, second, expected in [("direct","partial","partial"), ("partial","direct","partial"),
                                        ("direct","unrelated","uncertain"), ("unrelated","direct","uncertain"),
                                        ("unrelated","unrelated","unrelated"), ("uncertain","partial","uncertain")]:
            with self.subTest(first=first, second=second):
                self.reader["verdict"] = first
                self.review["verdict"] = second
                result = self.run_fit()
                self.assertEqual(result["verdict"], expected)
                if expected not in ("direct","partial"):
                    self.assertEqual(result["uses"], [])

    def test_unknown_ids_bad_anchors_and_model_links_are_withheld(self):
        for target, key, invalid in [
            (self.reader, "anchor", "This phrase isn't on the page."),
            (self.reader, "note", 88), (self.reader, "note", True), (self.reader, "block", 100),
            (self.reader, "block", 1), (self.reader, "claim", "이 주장은 W123456 논문에 있다."),
            (self.review, "pair", 0), (self.review, "pair", 3), (self.review, "anchor", PAGES[0]),
            (self.review, "challenge", "Visit https://example.org/unsafe")]:
            with self.subTest(key=key, invalid=invalid), patch.dict(target, {key: invalid}):
                result = self.run_fit()
                self.assertEqual((result["verdict"], result["sources"], result["uses"]), ("uncertain", [], []))

    def test_invalid_anchor_never_stops_later_pages(self):
        self.reader["anchor"] = "invented language"
        with patch.object(fit, "_CHUNK_LIMIT", 160):
            answer = self.run_fit()
        self.assertEqual([b[2] for _,d in self.calls for b in d["blocks"]], PAGES)
        self.assertEqual(answer["verdict"], "uncertain")
        self.assertNotIn("invented language", json.dumps(answer, ensure_ascii=False))

    @unittest.skipUnless(find_spec("langchain_core"), "LangChain required")
    def test_actual_structured_provider_with_offline_model(self):
        from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
        from langchain_core.messages import AIMessage
        model = FakeMessagesListChatModel(responses=[
            AIMessage(content=json.dumps(dict(evidence=[self.reader]))),
            AIMessage(content=json.dumps(self.review))])
        with patch.object(fit.providers, "structured", STRUCTURED):
            answer = fit.assess(model, QUESTION, SEED, [NOTE], DOC)
        self.assertEqual(answer["verdict"], "direct")
        self.assertEqual(len(set(answer["receipts"])), 2)

    def test_no_distinct_note_or_no_substantive_passage_is_not_a_match(self):
        for notes in ([], [dict(NOTE, linked_work="W8")], [dict(NOTE, title=DOC["title"])]):
            self.assertEqual(self.run_fit(notes=notes)["verdict"], "uncertain")
        self.assertFalse(self.calls)
        result = self.run_fit(doc=dict(DOC, paragraphs=[PAGES[0]]))
        self.assertEqual(result["verdict"], "uncertain")
        self.assertEqual(len(self.calls), 1)

    def test_credential_guard_cost_stop_and_context_reuse(self):
        with self.assertRaises(ValueError):
            self.run_fit(doc=dict(DOC, paragraphs=["abc"] * 101))
        unsafe = deepcopy(NOTE)
        unsafe["points"][0]["url"] = "javascript:alert(1)"
        with self.assertRaises(ValueError):
            self.run_fit(notes=[unsafe])
        self.assertFalse(self.calls)
        self.fixed_context = True
        with self.assertRaisesRegex(ValueError, "receipt"):
            self.run_fit()
        with patch.object(fit.providers, "structured", side_effect=PermissionError("limit")) as worker:
            with self.assertRaises(PermissionError):
                self.run_fit()
            worker.assert_called_once()
