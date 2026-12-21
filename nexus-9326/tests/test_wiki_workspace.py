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
    def test_catalog_intent_is_local_and_has_no_write_tickets(self):
        state=fixture()
        request=dict(route="map",category_change="only",categories=["서지 정보"],kind_change="keep",
                     on=[],off=[],reset=False,focus_seed=False,layout="keep",op="research",mode="citing")
        for action,expected in (("only",["서지 정보"]),("hide",["측정"]),("show",["측정","서지 정보"])):
            with patch.object(workspace,"screen_intent",return_value=dict(request,category_change=action)):
                result=workspace.plan(None,state,dict(question="filter",display={"hidden":["서지 정보"]}),
                                      None,None,lambda:None,{})
                self.assertEqual(result["steps"],[dict(op="map",view="graph",categories=expected)])
                self.assertFalse(result["runs"])

    def test_history_intent_opens_verified_edition(self):
        request=dict(route="history",title="synthetic a",edition=1)
        with patch.object(workspace,"screen_intent",return_value=request):
            plan=self.invoke_unmocked_screen(lambda *_:self.fail("history should be resolved"),expected_edition=1)
        self.assertEqual(plan["runs"],["abc"])
        self.assertTrue(plan["steps"][0]["reset"])

    def test_scope_edges_and_rejected_originals(self):
        state=dict(fixture(),excluded=["W2"])
        self.assertEqual(workspace.catalog(state)["available"],[])
        for extra in ({},{"id":"W2"}):
            with self.assertRaises(ValueError):
                workspace.validate([dict(op="research",mode="continue",**extra)],state,{})
        for extra,hidden in (({},["index","shared","bridge","hold"]),({"on":["index"]},["shared","bridge","hold"]),
                             ({"keepLayers":True},[])):
            steps=workspace.validate([dict(op="map",kinds=["supports"],layout="years",**extra)],state,{})
            self.assertEqual(steps[0].get("off",[]),hidden)

    def test_history_switch_alone_may_omit_requested_actions(self):
        def drive(tools,ctx):
            tools["browse_history"]("")
            tools["preview_studies"](["S1"])
            self.assertIn("error",tools["commit_steps"]("[]","기록만 열기"))
            tools["commit_steps"](json.dumps([dict(op="map",reset=True),dict(op="paper",id="W1")]),"선택")
        with patch.object(workspace.wiki_provider,"structured",side_effect=[({"correction":"선택 누락"},{}),({"correction":""},{})]):
            self.assertEqual([s["op"] for s in self.invoke(drive)["steps"]],["map","paper"])

    def test_discovery_does_not_replace_citations_with_cached_reading_or_misstate_outage(self):
        from nexus_resume import wiki_master as master
        def drive(model,s,role,context,methods,permissions,**kw):
            s["plans"].append([dict(content="조회")])
            actions={f.__name__:f for f in methods}
            self.assertEqual(permissions(s,role),{"scan_recent"})
            actions["scan_recent"]("")
            actions["prioritize"]([],"후보 없음")
        def run():
            return master.dispatch(None,dict(graph=dict(seed="W1",nodes=fixture()["nodes"]),topic="실험",readings=[]),
                                   [dict(id="W2")],"새 인용 논문 추가","","",lambda *_:None,lambda:None,intent="citing")
        with patch.object(master,"graph",drive),patch.object(master,"recent",return_value=[]) as search:
            self.assertEqual(run()["action"],"discover")
            search.side_effect=TimeoutError()
            self.assertEqual(run()["action"],"clarify")
            with patch.object(master,"MAX_NODES",2):
                self.assertIn("한도",run()["why"])
            self.assertEqual(search.call_count,2)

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
        with patch.object(workspace,"screen_intent",return_value={"route":"delegate"}):
            return self.invoke_unmocked_screen(drive)

    def invoke_unmocked_screen(self,drive,expected_edition=0):
        def graph(model,s,role,context,methods,permissions,**kwargs):
            self.assertEqual(role,"master")
            self.assertEqual(permissions(s,role),{"write_todos"})
            s["plans"].append([{}])
            drive({f.__name__:f for f in methods},context)
            self.assertEqual(permissions(s,role),{"write_todos"})
        rows=[dict(run="abc",title="Synthetic A",seed="W1",notes=1,papers=2,
                   at="2026",editions=1,catalog=[["W1","Synthetic A"]])]
        def preview(refs,edition):
            self.assertEqual((refs,edition),(["abc"],expected_edition))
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

    def test_auto_continue_reviews_the_edition_without_fabricating_a_specific_target(self):
        def drive(tools,ctx):
            tools["commit_steps"](json.dumps([dict(op="research",mode="continue")]),"이어 읽기")
        for approved in (True,False):
            with patch.object(workspace.wiki_provider,"structured",return_value=({"allow":approved},{})) as check:
                plan=self.invoke(drive)
            self.assertEqual(check.call_args.args[2],workspace.CHECK_READING)
            context=check.call_args.args[3]
            self.assertTrue(context["current_edition"] and context["auto_batch"])
            self.assertEqual(context["cached_unread_count"],1)
            self.assertNotIn("public_target",context)
            self.assertEqual(plan["steps"][0]["op"],"research" if approved else "ask")
            if approved:
                self.assertEqual(plan["steps"][0]["run"],"example")

    def test_online_expansion_requires_independent_matching_scope(self):
        for requested in ("citing","discover"):
            def drive(tools,ctx):
                tools["commit_steps"](json.dumps([dict(op="research",mode=requested)]),"확장")
            for authorized in ("citing","discover","deny",None):
                with patch.object(workspace.wiki_provider,"structured",return_value=({"authorization":authorized},{})) as check:
                    result=self.invoke(drive)
                payload=check.call_args.args[3]
                self.assertEqual(payload["operation"],"expansion")
                self.assertTrue(payload["target_is_seed"] and payload["current_edition"])
                self.assertEqual(payload["public_target"],"Synthetic A")
                self.assertEqual(result["steps"][0]["op"],"research" if authorized==requested else "ask")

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

    def run_turn(self,message,goal,proposals,*,state=None,display=None,route="delegate",reference="seed",
                 permission=None,reviews=(),other_record=False,single=False):
        """Script model outputs, not user phrase matching. Exercise the actual tool boundaries."""
        actions=list(proposals)
        reviews=iter(reviews)
        inspected=[]
        def worker(model,role,prompt,payload,schema):
            inspected.append((role,payload))
            if role=="workspace_intent":
                self.assertEqual(payload["latest"],message)
                self.assertIn(goal,schema["properties"]["evidence"]["enum"])
                return dict(route=route,evidence=goal,reference=reference,other_record=other_record,
                            single_evidence_action=single),{}
            if role=="workspace_coverage":
                self.assertEqual(payload["request"],message)
                self.assertNotIn("evidence_goal",payload)
                return dict(correction=next(reviews)),{}
            self.assertEqual(role,"workspace_permission")
            self.assertEqual(payload["latest"],message)
            self.assertNotIn("evidence_goal",payload)
            self.assertIsNotNone(permission)
            return permission,{}
        def drive(model,s,role,context,methods,permissions,**kwargs):
            self.assertEqual(permissions(s,role),{"write_todos"})
            s["plans"].append([{}])
            tools={f.__name__:f for f in methods}
            if single:
                self.assertEqual(json.loads(context["steps_json"]),[workspace.EVIDENCE_ACTIONS[goal]])
                self.assertEqual(permissions(s,role),{"commit_steps"})
            elif goal!="none":
                self.assertEqual(context["evidence_goal"]["action"],workspace.EVIDENCE_ACTIONS[goal])
                if not other_record:
                    self.assertNotIn("browse_history",permissions(s,role))
            if other_record:
                tools["browse_history"]("")
                tools["preview_studies"](["S1"])
            while actions:
                self.assertIn("commit_steps",permissions(s,role))
                value=tools["commit_steps"](json.dumps(actions.pop(0)),"요청 실행")
                if actions:
                    self.assertIn("error",value)
                    self.assertFalse(s["results"])
                else:
                    self.assertTrue(value.get("validated"),value)
            self.assertEqual(permissions(s,role),{"write_todos"})
        def preview(refs,edition):
            return dict(fixture(),run="past")
        history=lambda:[dict(run="past",title="Synthetic A",seed="W1",notes=1,papers=2,
                             at="2026",editions=1,catalog=[["W1","Synthetic A"]])]
        with patch.object(workspace,"graph",drive),patch.object(workspace.wiki_provider,"structured",worker):
            result=workspace.plan(None,state or fixture(),dict(question=message,display=display or {}),
                                  history,preview,lambda:None,{})
        return result,inspected

    def test_required_evidence_action_overrides_panel_and_incomplete_display_shortcuts(self):
        for route in ("delegate","map","history","seed_evidence"):
            with self.subTest(route=route):
                plan,calls=self.run_turn(
                    "이번 연구를 인용한 후속작을 외부에서 찾아 검토한 원문을 기존 위키에 반영해 줘.",
                    "add_citing",[[dict(op="panel",name="profile")],[dict(op="research",mode="discover")],
                                  [dict(op="research",mode="citing")]],route=route,permission=dict(authorization="citing"))
                self.assertEqual(plan["steps"],[dict(op="research",mode="citing",run="example")])
                self.assertEqual(plan["runs"],[])
                self.assertEqual([k for k,_ in calls],["workspace_intent","workspace_permission"])

    def test_compound_request_cannot_drop_research_or_use_the_wrong_selected_paper(self):
        tree=dict(op="map",layout="tree")
        plan,calls=self.run_turn(
            "Find relevant public studies on the selected paper, add them here, then switch to a tree.",
            "add_related",[[tree],[dict(op="research",mode="discover"),tree],
                           [dict(op="research",mode="discover",id="W2"),tree]],reference="selection",
            display={"selected":"W2"},permission=dict(authorization="discover"),reviews=[""])
        self.assertEqual(plan["steps"],[dict(op="research",mode="discover",run="example",id="W2"),tree])
        self.assertEqual(calls[0][1]["ui"]["selected"],"W2")
        self.assertTrue(calls[-1][1]["selected_target"])
        self.assertEqual(calls[-1][1]["public_target"],"Study B")

    def test_independent_coverage_catches_profile_even_when_first_classifier_misses_request(self):
        plan,calls=self.run_turn(
            "Search online for citing studies and integrate their full texts into this research.",
            "none",[[dict(op="panel",name="profile")],[dict(op="research",mode="citing")]],
            reviews=["This needs a citing expansion, not preferences."],permission=dict(authorization="citing"))
        self.assertEqual([k for k,_ in calls],["workspace_intent","workspace_coverage","workspace_permission"])
        self.assertEqual(plan["steps"][0]["mode"],"citing")
        self.assertTrue(calls[-1][1]["current_edition"])

    def test_negated_or_quoted_addition_is_not_permission(self):
        for message in ("'인용 논문을 검색하고 위키에 넣어 줘'가 무슨 뜻인가요?",
                        "새 논문을 검색하거나 내 기록에 반영하지 마세요."):
            result,_=self.run_turn(message,"add_citing",[[dict(op="research",mode="citing")]],
                                   permission=dict(authorization="deny"))
            self.assertEqual(result["steps"][0]["op"],"ask")
            self.assertFalse(result["runs"])

    def test_lookup_only_cannot_be_upgraded_to_writing(self):
        with patch("nexus_resume.wiki_master.recent",return_value=[]) as recent:
            result,_=self.run_turn("피인용 목록만 외부에서 확인해 줘. 저장은 하지 마.","list_citing",
                                   [[dict(op="research",mode="citing")],[dict(op="lookup",scope="citing")]],
                                   permission=dict(allow=True))
            self.assertEqual(result["steps"],[dict(op="lookup",scope="citing",hits=[])])
            self.assertTrue(recent.call_args.kwargs["citing"])

    def test_unnecessary_detours_require_independent_coverage_and_permission(self):
        with patch("nexus_resume.wiki_master.recent",return_value=[]) as recent:
            result,calls=self.run_turn("Find recent citing works, list only.","list_citing",
                        [[dict(op="ask",text="어느 문헌인가요?")]],single=True,reviews=[""],permission=dict(allow=True))
            self.assertEqual(result["steps"],[dict(op="lookup",scope="citing",hits=[])])
            self.assertEqual([r for r,_ in calls],["workspace_intent","workspace_coverage","workspace_permission"])
            recent.assert_called_once()
        result,_=self.run_turn("Do not add any publications.","add_related",
                   [[dict(op="panel",name="profile")]],single=True,reviews=[""],permission=dict(authorization="deny"))
        self.assertEqual(result["steps"][0]["op"],"ask")
        plan,calls=self.run_turn("Only if the sample is large enough.","add_citing",
                   [[dict(op="ask",text="기준은?")]]*2,single=True,reviews=["missing threshold"]*2)
        self.assertEqual(plan["steps"][0]["op"],"ask")
        self.assertNotIn("workspace_permission",[r for r,_ in calls])

    def test_read_only_display_and_retry_exhaustion_cannot_issue_write(self):
        for state in (dict(fixture(),run=None),dict(fixture(),studies=[dict(title="one"),dict(title="two")])):
            plan,calls=self.run_turn("관련 문헌을 찾아서 추가해 줘.","add_related",
                                     [[dict(op="research",mode="discover")]]*3,state=state)
            self.assertEqual(plan["steps"][0]["op"],"ask")
            self.assertFalse(plan["runs"])
            self.assertEqual(len(calls),1)

    def test_other_record_can_be_selected_but_must_be_previewed_and_checked(self):
        result,calls=self.run_turn("저장한 Synthetic A의 미독 원문을 이어서 읽어 줘.","read_unread",
                                   [[dict(op="research",mode="continue")]],other_record=True,
                                   permission=dict(allow=True),reviews=[""])
        self.assertEqual(result["runs"],["past"])
        self.assertEqual(result["steps"][0]["run"],"past")
        self.assertFalse(calls[-1][1]["current_edition"])

    def test_legitimate_preference_panel_needs_no_research_approval(self):
        action=dict(op="panel",name="profile")
        plan,calls=self.run_turn("저장한 연구 기준을 볼래.","none",[[action]],reviews=[""])
        self.assertEqual(plan["steps"],[action])
        self.assertEqual([k for k,_ in calls],["workspace_intent","workspace_coverage"])
