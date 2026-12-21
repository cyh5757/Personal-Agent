"""No HTTP or model access. Check poll consent, edition identity, preferences and replay."""
from pathlib import Path
import tempfile
from threading import RLock
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from nexus_resume import wiki_radar as radar, wiki_watch as watch


def status(uid="W1", *, oa=False, retracted=False):
    return dict(id="https://openalex.org/"+uid, is_retracted=retracted, open_access=dict(is_oa=oa))


def cites(uid="W3", title="Translation Quality", **extras):
    return dict(id=uid, title=title, referenced_works=["https://openalex.org/W1"], **extras)


class WatchTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.desk = radar.Desk(self.base)
        self.w = watch.Watch(self.desk,RLock())
        self.study = dict(graph=dict(seed="W1", nodes=[
            dict(id="W1", title="Private title"), dict(id="W2",title="Article",doi="10.1000/ref")]),
            readings=[dict(linked_work="W1")])
        mock = patch.object(watch.citations, "_get", side_effect=AssertionError("Unapproved request"))
        self.http = mock.start()
        self.addCleanup(mock.stop)

    def tick(self, papers=(), flags=None):
        return self.w._poll(lambda *_: ([status(),status("W2")] if flags is None else flags, papers))

    def test_explicit_consent_external_scope_and_local_persistence(self):
        self.w.poll()
        self.http.assert_not_called()
        with self.assertRaises(ValueError):
            self.w.configure(self.study, "true")
        with self.assertRaises(ValueError):
            self.w.configure(dict(graph=dict(seed="W2?extra",nodes=[])),True)
        self.desk.update("profile",goal="관심 문구",direct=False)
        self.w.configure(self.study, True)
        self.http.side_effect = [dict(results=[status()]), dict(results=[cites()])]
        first = self.w.poll()
        self.assertTrue(first["baseline"])
        self.assertEqual(first["items"], [])
        for call in self.http.call_args_list:
            self.assertTrue(call.kwargs["online"])
            query=parse_qs(urlsplit(call.args[0]).query)
            self.assertNotIn("Private",str(query))
            self.assertNotIn("관심",str(query))
            self.assertTrue(query["filter"][0]=="openalex_id:W1|W2" or
                            query["filter"][0].startswith("cites:W1,to_publication_date:"))
        restored = watch.Watch(radar.Desk(self.base), RLock())
        self.assertEqual(restored.snapshot("W1"),first)
        self.assertEqual(restored.snapshot("W2")["active"],"W1")
        restored.configure(self.study,False)
        self.assertFalse(restored.poll()["enabled"])
        self.assertEqual(self.http.call_count,2)

    def test_disable_during_lookup_revokes_second_request_and_invalidates_result(self):
        self.w.configure(self.study, True)
        def disable(*args,**kwargs):
            self.assertTrue(self.w.poll()["busy"])
            self.w.configure(self.study,False)
            return dict(results=[status()])
        self.http.side_effect = disable
        result = self.w.poll()
        self.assertFalse(result["baseline"] or result["enabled"] or result["busy"] or result["error"])
        self.http.assert_called_once()

    def test_only_new_verified_citations_without_existing_editions(self):
        self.w.configure(self.study,True)
        self.tick([cites()])
        self.desk.update("resolve",root="W1",work="W8")
        papers = [cites(),cites("W4",doi="10.1000/ref"),cites("W5",is_retracted=True),
                  dict(cites("W6"),referenced_works=["W2"]),cites("W7"),cites("W8")]
        fresh = self.tick(papers)
        self.assertEqual([i["work"] for i in fresh["items"]],["W7"])
        item = fresh["items"][0]
        self.assertEqual(item["proof"]["contains"],"W1")
        self.assertEqual(item["url"],"https://openalex.org/W7")
        self.assertNotIn("accepted",item)
        with self.assertRaises(ValueError):
            self.w.respond("W2",item["id"],"reject")
        self.w.respond("W1",item["id"],"reject")
        self.assertIn("W7",self.desk.excluded("W1"))
        self.assertEqual(self.tick(papers)["items"],[])

    def test_silence_on_failure_then_recover_from_prior_status(self):
        self.w.configure(self.study,True)
        first = self.tick()
        self.http.side_effect=OSError("must-not-be-saved")
        failed = self.w.poll()
        self.assertTrue(failed["error"])
        self.assertEqual(first["checked"],failed["checked"])
        self.assertNotIn("must-not-be-saved",self.w.path.read_text(encoding="utf8"))
        self.assertFalse(self.tick(flags=[])["items"])
        both = [status(oa=True),status("W2",oa=True)]
        new = self.tick(flags=both)
        self.assertFalse(new["error"])
        self.assertEqual([(i["work"],i["kind"]) for i in new["items"]],[("W2","open")])
        self.assertEqual(new["items"],self.tick(flags=both)["items"])
        self.assertEqual(self.tick()["items"],[])
        self.desk.update("resolve",root="W1",work="W1")
        flagged = self.tick(flags=[status(retracted=True)])
        self.assertEqual(flagged["items"][0]["kind"],"retraction")
        self.w.respond("W1",flagged["items"][0]["id"],"resolve")
        self.assertFalse(self.tick(flags=[status(retracted=True)])["items"])

    def test_interests_and_explicit_title_preference(self):
        self.w.configure(self.study,True)
        self.tick()
        self.desk.update("profile",goal="훈련 과정의 병렬 처리 효율", direct=True)
        abstract={"Training":[0],"parallelism":[1]}
        rows=[cites("W5","Inference latency"),cites("W6","Training parallelism"),
              cites("W7","A new method", abstract_inverted_index=abstract)]
        result=self.tick(rows)
        self.assertEqual([i["work"] for i in result["items"]],["W6"])
        self.assertEqual(len(result["events"][-1]["held"]),2)

    def test_replay_keeps_separate_evidence_for_change_silence_and_decline(self):
        result=watch.replay()
        self.http.assert_not_called()
        rows=result["final"]["events"]
        self.assertIn("reject",[v["action"] for v in rows])
        self.assertIn("새 제안 없음",[v["reason"] for v in rows if v["action"]=="poll"])
        self.assertEqual({v["kind"] for v in result["final"]["items"]},{"correction","retraction"})

    def test_correction_requires_both_exact_title_and_verified_direct_citation(self):
        self.desk.update("profile",goal="훈련 시간",direct=True)
        self.w.configure(self.study,True)
        self.tick()
        papers=[cites("W3","Author Correction: Private Title"),cites("W4","Correction to: Another work"),
                dict(cites("W5","Erratum: Private title"),referenced_works=["W2"]),
                cites("W6","Correction mechanisms in data analysis")]
        result=self.tick(papers)
        self.assertEqual([(i["work"],i["kind"]) for i in result["items"]],[("W3","correction")])
        self.assertEqual(result["items"][0]["proof"]["matched_title"],"Private title")
        self.w.respond("W1",result["items"][0]["id"],"reject")
        self.assertFalse(self.tick(papers)["items"])

    def test_semantic_goal_aliases_respect_caution_and_do_not_alert_twice(self):
        report=dict(title="Study",linked_work="W2",pdf_sha256="a"*64,verdict="direct",
                    reason="직접 관련",limits=["Inference latency not measured"],uses=["번역 품질 개선"],
                    sources=[dict(id="W2",claim="학습 병렬성 실험")])
        def assess(goal):
            self.desk.update("profile",goal=goal,direct=True)
            return self.desk.assess("W1",report)
        self.assertTrue(assess("학습 병렬성")["notify"])
        alias=assess("훈련 과정의 병렬 처리 효율")
        self.assertEqual(alias["state"],"review")
        self.assertFalse(alias["notify"])
        self.assertEqual(alias["metric"],"학습 병렬성")
        self.assertEqual(assess("학습 시간")["state"],"hold")
        self.assertEqual(assess("추론 지연시간")["state"],"hold")
        self.assertEqual(assess("translation performance")["state"],"review")
        self.assertEqual(assess("의학 논문의 translation performance")["state"],"hold")
        report["limits"].append("training parallelism not tested")
        self.assertEqual(assess("훈련 병렬화")["state"],"hold")


if __name__ == "__main__":
    unittest.main()
