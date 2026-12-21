"""Offline selected-passage checks, independent of the provider's affirmative verdict."""
from copy import deepcopy
import unittest

from nexus_resume import wiki_claims, wiki_harness
from nexus_resume.wiki_corpus import point


def pair(left,right,claim,*,source_claim=None,target_claim=None):
    docs={uid:dict(url="https://example.org/"+uid,paragraphs=[text],sha256=uid)
          for uid,text in (("W2",left),("W1",right))}
    chosen={"source":point(docs["W2"],1,left,source_claim or claim),
            "target":point(docs["W1"],1,right,target_claim or claim)}
    row=dict(source="W2",target="W1",source_point=0,target_point=0,cited=True,named=False,
             basis="직접 인용",kind="supports",accepted=True,expanded_points=chosen,
             review=claim,rationale=claim,decision=dict(accepted=True,reason=claim,challenge="표본 차이"))
    return row,docs


class ClaimChecks(unittest.TestCase):
    def test_support_requires_the_same_reported_direction_in_both_sources(self):
        for left,right,claim in (
            ("Training time increased.", "Training time decreased.", "학습 시간이 줄었다."),
            ("BLEU is used as evaluation metric.", "BLEU increased by 3.", "번역 성능이 향상됐다."),
            ("Latency is measured.", "Latency fell.", "추론 지연이 줄었다.")):
            row,docs=pair(left,right,claim)
            self.assertEqual(wiki_claims.check(row,docs)["outcome"],"hold")
        row,docs=pair("Training time was reduced.", "Training time decreased.", "학습 시간이 줄었다.")
        self.assertEqual(wiki_claims.check(row,docs)["outcome"],"pass")

    def test_parallel_data_and_better_translation_do_not_measure_training_time(self):
        row,docs=pair("BLEU improved on a parallel corpus.",
                      "BLEU improved and training time decreased with parallelization.",
                      "번역 성능과 학습 병렬성이 개선됐으며 학습 시간을 단축했다.")
        result=wiki_harness._guard(row,docs,[])
        self.assertTrue(row["accepted"])
        self.assertFalse(result["accepted"])
        self.assertEqual(result["previous"],row)
        public=wiki_harness._relation(result)
        self.assertEqual(public["decisions"][-1]["role"],"claim_guard")
        self.assertNotIn("observed",public["claim_check"])
        statuses={i["metric"]:i["state"] for i in public["claim_check"]["checks"]}
        self.assertEqual(statuses,dict(quality="pass",parallelism="hold",training_time="hold"))

    def test_larger_elapsed_time_is_not_a_speedup(self):
        for actual in ("Training time increased by 40%.","Training time rose from 460s to 647s.",
                       "Training time did not decrease.", "Training time is not measured."):
            with self.subTest(actual=actual):
                row,docs=pair(actual,"Training time was shorter.","학습 시간이 짧아졌다.")
                self.assertEqual(wiki_claims.check(row,docs)["outcome"],"hold")
        row,docs=pair("Training time decreased.","Training time was reduced.","학습 시간이 단축됐다.")
        self.assertEqual(wiki_claims.check(row,docs)["outcome"],"pass")

    def test_numerical_claims_are_bound_to_the_selected_side_and_units(self):
        row,docs=pair("BLEU 29.2 was achieved after 7 hours.","BLEU 41.8 was achieved after 12 hours.",
                      "번역 성능을 비교했다.",source_claim="BLEU 29.2와 7시간",target_claim="41.8 BLEU, 12시간")
        self.assertEqual(wiki_claims.check(row,docs)["outcome"],"pass")
        for wrong in ("41.8 BLEU", "BLEU 35.2", "7초", "29.2%"):
            row["expanded_points"]["source"]["claim"]=wrong
            self.assertEqual(wiki_claims.check(row,docs)["outcome"],"hold")

    def test_same_number_with_reversed_accuracy_or_latency_is_not_a_match(self):
        for left,right,claim in [
                ("Accuracy dropped by 4%.","Accuracy improved by 4%.","정확도가 4% 향상됐다."),
                ("Latency increased by 8%.","Latency fell by 8%.","추론 지연이 8% 감소했다."),
                ("BLEU dropped.","BLEU improved.","번역 성능이 향상됐다.")]:
            row,docs=pair(left,right,claim)
            outcome=wiki_claims.check(row,docs)
            self.assertEqual(outcome["outcome"],"hold")
            self.assertIn("증감",outcome["reason"])

    def test_conflicting_admission_and_wrong_page_hold_the_support(self):
        text="Training time was reduced due to improved parallelization."
        row,docs=pair(text,text,"병렬성 향상으로 학습 시간이 줄었다.")
        approval=dict(report=dict(linked_work="W2",limits=["병렬성의 이점이 검증되지 않음"]))
        entries=[approval]
        result=wiki_harness._guard(row,docs,entries)
        self.assertIn("기존 대조",result["review"])
        wiki_harness._verify_guard(result,None,entries)
        wiki_harness._verify_guard(result,docs,entries)
        with self.assertRaises(ValueError):
            wiki_harness._verify_guard(result,docs,[])
        docs["W2"]["paragraphs"].insert(0,"A different passage.")
        with self.assertRaises(ValueError):
            wiki_claims.check(row,docs,entries)

    def test_offline_recheck_never_changes_or_promotes_old_decisions(self):
        row,docs=pair("Position prediction accuracy fell.","Training time was shorter.",
                      "학습 시간이 단축됐다.")
        study=dict(readings=[dict(linked_work=u,sha256=u) for u in docs],
                   relations=[row,dict(row,accepted=False)])
        snapshot=deepcopy(study)
        report=wiki_claims.audit_prior(study,docs)
        self.assertEqual((report["reviewed"],report["held"]),(1,1))
        self.assertEqual(study,snapshot)
        result=wiki_harness._guard(row,docs,[])
        result["claim_check"]["checks"][0]["label"]="변조"
        with self.assertRaises(ValueError):
            wiki_harness._verify_guard(result,None,[])
        with self.assertRaises(ValueError):
            wiki_harness._verify_guard(row,docs,[])
        self.assertFalse(wiki_harness._guard(dict(row,accepted=False),docs,[])["accepted"])

    def test_unmeasured_textual_argument_preserves_humanities_workflow(self):
        row,docs=pair("The passage addresses regret.", "A close reading suggests regret.",
                      "후회라는 해석을 뒷받침한다.")
        result=wiki_harness._guard(row,docs,[])
        self.assertTrue(result["accepted"])
        self.assertEqual(result["claim_check"]["outcome"],"unassessed")
        self.assertEqual(result["claim_check"]["checks"],[])
