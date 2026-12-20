"""No key or live network. Exercise reference joins, suppression and the website approval boundary."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from nexus_resume import wiki_bridges as bridges, wiki_radar as radar, wiki_web as web

def paper(uid, doi):
    return dict(id=uid,title="Paper "+uid,doi=doi)

def report():
    return dict(linked_work="W3",title="T",pdf_sha256="f"*64,verdict="partial",uses=["번역 성능"],
                limits=["학습 병렬성 실험 없음"],sources=[dict(id="W3",claim="점수 향상"),
                dict(id="W1",claim="대조군의 병렬성")],reason="유관")


class EvidenceTests(unittest.TestCase):
    def test_doi_alias_versions_duplicate_and_appendix(self):
        refs=bridges.references(dict(pdf_url="http://bad.test",paragraphs=["arXiv:2212.12345",
            "References\nExample publication. arXiv:2204.11311v3",
            "doi:10.48550/arXiv.2204.11311\nAppendix A\nabs/2206.12345"]))
        self.assertEqual(list(refs),["arxiv:2204.11311"])
        self.assertEqual(refs["arxiv:2204.11311"]["page"],2)
        self.assertEqual(refs["arxiv:2204.11311"]["url"],"")
        self.assertIsNone(bridges.references(dict(paragraphs=["arXiv:2204.11311"])))

    def test_cross_references_never_imply_support(self):
        a,b,c=[paper("W"+str(i),"10.1000/x"+str(i)) for i in range(1,4)]
        def study(nodes):
            return dict(graph=dict(seed=nodes[0]["id"],nodes=nodes),
                        readings=[dict(linked_work=n["id"],sha256=n["id"]) for n in nodes])
        def doc(s,n,online):
            self.assertFalse(online)
            text=dict(W1="10.1000/x3 arXiv:2212.12345",W2="abs/2212.12345",W3="10.1000/x2")
            return dict(sha256=n["id"],paragraphs=["References\n"+text[n["id"]]])
        studies=[study([a,c]),study([b])]
        with patch.object(bridges,"_document",side_effect=doc):
            first=bridges.inspect(studies)
            data=bridges.inspect(studies,True)
        edge=data["bridges"][0]
        self.assertEqual(first["bridges"][0]["paths"],[])
        self.assertEqual(len(edge["shared"]),1)
        self.assertEqual(edge["direct"],[])
        self.assertEqual(len(edge["paths"]),1)
        self.assertEqual(len(data["cross"]),1)
        self.assertNotIn("accepted",edge)
        self.assertEqual(data["cross"][0]["source"],"W3")

    def test_recommendation_only_changes_on_new_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=radar.Desk(Path(tmp))
            d.update("profile",goal="번역 성능",direct=False)
            r=report()
            self.assertTrue(d.assess("W1",r)["notify"])
            self.assertFalse(d.assess("W1",r)["notify"])
            total=len(d.data["events"])
            d.update("profile",goal="번역성능",direct=False)
            self.assertFalse(d.assess("W1",r)["notify"])
            self.assertEqual(len(d.data["events"]),total)
            d.update("profile",goal="학습 병렬성",direct=False)
            self.assertEqual(d.assess("W1",r)["state"],"hold")
            d.update("profile",goal="대조군",direct=False)
            self.assertEqual(d.assess("W1",r)["state"],"hold")
            d.update("profile",goal="번역 성능",direct=True)
            self.assertEqual(d.assess("W1",r)["state"],"hold")
            for action in ("resolve","reject"):
                d.update(action,root="W1",work="W3")
                d=radar.Desk(Path(tmp))
                self.assertEqual(d.excluded("W1"),["W3"])
                self.assertEqual(d.excluded("W2"),[])
                self.assertEqual(d.assess("W1",dict(r,pdf_sha256="d"*64))["state"],action)
                d.update("reopen",root="W1",work="W3")
                self.assertEqual(d.excluded("W1"),[])

    def test_review_boundary_and_reuse_before_worker(self):
        with tempfile.TemporaryDirectory() as tmp:
            studio=web.Studio(Path(tmp))
            studio.desk.update("reject",root="W1",work="W3")
            with patch("nexus_resume.wiki_fit.assess") as model:
                self.assertIsNone(studio._review_candidate(None,dict(graph=dict(seed="W1")),
                    dict(linked_work="W3",title="Some title"),b"bytes",lambda *_:None))
                model.assert_not_called()
            key=web.Grant("placeholder",10)
            studio._reuse({},key,mode="title",topic="my question")
            studio.desk.update("complete",fingerprint=studio.request_token,run="run")
            with patch.object(studio,"select_study",return_value={"run":"run"}):
                self.assertTrue(studio._reuse({},key,mode="title",topic="my question")["reused"])
                self.assertIsNone(studio._reuse({"refresh":"1"},key,mode="title",topic="my question"))
                self.assertIsNone(studio._reuse({},key,mode="title",topic="changed"))
            self.assertNotIn("placeholder",studio.desk.path.read_text("utf8"))

    def test_changed_claims_are_directional(self):
        r=dict(source="W1",target="W2",accepted=True,kind="supports")
        prior=dict(relations=[r])
        self.assertEqual(radar.impact(prior,prior),[])
        self.assertEqual(radar.impact(prior,dict(relations=[dict(r,accepted=False)]))[0]["current"],None)
        self.assertEqual(radar.impact(prior,dict(relations=[dict(r,kind="qualifies")]))[0]["previous"],"supports")
