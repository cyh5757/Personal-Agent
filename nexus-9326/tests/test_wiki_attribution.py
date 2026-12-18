"""Attribution checks use entirely synthetic sources and local models."""
import unittest
from unittest.mock import patch
from nexus_resume import wiki_attribution as attribution
from nexus_resume.wiki_logic import mentions, pairs
from nexus_resume.citations import _seed
from nexus_resume.research_protocol import digest


class EvidenceRole(unittest.TestCase):
    def setUp(self):
        self.notes={}
        self.docs={}
        for key,title,author in [("s","Inference and evidence","Z. Choi"),("t","Observing group averages","Sam Kim")]:
            self.docs[key]=dict(id=key,title=title,author=author,year=2021,sha256=digest(key),
                          url="https://example.org",paragraphs=["Korean syntax is studied experimentally."])
            self.notes[key]=dict(self.docs[key],linked_work=key,points=[dict(unit=1,label="¶1")])
        self.row=dict(source="s",target="t",kind="supports",cited=True,target_point=0)
        self.enterContext(patch.object(attribution,"fetch",side_effect=lambda uid,online:self.docs[uid]))

    def test_detects_an_explicit_challenge_to_the_named_target_only(self):
        self.docs["s"]["paragraphs"]=["Kim (2021) assumes independence. We challenge that assumption with new evidence."]
        result=attribution._probe(self.notes,self.row)
        self.assertEqual(result[0]["kind"],"refutes")
        self.assertIsNone(attribution._probe(self.notes,dict(self.row,cited=False)))
        self.docs["s"]["paragraphs"]=["We challenge that assumption with new evidence. Unrelated work."]
        self.assertIsNone(attribution._probe(self.notes,self.row))
        self.assertFalse(mentions("Kim (2016) and Su (2021)",self.notes["t"]))

    def test_review_reports_a_dispute_and_preserves_prior_judgment(self):
        self.docs["s"]["paragraphs"]=["We provide an overview. Kim (2021) argued one thing. Han challenged this."]
        found,_=attribution._probe(self.notes,self.row)
        self.assertEqual(found["kind"],"reports")
        r=dict(self.row,attribution=dict(evidence=found,decision=dict(accepted=True,reason="문헌 소개",challenge="대조 필요")))
        self.assertEqual(attribution.displayed(r)["kind"],"reports")
        self.assertEqual(r["kind"],"supports")
        r["attribution"]["decision"]["accepted"]=False
        self.assertIs(attribution.displayed(r),r)

    def test_order_pairs_follows_citing_work_even_if_it_is_older(self):
        self.notes["s"]["year"]=2015
        s=dict(graph={"edges":[{"source":"s","target":"t","kind":"cites"}]},
               readings=list(self.notes.values()),relations=[])
        self.assertEqual(list(pairs(s)),[("s","t")])
        s["graph"]["edges"]=[]
        self.assertEqual(list(pairs(s)),[("t","s")])
        s["pending"]=[{"source":"s","target":"t"}]
        self.assertEqual(list(pairs(s)),[])

    def test_anthology_urls_have_only_the_allowed_identifier(self):
        self.assertEqual(_seed("https://aclanthology.org/D19-1002.pdf"),("doi","10.18653/v1/d19-1002"))
        with self.assertRaises(ValueError):
            _seed("https://aclanthology.org/../D19-1002.pdf")
