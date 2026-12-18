"""Drive the real HTTP handler in memory without opening a socket or using any credentials."""
from concurrent.futures import CancelledError
from contextlib import nullcontext
from hashlib import sha256
from importlib.util import find_spec
from io import BytesIO
import json
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
from threading import Event
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from nexus_resume import wiki_harness, wiki_queue, wiki_read, wiki_web as web
import test_wiki_harness as fixtures


KEY = "sk-" + "offline" * 5
PDF = b"%PDF-1.4\nsynthetic paper\n%%EOF"
HOST = "127.0.0.1:38182"
FORM = "multipart/form-data; boundary=NexusTest"
LINK = "https://arxiv.org/pdf/1706.03762v2.pdf"
SDK = all(find_spec(s) for s in ("deepagents", "langchain_openai", "langgraph"))


def paper_pdf(identifier=None):
    """Two pages with extractable text and a fixture DOI, no external documents."""
    from pypdf import PdfWriter
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
    writer = PdfWriter()
    font = DictionaryObject({NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"),
                             NameObject("/BaseFont"): NameObject("/Helvetica")})
    doc = fixtures.publication(1)
    for text in ((identifier or doc["doi"])+" "+doc["paragraphs"][0], doc["paragraphs"][1]):
        page = writer.add_blank_page(width=640, height=700)
        page[NameObject("/Resources")] = DictionaryObject({
            NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})})
        contents = DecodedStreamObject()
        contents.set_data(f"BT /F1 10 Tf 42 650 Td ({text}) Tj ET".encode("ascii"))
        page.replace_contents(contents)
    dst = BytesIO()
    writer.write(dst)
    return dst.getvalue()


def upload(**changes):
    data = dict(key=KEY, topic=fixtures.TOPIC, approval="10", expansions="0", pdf=PDF)
    data.update(changes)
    out = BytesIO()
    for name, value in data.items():
        if value is None:
            continue
        out.write(f'--NexusTest\r\nContent-Disposition: form-data; name="{name}"'.encode())
        if name == "pdf":
            out.write(b'; filename="private-name.pdf"\r\nContent-Type: application/pdf')
        out.write(b"\r\n\r\n" + (value if isinstance(value, bytes) else value.encode()) + b"\r\n")
    return out.getvalue() + b"--NexusTest--\r\n"


class Web(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch("socket.socket.connect", side_effect=AssertionError("offline test")))
        self.enterContext(patch.object(web.providers, "_credential", side_effect=AssertionError("no key read")))
        self.enterContext(patch.object(web.providers, "_ledger", return_value=self.root / "budget.sqlite3"))
        self.studio = web.Studio(self.root)
        self.server = SimpleNamespace(studio=self.studio, host=HOST)

    def request(self, path, data=None, *, headers=None, status=200, raw=False):
        fields = {"Host": HOST}
        method = "GET" if data is None else "POST"
        if data is not None:
            fields.update({"Origin": "http://" + HOST, "X-Nexus-Token": self.studio.token,
                           "Content-Type": FORM, "Content-Length": str(len(data))})
        fields.update(headers or {})
        lines = [f"{method} {path} HTTP/1.0", *(f"{k}: {v}" for k, v in fields.items()), "", ""]
        incoming = BytesIO("\r\n".join(lines).encode() + (data or b""))
        outgoing = BytesIO()
        conn = SimpleNamespace(settimeout=lambda _: None, makefile=lambda *args: incoming,
                               sendall=outgoing.write)
        web.Handler(conn, ("127.0.0.1", 1), self.server)
        head, _, body = outgoing.getvalue().partition(b"\r\n\r\n")
        self.assertEqual(int(head.split()[1]), status)
        self.assertIn(b"Cache-Control: no-store", head)
        self.assertNotIn(KEY.encode(), outgoing.getvalue())
        self.assertNotIn(b"private-name.pdf", outgoing.getvalue())
        return body if raw or not body else json.loads(body)

    def test_origin_csrf_and_no_change_polling(self):
        self.assertEqual(self.request("/api/config")["csrf"], self.studio.token)
        self.assertEqual(self.request("/api/state?after=0", status=204), b"")
        for headers in ({"Host": "foreign.invalid"}, {"Origin": "https://foreign.invalid"},
                        {"X-Nexus-Token": "wrong"}, {"Sec-Fetch-Site": "cross-site"}):
            self.request("/api/start", upload(), headers=headers, status=403)
        self.assertEqual(self.request("/api/state")["status"], "idle")
        self.request("/.local/wiki-web-last.txt", status=404)

    def test_session_reuse_requires_scope_and_explicit_approval_and_disconnect_revokes(self):
        h={"X-Nexus-Session":"a"*64}
        other={"X-Nexus-Session":"b"*64}
        with patch.object(self.studio,"start",return_value={}) as start:
            self.request("/api/start",upload(),headers=h)
            self.assertTrue(self.request("/api/config",headers=h)["connected"])
            self.assertFalse(self.request("/api/config",headers=other)["connected"])
            self.request("/api/start",upload(key=""),headers=other,status=401)
            self.request("/api/start",upload(key="",approval=""),headers=h,status=403)
            self.request("/api/start",upload(key=""),headers=h)
            self.assertEqual(start.call_args.args[0]["key"],KEY)
            self.assertNotIn(KEY,web.compact(self.studio.state))
            self.request("/api/disconnect",b"",headers=h)
            self.assertIsNone(self.studio.session_key)
            self.request("/api/start",upload(key=""),headers=h,status=401)
            self.assertEqual(start.call_count,2)

    def test_admission_rejects_unapproved_or_stale_edition(self):
        s=self.studio
        name="web-"+"1"*24
        s.archive=self.root/name
        s.state.update(status="done",run=name)
        with patch.object(web,"paid") as paid:
            for run,confirm,approval,status in [(name,"","10",403),("stale","add","10",409),(name,"add","",403)]:
                data=upload(topic=None,expansions=None,run=run,pdf=None,report="/fit/missing.json",
                            confirm=confirm,approval=approval)
                self.request("/api/admit",data,status=status)
            paid.assert_not_called()

    def test_rejects_unapproved_credentials_duplicate_fields_and_invalid_body_before_work(self):
        for fields, status in ((dict(approval=""), 403), (dict(key=""), 400), (dict(key="bad"), 400),
                               (dict(pdf=b"invalid"), 400), (dict(expansions="99"), 400),
                               (dict(topic=KEY), 400), (dict(local_model="unsupported"), 400)):
            self.request("/api/start", upload(**fields), status=status)
        self.request("/api/start", upload().replace(b'name="topic"', b'name="key"'), status=400)
        self.request("/api/start", b"", headers={"Content-Length": str(web._MAX_PDF + 16001)}, status=413)
        with patch.object(web, "spent", return_value=10):
            self.request("/api/start", upload(), status=402)
        self.assertIsNone(self.studio.worker)

    def test_limit_and_usage_are_persistent_and_stale_approvals_fail_closed(self):
        def change(old, new, status=200):
            return self.request("/api/budget", json.dumps(dict(previous=old,limit=new,confirm="change-limit")).encode(),
                                headers={"Content-Type":"application/json"}, status=status)
        change(10, 0, 400)
        change(10, True, 400)
        change(10, 30)
        change(10, 50, 400)
        self.assertEqual(self.request("/api/config")["limit"], 30)
        self.request("/api/start",upload(),status=403)
        with self.assertRaises(PermissionError):
            web.providers.WikiGuard(50,web.providers.agent.MODEL,0,web=True)
        guard=web.providers.WikiGuard(30,web.providers.agent.MODEL,0,web=True)
        guard._hold(125)
        self.assertEqual(self.request("/api/state")["usage"]["pending"],125)
        change(30, 1)
        with self.assertRaises(PermissionError):
            guard._hold(1)
        self.assertEqual(self.request("/api/config")["usage"]["estimated"],0)
        self.assertEqual(web.spent(),.000125)

    def test_web_model_is_allowed_and_uses_its_own_rate(self):
        models=self.request("/api/config")["models"]
        self.assertEqual(len(models),7)
        self.assertEqual(models[-1]["id"],"gpt-6.3-astra")
        self.assertEqual(models[-1]["efforts"],["low","medium","high","xhigh","max"])
        for row in models:
            for level in row["efforts"]:
                self.assertEqual(web.authorize(dict(key=KEY,approval="10",model=row["id"],effort=level)).effort,level)
        for level in ("none","light","pro",""):
            self.request("/api/start",upload(model=models[-1]["id"],effort=level),status=400)
        self.request("/api/start",upload(model="unmetered"),status=400)
        costs=[]
        for name in [row["id"] for row in models]:
            grant=web.authorize(dict(key=KEY,approval="10",model=name))
            self.assertEqual(grant.model,name)
            costs.append(web.providers._price(1_000_000//10,100_000,name))
        self.assertEqual(costs,[525000,1750000,3500000,60000,600000,1200000,4800000])
        self.assertGreater(web.providers._price(272001,1000,models[2]["id"]),
                           web.providers._price(272000,1000,models[2]["id"]))

    def test_disposable_key_and_single_use_launch_handoff(self):
        h={"X-Nexus-Session":"b"*64,"Content-Type":"application/json"}
        self.request("/api/key",json.dumps(dict(key=KEY,remember=True)).encode(),headers=h,status=400)
        self.request("/api/key",json.dumps(dict(key=KEY)).encode(),headers=h)
        self.assertTrue(self.request("/api/config",headers=h)["connected"])
        self.assertFalse(web.Studio(self.root).session("b"*64))
        self.request("/api/disconnect",b"",headers=h)
        self.studio.link_tab("launch",KEY)
        self.assertTrue(self.request("/api/config")["claimable"])
        self.request("/api/key",b'{"claim":true}',headers=h)
        self.request("/api/key",b'{"claim":true}',headers=h,status=400)
        self.assertTrue(self.request("/api/config",headers=h)["connected"])
        self.request("/api/disconnect",b"",headers=h)
        self.assertIsNone(self.studio.session_key)

    def test_combined_uses_confirmed_editions_preserves_shared_ids_and_never_infers_cites(self):
        from unittest.mock import patch
        studio=self.studio
        previous=studio.state
        a,b=["web-"+c*24 for c in ("a","b")]
        records={a:dict(graph=dict(seed="W1")),b:dict(graph=dict(seed="W2"))}
        def project(folder,record):
            uid=record["graph"]["seed"]
            return dict(seed=uid,result="test",topic="test",nodes=[dict(id=uid),dict(id="W3")],
                        edges=[dict(source=uid,target="W3",kind="cites")],
                        readings=[dict(linked_work="W3")],relations=[])
        with patch.object(web,"verify") as verified,patch.object(web,"complete",side_effect=project),patch.object(
                web,"read",side_effect=lambda p:records[p.parent.name]):
            for invalid in (["../x",b],[a,a],[a]):
                with self.assertRaises(ValueError):
                    studio.combined(invalid)
            verified.assert_not_called()
            data=self.request("/api/history/combined",json.dumps(dict(runs=[a,b])).encode(),headers={"Content-Type":"application/json"})
            self.assertEqual(verified.call_count,2)
            self.assertIs(studio.state,previous)
            self.assertIsNone(studio.archive)
            self.assertFalse(studio.pointer.exists())
            self.assertEqual(len(data["nodes"]),3)
            self.assertEqual([r["id"] for r in data["nodes"] if r["anchor"]],["W1","W2"])
            self.assertEqual(data["nodes"][1]["origins"],[a,b])
            self.assertEqual(len(data["readings"]),1)
            self.assertEqual([e["target"] for e in data["edges"]],["W3","W3"])
            self.assertEqual(data["relations"],[])

    def test_one_chat_route_checks_scope_and_rejects_stale_plans(self):
        studio=self.studio
        name="web-"+"2"*24
        studio.state.update(status="done",seq=4,run=name,seed="Synthetic",nodes=[dict(id="W1",title="Synthetic")])
        headers={"Content-Type":"application/json","X-Nexus-Session":"a"*64}
        def turn(code,**updates):
            data=dict(run=name,seq=4,display={},approval="10",question="Compare",confirm="plan-workspace")
            data.update(updates)
            return self.request("/api/chat/plan",json.dumps(data).encode(),headers=headers,status=code)
        with patch.object(web,"paid") as paid, patch("nexus_resume.wiki_workspace.plan") as plan:
            turn(401)
            studio.link_tab("a"*64,KEY)
            turn(403,confirm="")
            turn(409,seq=9)
            turn(403,approval="1")
            turn(400,question=KEY)
            paid.assert_not_called()
            plan.return_value=dict(steps=[dict(op="research",run=name,mode="citing")],runs=[],summary="Start")
            result=turn(200)
            self.assertEqual(studio.dispatch_ticket[1]["ticket"],result["steps"][0]["ticket"])
            self.assertIsNone(studio.planning)
            def change(*args):
                studio.state["seq"]+=1
                return plan.return_value
            plan.side_effect=change
            turn(409)
            self.assertIsNone(studio.dispatch_ticket)
            self.assertIsNone(studio.planning)

    def test_interrupt_targets_one_tab_and_turn_across_plan_ticket_and_research(self):
        studio=self.studio
        handle="a"*64
        name="web-"+"7"*24
        studio.state.update(status="done",seq=4,run=name,seed="Example")
        studio.link_tab(handle,KEY)
        headers={"Content-Type":"application/json","X-Nexus-Session":handle}
        def stop(turn,code=200,user=handle):
            return self.request("/api/chat/interrupt",json.dumps(dict(turn=turn)).encode(),
                headers={**headers,"X-Nexus-Session":user},status=code)
        def send(turn,code):
            data=dict(run=name,seq=4,display={},approval="10",question="Read",confirm="plan-workspace",turn=turn)
            return self.request("/api/chat/plan",json.dumps(data).encode(),headers=headers,status=code)
        old,new="1"*64,"2"*64
        stop(old,401,"b"*64)
        stop("",400)
        with patch.object(web,"paid") as paid,patch("nexus_resume.wiki_workspace.plan") as plan:
            stop(old)
            send(old,409)
            paid.assert_not_called()
            plan.return_value=dict(steps=[dict(op="research",run=name,mode="citing")],runs=[],summary="Start")
            def interrupt(*args):
                stop(old)
                self.assertFalse(studio.planning.is_set())
                stop(new)
                self.assertTrue(studio.planning.is_set())
                return plan.return_value
            plan.side_effect=interrupt
            send(new,409)
            self.assertIsNone(studio.dispatch_ticket)
            plan.side_effect=None
            send("3"*64,200)
            stop(new)
            self.assertIsNotNone(studio.dispatch_ticket)
            stop("3"*64)
            self.assertIsNone(studio.dispatch_ticket)
            studio.state.update(status="running")
            studio.research_turn=(handle,"4"*64,studio.stop_event)
            self.assertFalse(stop(new)["stopping"])
            self.assertFalse(studio.stop_event.is_set())
            self.assertTrue(stop("4"*64)["stopping"])
            self.assertTrue(studio.stop_event.is_set())

    def test_supervisor_cost_gate_stale_edition_and_worker_recovery(self):
        s=self.studio
        name="web-"+"1"*24
        s.archive=self.root/name
        s.state.update(status="done",run=name,nodes=[dict(id="W1",title="Paper")],steps=dict(options=[]))
        q="최신에는 어떻게 진행되고 있지? 새로운 논문을 가져와서 진행해봐"
        headers={"Content-Type":"application/json","X-Nexus-Session":"a"*64}
        def command(status,**kw):
            data=dict(run=name,question=q,approval="10",confirm="supervise-current-edition")
            return self.request("/api/chat/research",json.dumps(dict(data,**kw)).encode(),headers=headers,status=status)
        with patch.object(web,"paid") as paid:
            self.request("/api/chat",json.dumps(dict(question=q,run=name)).encode(),headers=headers,status=400)
            command(401)
            s.link_tab("a"*64,KEY)
            command(403,approval="")
            command(403,confirm="answer")
            command(409,run="old")
            command(400,question="sk-"+"b"*30)
            command(400,paper="W2")
            paid.assert_not_called()
            with patch.object(web,"verify",side_effect=ValueError("changed")):
                command(403)
                s.dispatch_ticket=("a"*64,dict(mode="discover",ticket="approved",run=name),q,web.providers.agent.MODEL,web.providers.efforts(web.providers.agent.MODEL)[0],10)
                start=command(200,ticket="approved")
                self.assertEqual(start["status"],"running")
                s.worker.join(5)
                self.assertEqual(s.state["run"],name)
                self.assertEqual(s.state["status"],"done")
                self.assertTrue(s.state["error"])
                paid.assert_not_called()

    def test_supervisor_tools_are_scoped_to_verified_records_and_display(self):
        from nexus_resume import wiki_master as m
        study=dict(graph=dict(seed="W1",nodes=[dict(id="W1",title="Paper",year=2025)]),
                   topic="Evidence",readings=[dict(title="Paper",category="분석",thesis="Trial")])
        self.assertTrue(m.suggestion("최신 논문을 가져와서 진행해봐"))
        self.assertTrue(m.online_order("여기서 deepseek r1에 대해서 새로운 인용 논문이 있는지 인터넷 서칭해주고 관련해서 추가로 지도에 넣어줘"))
        self.assertFalse(m.online_order("인터넷 서칭해도 추가하지 마세요"))
        for q in ("최신 논문이 뭐야?", "논문을 찾아 추가하지 마", "새 논문 검색 방법을 알려줘"):
            self.assertFalse(m.suggestion(q))
        def fake_graph(model,s,role,handoff,methods,permissions,**kw):
            s["plans"].append([dict(content="작업 선택")])
            tools={f.__name__:f for f in methods}
            self.assertNotIn("read_next",permissions(s,role))
            if "검색해" in handoff["message"]:
                tools["scan_recent"]("")
                self.assertIn("error",tools["prioritize"](["W99"],"unknown"))
                tools["prioritize"](["W2"],"후속 연구")
            elif "보여" in handoff["message"]:
                self.assertIn("error",tools["show_map"](["false"],[],[],[],"","","","x"))
                tools["show_map"](["분석"],["supports"],["tags"],[],"years","graph","2025","범주 선택")
            else:
                self.assertEqual(permissions(s,role),{"use_wiki"})
                tools["use_wiki"]("현황 확인")
        with patch.object(m,"graph",side_effect=fake_graph),patch.object(m,"recent",return_value=[
                dict(id="W2",title="Example",year=2026,abstract="Proof")]) as lookup:
            def run(q):
                return m.dispatch(None,study,[],q,"","",lambda *args:None,lambda:None)
            self.assertEqual(run("논문을 추가하지 마")["action"],"answer")
            self.assertEqual(run("그래프로 보여줘")["map"]["kinds"],["supports"])
            self.assertEqual(run("최신 논문 검색해")["ids"],["W2"])
            lookup.assert_called_once()

    def test_plan_lookup_uses_only_selected_verified_candidates(self):
        from nexus_resume import wiki_seed
        with patch.object(wiki_seed.wiki_provider,"structured",side_effect=[
                ({"queries":["test data"]},{}),({"works":["W2"]},{})]), \
             patch.object(wiki_seed.citations,"_get",return_value={"results":[{"id":"W2","title":"test"}]}), \
             patch.object(wiki_seed,"acquire",return_value={}),patch.object(wiki_seed,"verify_work") as check:
            result=wiki_seed.anchor("plan","test data",None,lambda *a:None,Event())
            self.assertEqual(result,"W2")
            check.assert_called_once()
        for args in (dict(mode="plan"),dict(mode="plan",pdf=None,topic=""),dict(mode="title",pdf=None,query="")):
            self.request("/api/start",upload(**args),status=400)

    def test_folder_requires_public_pdf_set_and_explicit_new_wiki_approval(self):
        def batch(**changes):
            return upload(**dict(dict(pdf=None,paper0=PDF,expansions=None,confirm="build-new-collection"),**changes))
        with patch.object(self.studio,"_collection") as worker:
            self.request("/api/collection",batch(confirm="other"),status=403)
            self.request("/api/collection",batch(paper0=b"not PDF"),status=400)
            self.request("/api/collection",batch(paper2=PDF),status=400)
            self.request("/api/collection",batch(paper1=PDF,key="invalid"),status=400)
            self.request("/api/start",batch(),status=400)
            worker.assert_not_called()
            self.request("/api/collection",batch(paper1=PDF,model="gpt-6.2-sol",effort="medium"))
            self.studio.worker.join(5)
            worker.assert_called_once_with([PDF,PDF],fixtures.TOPIC,web.Grant(KEY,10,"gpt-6.2-sol","medium"))
            self.request("/api/history/open",b'{"run":"invalid"}',headers={"Content-Type":"application/json"},status=409)

    def test_duplicate_active_research_and_stop_before_model(self):
        waiting, release = Event(), Event()
        def identify(path):
            waiting.set()
            self.assertTrue(release.wait(5))
            return "10.18653/v1/2020.fixture.1"
        with patch.object(web, "identify_pdf", side_effect=identify), patch.object(web, "paid") as paid:
            self.assertEqual(self.request("/api/start", upload())["status"], "running")
            try:
                self.assertTrue(waiting.wait(3))
                self.request("/api/start", upload(), status=409)
                self.assertEqual(self.request("/api/stop", b"")["status"], "stopping")
            finally:
                release.set()
                self.studio.worker.join(5)
            paid.assert_not_called()
        self.assertEqual(self.request("/api/state")["status"], "cancelled")
        self.assertFalse(self.studio.pointer.exists())
        self.assertEqual(list(self.root.rglob("*.pdf")), [])

    def test_exactly_one_document_and_only_canonical_arxiv_addresses(self):
        with patch.object(web, "_download") as fetch:
            self.request("/api/start", upload(link=LINK), status=400)
            self.request("/api/start", upload(pdf=None), status=400)
            for bad in ("", "http://arxiv.org/pdf/1706.03762", "https://arxiv.org.example/abs/1706.03762",
                        "https://arxiv.org:443/abs/1706.03762", "https://arxiv.org@other.invalid/pdf/1706.03762",
                        "https://arxiv.org/abs/1706.03762.pdf", "https://arxiv.org/abs/1713.03762",
                        "https://arxiv.org/pdf/1706.03762v0", LINK+"?x=1", LINK+"#page=1",
                        LINK+"%0A", LINK+"/../other", LINK+"/"):
                self.request("/api/start", upload(pdf=None, link=bad), status=400)
            fetch.assert_not_called()
        for path, target in (("abs/1706.03762", "1706.03762"), ("pdf/0704.1234", "0704.1234"),
                             ("abs/1706.03762v2", "1706.03762v2"), ("pdf/1706.03762.pdf", "1706.03762")):
            self.assertEqual(web.arxiv_pdf_id("https://arxiv.org/"+path), target)

    def test_unstamped_pdf_requires_matching_full_public_edition(self):
        text="A model of textual inference\nExample Authors\n"+"Public test evidence. "*28
        path=self.root/"local.pdf"
        path.write_bytes(b"%PDF-unstamped")
        marker="\narXiv:2501.12948v1  [cs.CL]  22 Jan 2025"
        row=dict(id="W1",title="A model of textual inference",doi="10.48550/arxiv.2501.12948")
        for end in ("different", "same"):
            with patch("nexus_resume.citations._list",return_value=([row],1)) as lookup, \
                 patch("nexus_resume.wiki_pdf._pages",side_effect=lambda raw:
                       [text,"same"] if raw==b"%PDF-unstamped" else [text+marker,end]):
                if end=="same":
                    self.assertEqual(web.match_public_pdf(path,lambda *a,**k:PDF,lambda:None),("2501.12948",PDF))
                else:
                    with self.assertRaisesRegex(ValueError,"No verified edition"):
                        web.match_public_pdf(path,lambda *a,**k:PDF,lambda:None)
                lookup.assert_called_once_with("title.search:a model of textual",8,online=True)

    def test_mismatched_paper_version_or_invalid_download_stops_before_model(self):
        for raw, marker in ((PDF, "1706.12345v2"), (PDF, "1706.03762v1"), (b"<html>", "1706.03762v2")):
            with patch.object(web, "_download", return_value=raw) as fetch, \
                    patch("nexus_resume.wiki_pdf._pages", return_value=["arXiv:"+marker]), \
                    patch.object(web, "paid") as paid:
                self.request("/api/start", upload(pdf=None, link=LINK))
                self.studio.worker.join(5)
                self.assertEqual(self.request("/api/state")["status"], "error")
                fetch.assert_called_once_with("arxiv.org", "/pdf/1706.03762v2", web._MAX_PDF, online=True)
                paid.assert_not_called()

    def test_provider_error_never_echoes_credentials(self):
        with patch.object(web, "identify_pdf", return_value="10.18653/v1/2020.fixture.1"), \
                patch.object(web, "paid", side_effect=ValueError(KEY)):
            self.request("/api/start", upload())
            self.studio.worker.join(5)
        self.assertEqual(self.request("/api/state")["status"], "error")

    def test_sample_is_only_the_fixed_pdf_and_download_is_bounded(self):
        with patch.object(web, "_download", return_value=PDF) as download:
            self.assertEqual(self.request("/sample.pdf", raw=True), PDF)
            download.assert_called_once_with("arxiv.org", "/pdf/" + web.SAMPLE, web._MAX_PDF, online=True)
        with patch.object(web, "_download", return_value=b"<html>"):
            self.request("/sample.pdf", status=400)

    def test_public_demo_and_free_evidence_chat_without_a_key(self):
        demo = web.ROOT / "demo"
        if not demo.is_dir():
            demo = web.ROOT / "runs/wiki-atlas/demo"
        if not demo.is_dir():
            self.skipTest("No bundled public example")
        self.studio.demo = demo
        with patch.object(web, "paid", side_effect=AssertionError("public example must be free")):
            state = self.request("/api/demo")
            self.assertTrue(state["readings"])
            self.assertTrue(state["relations"])
            self.assertEqual(self.request("/api/state")["status"], "idle")
            data = json.dumps(dict(question="기준 논문의 핵심 주장은?", demo=True)).encode("utf8")
            self.request("/api/chat", data, headers={"Content-Type": "application/json"},status=400)
            self.assertTrue(self.request("/demo/wiki/_index.md", raw=True))
            self.request("/demo/wiki/../study.json", status=404)

    def test_incremental_reading_requires_a_current_edition_specific_opt_in(self):
        studio = self.studio
        name = "web-" + "0"*24
        studio.archive = self.root / name
        studio.state.update(status="done", run=name, steps=dict(options=[dict(id="W8")]))
        headers = {"Content-Type": "application/json"}
        with patch.object(web, "paid") as paid:
            for update, status in [({"run": "other"},409), ({"approval":"no"},403), ({"focus":"W9"},400)]:
                data = dict(key=KEY, approval="10", run=name, focus="W8")
                data.update(update)
                self.request("/api/continue",json.dumps(data).encode(),headers=headers,status=status)
            paid.assert_not_called()
        with patch.object(web, "paid", side_effect=ValueError(KEY)):
            self.request("/api/continue", json.dumps(dict(key=KEY,approval="10",run=name,focus="auto")).encode(),
                         headers=headers)
            studio.worker.join(5)
        current = self.request("/api/state")
        self.assertEqual(current["status"],"done")
        self.assertEqual(current["run"],name)
        self.assertTrue(current["error"])

    @unittest.skipUnless(SDK and find_spec("pypdf"),"Deep Agents SDK required")
    def test_http_admission_creates_new_verified_edition_and_keeps_old_result(self):
        cache=self.root/"cache"
        for module in (wiki_read,wiki_harness):
            self.enterContext(patch.object(module,"CACHE",cache))
        self.enterContext(patch.object(wiki_queue,"ROOT",self.root))
        data=fixtures.sample(4,refs=[5],citing=[6])
        for n in data["nodes"]:
            doc=fixtures.publication(int(n["id"][1:]))
            n.update(doi=doc["doi"],title=doc["title"],year=doc["year"],authors=[doc["author"]])
        self.enterContext(patch("nexus_resume.citations.discover",side_effect=[
            fixtures.discover("W1",online=True,include_overlap=True),data]))
        self.enterContext(patch.object(wiki_harness,"acquire",side_effect=fixtures.Harness.get_doc))
        self.enterContext(patch.object(web,"paid",return_value=nullcontext(fixtures.offline_model([]))))
        self.request("/api/start",upload(pdf=paper_pdf(),focus="auto"))
        self.studio.worker.join(12)
        before=self.request("/api/state")
        seed=before["nodes"][0]["id"]
        candidate=data["nodes"][0]
        result=dict(title=candidate["title"],verdict="partial",reason="표본 비교",uses=["방법 대조"],
                    limits=["표본"],sources=[dict(id="W4",claim="새 방법"),dict(id=seed,claim="비교 기준")],challenge="데이터 차이",
                    receipts=["a"*64,"b"*64])
        with patch("nexus_resume.citations._resolve",return_value=candidate),patch("nexus_resume.wiki_fit.assess",return_value=result):
            self.request("/api/fit",upload(topic=None,expansions=None,run=before["run"],pdf=paper_pdf(candidate["doi"])))
            self.studio.worker.join(12)
        current=self.request("/api/state")
        self.assertTrue(current["fits"],current["error"])
        form=dict(topic=None,expansions=None,pdf=None,run=before["run"],report=current["fits"][0]["report"])
        self.request("/api/admit",upload(**form),status=403)
        def decide(action):
            body=json.dumps(dict(action=action,work="W4",run=before["run"])).encode()
            return self.request("/api/profile",body,headers={"Content-Type":"application/json"})
        self.assertEqual(decide("reject")["items"][0]["state"],"reject")
        with patch.object(web,"paid") as entry:
            self.request("/api/admit",upload(**form,confirm="add"),status=409)
            entry.assert_not_called()
        self.assertEqual(self.request("/api/state")["run"],before["run"])
        self.assertEqual(decide("reopen")["items"][0]["state"],"review")
        self.request("/api/admit",upload(**form,confirm="add"))
        self.studio.worker.join(15)
        after=self.request("/api/state")
        self.assertNotEqual(after["run"],before["run"],after["error"])
        self.assertEqual(after["steps"]["previous"],before["result"])
        self.assertTrue(self.request(before["result"],raw=True))
        self.assertTrue(after["relations"][0]["expanded_points"]["source"]["quote"])
        self.assertEqual(after["audit"]["admissions"][0]["id"],"W4")
        self.request("/api/admit",upload(**form,confirm="add"),status=409)
        self.assertEqual(web.Studio(self.root).snapshot()["run"],after["run"])

    def test_attachment_separate_approval_and_verified_report_with_deduplication(self):
        s = self.studio
        run = "web-" + "1"*24
        s.archive = self.root / run
        s.state.update(status="done", run=run, readings=[dict(linked_work="W1")])
        def form(**params):
            return upload(topic=None,expansions=None,run=run,**params)
        self.request("/api/fit",form(approval=""),status=403)
        sample = dict(graph=dict(nodes=[dict(id="W1")]),topic="attention",input_document=dict(id="upload-original"))
        doc = dict(linked_work="W2",sha256=sha256(PDF).hexdigest())
        result = dict(title="follow-up",verdict="partial",reason="실험 범위가 다릅니다.",uses=[],limits=[],
                      sources=[],challenge="데이터셋이 다릅니다.",receipts=[])
        with patch.object(web,"verify"), patch.object(web,"read",return_value=sample), \
                patch.object(web,"paid",return_value=nullcontext(None)) as paid, \
                patch.object(web,"attachment",return_value=doc), \
                patch("nexus_resume.wiki_fit.assess",return_value=result) as assess:
            self.assertEqual(self.request("/api/fit",form())["phase"],"fit")
            s.worker.join(5)
            self.request("/api/fit",form(),status=409)
            paid.assert_called_once()
            assess.assert_called_once()
        current = self.request("/api/state")
        self.assertEqual((current["status"],current["run"]),("done",run))
        report = self.request(current["fits"][0]["report"])
        self.assertEqual(report["verdict"],"partial")
        self.assertEqual(s.load_reports(s.archive,web.digest(sample)),[report])
        self.assertFalse(s.load_reports(s.archive,"different"))
        self.assertNotIn(KEY,web.compact(report))
        self.assertEqual(list(self.root.rglob("*.pdf")),[])

    @unittest.skipUnless(SDK, "Deep Agents SDK required")
    def test_stop_at_provider_boundary_precedes_billing(self):
        stop = Event()
        with web.paid(web.authorize(dict(key=KEY, approval="10")), stop) as model:
            guard = web.providers.checked_guard(model)
            stop.set()
            with self.assertRaises(CancelledError):
                guard.check(None)
        self.assertEqual(web.spent(), 0)

    @unittest.skipUnless(SDK and find_spec("pypdf"), "Deep Agents SDK and PDF parser required")
    def test_real_graph_and_live_notes_to_verified_download_with_offline_public_fixtures(self):
        self.complete_research()

    @unittest.skipUnless(SDK and find_spec("pypdf"), "Deep Agents SDK and PDF parser required")
    def test_versioned_arxiv_link_enters_the_same_verified_research_graph(self):
        self.complete_research(link=LINK)

    def complete_research(self, link=None):
        cache = self.root / "cache"
        for module in (wiki_read, wiki_harness):
            self.enterContext(patch.object(module, "CACHE", cache))
        self.enterContext(patch.object(wiki_queue, "ROOT", self.root))
        document = paper_pdf("arXiv:1706.03762v2" if link else None)
        graph = fixtures.discover("W1", online=True, include_overlap=True)
        if link:
            graph["nodes"][0].update(doi="10.48550/arxiv.1706.03762", arxiv_id="1706.03762")
        fetch = self.enterContext(patch.object(web, "_download", return_value=document))
        discover = self.enterContext(patch("nexus_resume.citations.discover", return_value=graph))
        self.enterContext(patch.object(wiki_harness, "acquire", return_value=fixtures.publication(2)))
        model = fixtures.offline_model([])
        paid = self.enterContext(patch.object(web, "paid", return_value=nullcontext(model)))
        adding, release = Event(), Event()
        update = self.studio.update
        def pause(event, **changes):
            update(event, **changes)
            if "reading" in event and not adding.is_set():
                adding.set()
                self.assertTrue(release.wait(5))
        self.enterContext(patch.object(self.studio, "update", side_effect=pause))
        self.request("/api/start", upload(pdf=None if link else document, link=link))
        try:
            self.assertTrue(adding.wait(12), self.studio.state["detail"])
            live = self.request("/api/state")
            self.assertEqual((live["status"], len(live["nodes"]), len(live["readings"])), ("running", 2, 1))
            self.assertIsNone(live["download"])
            self.assertEqual(list(self.root.rglob("*.pdf")), [])
        finally:
            release.set()
            self.studio.worker.join(12)
        paid.assert_called_once_with(web.Grant(KEY, 10), self.studio.stop_event)
        if link:
            fetch.assert_called_once_with("arxiv.org", "/pdf/1706.03762v2", web._MAX_PDF, online=True)
            self.assertEqual(discover.call_args.args[0], "1706.03762")
        else:
            fetch.assert_not_called()
        done = self.request("/api/state")
        self.assertEqual(done["status"], "done", done["detail"])
        self.assertEqual((len(done["readings"]), len(done["relations"])), (2, 1),
                         [e["detail"] for e in done["events"] if e["phase"] in ("read", "harvest")])
        self.assertEqual(web.Studio(self.root).snapshot()["result"], done["result"])
        self.assertEqual(self.request("/api/history")["items"][0]["run"],done["run"])
        same=self.request("/api/start",upload(pdf=None if link else document,link=link))
        self.assertTrue(same["reused"])
        self.assertEqual(same["run"],done["run"])
        self.assertEqual(paid.call_count,1)
        h={"Content-Type":"application/json"}
        self.request("/api/history/open",b'{"run":"../other"}',headers=h,status=400)
        reopened=self.request("/api/history/open",json.dumps({"run":done["run"]}).encode(),headers=h)
        self.assertGreater(reopened["seq"],done["seq"])
        self.assertEqual(reopened["seed"],done["seed"])
        study = web.read(self.studio.archive / "study.json")
        self.assertEqual(done["verdict"], study["status"])
        self.assertEqual(done["events"][-2]["phase"], "verify")
        blocked = web.complete(self.studio.archive, dict(study, status="blocked"))
        self.assertEqual(blocked["verdict"], "blocked")
        self.assertNotEqual(blocked["label"], done["label"])
        self.assertEqual(study["readings"][0]["id"], "upload-" + sha256(document).hexdigest())
        self.assertEqual(study["readings"][0]["points"][0]["label"], "제공 PDF 1쪽")
        study["input_document"]["linked_work"] = "W2"
        with self.assertRaisesRegex(ValueError, "PDF mismatch"):
            wiki_harness.verify_harness(study)
        self.assertIn(b"<html", self.request(done["result"], raw=True))
        self.assertTrue(self.request(done["result"].replace("index.html", "wiki/_index.md"), raw=True))
        with ZipFile(BytesIO(self.request(done["download"], raw=True))) as archive:
            self.assertIn("wiki/_index.md", archive.namelist())
            for item in archive.namelist():
                self.assertNotIn(KEY.encode(), archive.read(item))
                self.assertNotIn(b"private-name.pdf", archive.read(item))
                self.assertFalse(item.endswith(".pdf"))
        self.assertEqual(list(self.root.rglob("*.pdf")), [])
        for path in self.root.rglob("*"):
            if path.is_file():
                self.assertNotIn(KEY.encode(), path.read_bytes())
        if link:
            self.check_replay(done)
        (self.studio.archive / "study.json").write_text("{}", encoding="utf8")
        self.request(done["download"], status=400)
        self.assertEqual(web.Studio(self.root).snapshot()["status"], "idle")

    def check_replay(self, done):
        copytree(self.studio.archive, self.root / "neurips")
        timeline = self.root / "evidence" / "timeline.json"
        timeline.parent.mkdir()
        timeline.write_text(json.dumps(done["events"]), encoding="utf8")
        self.server.studio = web.Studio(self.root)
        self.assertTrue(self.request("/api/config")["replay"])
        replay = self.request("/api/replay")
        self.assertEqual(replay["events"], done["events"])
        self.assertEqual(replay["result"], "/neurips/index.html")
        self.assertIn(b"<html", self.request(replay["result"], raw=True))
        self.assertEqual(self.request("/api/state")["result"], done["result"])
        timeline.write_text(json.dumps(done["events"][:1]), encoding="utf8")
        self.server.studio = web.Studio(self.root)
        self.request("/api/replay", status=400)
