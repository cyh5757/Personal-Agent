import unittest
from copy import deepcopy
from hashlib import sha256
from unittest.mock import patch
from uuid import uuid4

from nexus_resume import wiki_support as gate
from nexus_resume import wiki_harness as harness
from nexus_resume.research_protocol import digest


class SupportAuditTest(unittest.TestCase):
    def setUp(self):
        self.docs = {"W1":{"paragraphs":["In field trials reduced rainfall slowed growth."]},
                     "W2":{"paragraphs":["Water stress limited height in the greenhouse."]}}
        self.row = dict(source="W1",target="W2",basis="공통 개념",accepted=True,cited=False,named=False,
                        source_point=0,target_point=0,kind="supports",rationale="수분 부족에서 성장 감소",
                        review="두 관찰 모두 같은 방향입니다.",expanded_points={})
        for k in gate.SIDES:
            text = self.docs[self.row[k]]["paragraphs"][0]
            self.row["expanded_points"][k] = dict(claim="성장 감소",offset=0,span=len(text),unit=1,
                                                   label="1쪽",url="",sha256=sha256(text.encode()).hexdigest())

    def audit(self, reject=None):
        calls = []
        def worker(model,role,prompt,payload,schema,**kwargs):
            calls.append(role)
            if role=="support_direction":
                self.assertNotIn("own_result",payload["source"])
                self.assertEqual(payload["review"],self.row["review"])
                a=dict(same_claim=True, same_direction=True, attribution=True, coherent=True, reason="실험 귀속 대조")
            else:
                self.assertEqual(set(payload),{"work","unit","passage","paraphrase"})
                side=role.split("_")[1]
                self.assertEqual(payload["work"],self.row[side])
                self.assertEqual(payload["passage"],self.docs[self.row[side]]["paragraphs"][0])
                a=dict(finding="성장이 감소함",own_result=True,faithful=True,reason="관찰을 대조함")
            if reject and role==reject[0]:
                a[reject[1]]=False
            return a,dict(id=uuid4().hex,role=role,prompt_sha256=digest(prompt+gate.END),
                         handoff_sha256=digest(payload),answer_sha256=digest(a))
        def fresh(key,create,verify):
            x=create()
            verify(x)
            return x
        with patch.object(gate,"structured",worker),patch.object(gate,"memorized",fresh),patch.object(gate,"provider_id",return_value="test"):
            cert=gate.assess(None,self.row,self.docs)
        self.assertEqual(calls,["support_source","support_target","support_direction"])
        return gate.apply(self.row,cert)

    def test_independent_pass_and_offline_replay(self):
        row=self.audit()
        self.assertTrue(row["accepted"])
        for docs in (None,self.docs):
            ids=[]
            self.assertEqual(gate.verify(row,docs,ids),self.row)
            self.assertEqual(len(set(ids)),3)
        self.assertEqual(gate.underlying(row),self.row)
        rendered=harness._relation(row)
        self.assertEqual(len(rendered["decisions"]),3)
        self.assertNotIn("votes",rendered["support_check"])
        self.assertFalse(harness._provisional(self.row,None)["accepted"])

    def test_single_failure_vetoes_every_route_and_redacts_rejected_claims(self):
        for field in ("attribution","coherent","same_claim","same_direction","faithful","own_result"):
            role="support_direction" if field in gate.PAIR["required"] else "support_target"
            with self.subTest(field=field):
                result=self.audit((role,field))
                self.assertFalse(result["accepted"])
                self.assertEqual(result["kind"],"unresolved")
                self.assertNotEqual(result["expanded_points"],self.row["expanded_points"])
                self.assertEqual(gate.verify(result,self.docs,[]),self.row)
                self.assertEqual(gate.underlying(result),self.row)

    def test_missing_workers_fail_closed(self):
        result=gate.apply(self.row,None)
        self.assertFalse(result["accepted"])
        self.assertEqual(gate.verify(result,self.docs,[]),self.row)
        with self.assertRaises(ValueError):
            gate.verify(self.row,self.docs,[])

    def test_proof_bound_to_exact_text_order_and_review(self):
        good=self.audit()
        for key in ("source","target","review","rationale"):
            bad=deepcopy(good)
            bad[key]="edited"
            with self.assertRaises(ValueError):
                gate.verify(bad,None,[])
        bad=deepcopy(good)
        votes=bad["support_check"]["votes"]
        votes["source"],votes["target"]=votes["target"],votes["source"]
        with self.assertRaises(ValueError):
            gate.verify(bad,None,[])
        self.docs["W1"]["paragraphs"][0]+=" changed"
        with self.assertRaises(ValueError):
            gate.verify(good,self.docs,[])

    def test_rejection_cannot_be_edited_into_approval(self):
        bad=self.audit(("support_direction","attribution"))
        bad["accepted"]=True
        bad["support_check"]["outcome"]="pass"
        with self.assertRaises(ValueError):
            gate.verify(bad,None,[])
