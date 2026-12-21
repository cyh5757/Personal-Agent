import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch, MagicMock
from urllib.parse import parse_qs, urlsplit

from nexus_resume import wiki_drive as drive, wiki_web as web
from nexus_resume.wiki_trail import Trail


class DriveTests(TestCase):
    def setUp(self):
        self.cloud = drive.Drive()
        self.tab = "f"*64
        self.host = "127.0.0.1:41603"
        self.client = dict(client_id="temporary.apps.googleusercontent.com", client_secret="example")
        self.uid = "publicPaper_123"

    def action(self, op, **fields):
        return self.cloud.action(self.tab, self.host, dict(op=op, **fields))

    def connect(self):
        login = self.action("connect",installed=self.client)
        params = parse_qs(urlsplit(login["url"]).query)
        self.assertEqual(params["scope"],[drive.SCOPE])
        self.assertNotIn("client_secret",params)
        self.assertEqual(params["code_challenge_method"],["S256"])
        self.assertEqual(params["access_type"],["online"])
        return dict(state=params["state"],code=["test"])

    @patch.object(drive,"_request")
    def test_consent_list_select_revoke(self, req):
        args = self.connect()
        self.assertFalse(self.cloud.callback(dict(state=["unknown"],code=["test"])))
        req.assert_not_called()
        req.return_value = dict(access_token="sample",scope=drive.SCOPE)
        self.assertTrue(self.cloud.callback(args))
        self.assertIn("code_verifier",req.call_args.kwargs["form"])
        self.assertFalse(self.cloud.callback(args))
        self.assertTrue(self.action("status")["connected"])
        self.assertFalse(self.cloud.action("a"*64,self.host,dict(op="status"))["connected"])
        with self.assertRaises(drive.DriveError):
            self.action("get",id=self.uid)
        pdf = dict(name="a.pdf",id=self.uid,size="20",capabilities=dict(canDownload=True))
        req.return_value = dict(files=[pdf,dict(pdf,size=drive.LIMIT+1),dict(pdf,capabilities={})])
        self.assertEqual(len(self.action("list",q="a'b")["files"]),1)
        query = parse_qs(urlsplit(req.call_args.args[0]).query)["q"][0]
        self.assertIn("a\\'b",query)
        self.assertIn("application/pdf",query)
        req.return_value = b"%PDF-1.5"
        self.assertEqual(self.action("get",id=self.uid),req.return_value)
        self.assertEqual(req.call_args.kwargs["token"],"sample")
        self.assertFalse(self.action("disconnect")["connected"])
        with self.assertRaises(drive.DriveError):
            self.action("get",id=self.uid)

    @patch.object(drive,"_request")
    def test_no_callback_after_cancel_or_expiry(self, req):
        a = self.connect()
        self.action("disconnect")
        self.assertFalse(self.cloud.callback(a))
        b = self.connect()
        with patch.object(drive.time,"monotonic",return_value=10**13):
            self.assertFalse(self.cloud.callback(b))
        req.assert_not_called()
        with self.assertRaises(drive.DriveError):
            self.cloud.action(self.tab,"untrusted.test",dict(op="connect",installed=self.client))

    @patch.object(drive,"_request")
    def test_public_target_and_no_credentials(self, req):
        for url in ("http://drive.google.com/open?id="+self.uid,
                    "https://drive.google.com@invalid.test/open?id="+self.uid,
                    "https://drive.google.com/drive/folders/"+self.uid,
                    "https://drive.google.com/open?id=..%2Ffiles"):
            with self.assertRaises(drive.DriveError):
                self.action("shared",url=url)
        req.assert_not_called()
        self.action("shared",url="https://drive.google.com/file/d/"+self.uid+"/view?usp=sharing")
        self.assertEqual(urlsplit(req.call_args.args[0]).hostname,"drive.usercontent.google.com")
        self.assertEqual(req.call_args.kwargs,dict(pdf=True))

    @patch.object(drive.urllib.request,"build_opener")
    def test_wrong_content_and_redirect(self, mock):
        mock.return_value.open.return_value.__enter__.return_value.read.return_value=b"<html>"
        with self.assertRaises(drive.DriveError):
            drive._request(drive.API,pdf=True)
        self.assertIsNone(drive.NoRedirect().redirect_request(None,None,302,"",{},"https://other.test"))


class Receipts(TestCase):
    def test_selector_retries_are_recorded_once_without_arguments(self):
        with TemporaryDirectory() as folder:
            trail=Trail(Path(folder))
            trail.job="approved"
            prior=dict(id="old",tool="write_todos")
            retry=dict(id="1",tool="plan_branch",ok=False,arguments="sensitive")
            ok=dict(retry,id="2",ok=True)
            study=dict(readings=[],graph=dict(nodes=[{}]),calls=[prior],
                       focus=dict(agent=dict(calls=[prior,retry,ok])))
            trail.publication(Path("v2"),study,Path("v1"),dict(calls=[prior]))
            rows=[e for e in trail.rows if e["action"]=="agent_tool"]
            self.assertEqual([e["ok"] for e in rows],[False,True])
            self.assertTrue(all(e["stage"]=="selection" for e in rows))
            self.assertNotIn("sensitive",json.dumps(rows))

    def test_minimal_tool_receipt_and_cancellation(self):
        with TemporaryDirectory() as folder:
            trail=Trail(Path(folder))
            grant=SimpleNamespace(limit=2,model="test",key="never-save-this")
            ref=trail.approved("start",grant,fingerprint="abc")
            reading=dict(linked_work="W5",points=[dict(label="6쪽",claim="never-save-this")])
            call=dict(id="1",tool="lookup",role="master",arguments=dict(private="never-save-this"),receipt="hash")
            trail.publication(Path("v"),dict(readings=[reading],graph=dict(nodes=[{}]),calls=[call]),None,{})
            self.assertIsNone(trail.job)
            trail.approved("more",grant)
            trail.finish("cancelled")
            events=Trail(Path(folder)).report()["events"]
            self.assertNotIn("never-save-this",json.dumps(events))
            self.assertEqual([e["action"] for e in events],["scope_checked","agent_tool","verified_read","published","scope_checked","cancelled"])
            self.assertTrue(all(e["job"]==ref for e in events[:4]))
            self.assertEqual(events[2]["anchors"],["6쪽"])

    def test_recheck_does_not_accept_foreign_run(self):
        studio=MagicMock(archive=Path("local"),state=dict(status="done"))
        with self.assertRaises(web.Problem):
            web.Studio.audit_previous(studio,dict(run="other"))

    @patch.object(web,"spent",return_value=0)
    @patch.object(web.providers,"web_limit",return_value=2)
    def test_quota_separate_from_throttle(self,*_):
        rate=type("OpenAIRateLimitError",(Exception,),{})("provider")
        self.assertIn("429",web.describe(rate,"read"))
        rate.code="credit_balance_exhausted"
        self.assertIn("잔액",web.describe(rate,"read"))
        wrapped=RuntimeError("request failed")
        wrapped.__cause__=ValueError("Provider quota exhausted")
        self.assertIn("잔액",web.describe(wrapped,"read"))
