"""Offline fixtures. Never import the personal library, a credential or a network hit."""
import json
import unittest
from unittest.mock import patch
from nexus_resume import wiki_workspace as workspace


def fixture():
    return dict(run="example",status="done",seed="Synthetic A",
                nodes=[dict(id="W1",title="Synthetic A",year=2025),dict(id="W2",title="Study B",year=2026)],
                readings=[dict(linked_work="W1",category="측정")],relations=[],edges=[],
                steps=dict(options=[dict(id="W2")]))


class Workspace(unittest.TestCase):
    def test_catalog_filters_untrusted_fields(self):
        screen=workspace.screen(fixture(),dict(key="must not pass",filename="private-name.pdf",
                    visible=["W2","unknown"],selected="W1",hidden=["names","unknown"],layout="tree"))
        self.assertEqual(screen["ui"],dict(visible=["W2"],selected="W1",hidden=["names"],layout="tree"))
        self.assertEqual(screen["catalog"]["counts"],{"측정":1,"서지 정보":1})
        with self.assertRaises(ValueError):
            workspace.screen(fixture(),dict(query="C:/Users/secret"))
        with self.assertRaises(ValueError):
            workspace.screen(fixture(),dict(selected="W9"))

    def test_no_arbitrary_action_missing_id_second_write_or_confirmation(self):
        for plan in [
            [dict(op="map",categories=["없음"])], [dict(op="map",off=["names"],on=["names"])],
            [dict(op="paper",id="unknown")], [dict(op="research",mode="continue",id="W1")],
            [dict(op="map",layout="years",url="file:///tmp")], [dict(op="approve")],
            [dict(op="settings",panel="key",key="secret")], [dict(op="style",nodeSize=True)],
            [dict(op="settings",panel="model",model="bad")], [dict(op="lookup",scope="topic",keywords=":")],
            [dict(op="research",mode="citing"),dict(op="research",mode="continue")],
            [dict(op="ask",text="대상?"),dict(op="map",layout="tree")]]:
            with self.subTest(plan=plan),self.assertRaises(ValueError):
                workspace.validate(plan,fixture(),{})
        ok=[dict(op="research",mode="continue",id="W2"),dict(op="map",layout="tree",off=["hold"])]
        self.assertEqual(workspace.validate(ok,fixture(),{}),ok)
        with self.assertRaises(ValueError):
            workspace.validate(ok,dict(fixture(),run=None),{})

    def invoke(self,drive):
        def graph(model,s,role,context,methods,permissions,**kwargs):
            self.assertEqual(role,"master")
            self.assertEqual(permissions(s,role),{"write_todos"})
            s["plans"].append([{}])
            drive({f.__name__:f for f in methods},context)
            self.assertEqual(permissions(s,role),{"write_todos"})
        rows=[dict(run="abc",title="Synthetic A",seed="W1",notes=1,papers=2,
                   at="2026",editions=1,catalog=[["W1","Synthetic A"]])]
        def preview(refs,edition):
            self.assertEqual((refs,edition),(["abc"],0))
            state=fixture()
            state["run"]="abc"
            state["readings"][0]["category"]="내용 비교"
            return state
        with patch.object(workspace,"graph",graph):
            return workspace.plan(None,fixture(),dict(question="Use the other one",display={"nodeSize":120}),
                                  lambda:rows,preview,lambda:None,{})

    def test_inspection_precedes_commit_and_corrects_incomplete_step(self):
        def drive(tools,context):
            self.assertEqual(context["current"]["ui"]["nodeSize"],120)
            self.assertEqual(tools["browse_history"]("synthetic")["records"],1)
            self.assertIn("error",tools["preview_studies"](["elsewhere"]))
            self.assertIn("내용 비교",tools["preview_studies"](["S1"])["catalog"]["categories"])
            self.assertEqual(tools["inspect_papers"]("Study B")["count"],1)
            submit=tools["commit_steps"]
            self.assertIn("error",submit(json.dumps([dict(op="map",categories=["측정"])]),"잘못된 범주"))
            steps=[dict(op="map",categories=["내용 비교"])]
            self.assertIn("error",submit(json.dumps(steps),"범주 선택"))
            steps.append(dict(op="style",nodeSize=150))
            self.assertTrue(submit(json.dumps(steps),"노드도 조정")["validated"])
        with patch.object(workspace.wiki_provider,"structured",side_effect=[({"correction":"크기 누락"},{}),({"correction":""},{})]):
            plan=self.invoke(drive)
        self.assertEqual(plan["runs"],["abc"])
        self.assertEqual(len(plan["steps"]),2)

    def test_review_denial_discards_every_change(self):
        def drive(tools,ctx):
            tools["commit_steps"](json.dumps([dict(op="research",mode="citing")]),"확장")
        with patch.object(workspace.wiki_provider,"structured",return_value=({"allow":False},{})):
            plan=self.invoke(drive)
        self.assertEqual(plan["steps"][0]["op"],"ask")
        self.assertFalse(plan["runs"])

    def test_search_only_has_no_ticket_or_commit(self):
        def drive(tools,ctx):
            tools["commit_steps"](json.dumps([dict(op="lookup",scope="citing")]),"조회")
        with patch.object(workspace.wiki_provider,"structured",return_value=({"allow":True},{})), \
             patch("nexus_resume.wiki_master.recent",return_value=[]) as search:
            plan=self.invoke(drive)
        self.assertTrue(search.call_args.kwargs["citing"])
        self.assertEqual(plan["steps"],[dict(op="lookup",scope="citing",hits=[])])
