"""Synthetic, no external requests."""
import unittest
from copy import deepcopy
from nexus_resume.wiki_corpus import chunks,assemble,vocabulary
from nexus_resume.wiki_connections import candidates, _decision
from nexus_resume.wiki_read import _units
from nexus_resume.research_protocol import digest
from test_wiki_growth import paper


class Coverage(unittest.TestCase):
    def test_whole_long_document_is_partitioned_and_bound(self):
        doc=paper(1)
        doc["paragraphs"]=["A group average. " * 5000,"원문 근거입니다. "*3500]
        parts=chunks(doc,14000)
        self.assertGreater(len(parts),9)
        for key,value in _units(doc).items():
            self.assertEqual("".join(t for p in parts for u,t in p.values() if str(u)==key),value)
        vocab=dict(categories=["방법","반론","자료"],concepts=list("가나다라마바"),question="평균의 한계는?")
        vocabulary(vocab)
        answers=[dict(category="반론",concepts=["가"],method="방법",thesis="요약",limit="한계",
                      block1=min(p),claim1="근거 하나",block2=max(p),claim2="근거 둘") for p in parts]
        with self.assertRaises(ValueError):
            assemble({"id":"W1"},doc,vocab,parts,answers[:-1])
        with self.assertRaises(ValueError):
            assemble({"id":"W1"},doc,vocab,parts,[dict(a,block1=-5) for a in answers])

    def test_citation_saturation_and_extra_neighbors(self):
        notes=[dict(linked_work="W"+str(i),title="Sample",year=2020+i,thesis="범주",
                    category="범주",concepts=["가"]) for i in range(8)]
        g=dict(edges=[dict(source="W0",target=n["linked_work"],kind="cites") for n in notes[1:]])
        s=dict(readings=notes,graph=g)
        self.assertEqual(len(candidates(s,0)),7)
        self.assertTrue(all(a=="W0" for a,b in candidates(s,0)))
        self.assertGreater(len(candidates(s,3)),7)
        self.assertEqual(len(candidates(s,12)),28)

    def test_no_generalized_or_unnamed_refutation(self):
        reviewer=dict(accepted=True,reason="동의",challenge="해석 범위")
        for kind in ("refutes","reports"):
            for citation,mention in [(True,False),(False,True),(False,False),(True,True)]:
                self.assertEqual(_decision(dict(kind=kind),reviewer,citation,mention)[0],citation and mention)
        self.assertFalse(_decision(dict(kind="unresolved"),reviewer,True,True)[0])
        self.assertFalse(_decision(dict(kind="supports"),dict(reviewer,accepted=False),True,True)[0])
