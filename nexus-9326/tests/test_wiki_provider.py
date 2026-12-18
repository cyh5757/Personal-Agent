"""Transport, spend, and model attribution without real credentials or paid calls."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, redirect_stderr, redirect_stdout
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.util import find_spec
from io import StringIO
import json
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from unittest.mock import patch
from uuid import uuid4

from nexus_resume import agent, wiki_start as launcher, wiki_provider as providers
from nexus_resume.research_protocol import digest

DUMMY = "sk-" + "example" * 4
SCHEMA = dict(type="object", properties={"ok": {"type": "boolean"}},
              additionalProperties=False, required=["ok"])
PAID = "--approve-research-usd-10"
LOCAL = ["--local-model", "fixture:8b"]


def args(*flags):
    parser = argparse.ArgumentParser()
    parser.add_argument("--public-search", action="store_true")
    providers.add_provider_args(parser)
    return parser.parse_args(["--public-search", *flags])


def response(body, *, answer=None, call=None):
    msg = dict(role="assistant", content=json.dumps(answer or {"ok": True}))
    if call:
        name, params = call
        msg.update(content=None, tool_calls=[dict(type="function", id=uuid4().hex,
                   function=dict(name=name, arguments=json.dumps(params)))])
    return dict(id=uuid4().hex, created=0, model=body["model"], object="chat.completion",
                choices=[dict(index=0, message=msg, finish_reason="tool_calls" if call else "stop")],
                usage=dict(prompt_tokens=100, completion_tokens=10, total_tokens=110))


class Flags(unittest.TestCase):
    def test_release_hides_and_rejects_inactive_provider(self):
        self.assertFalse(providers.LOCAL_LLM_ENABLED)
        parser = argparse.ArgumentParser()
        providers.add_provider_args(parser)
        for flag in ("--local-model", "--local-port"):
            self.assertNotIn(flag, parser.format_help())
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit) as rejected:
                parser.parse_args([flag, "11434"])
            self.assertEqual(rejected.exception.code, 2)
        output = StringIO()
        with patch.object(providers, "_cumulative", return_value=0), redirect_stdout(output), \
             patch("builtins.input", return_value="로컬") as prompt:
            self.assertFalse(providers.interactive_provider(args()))
        prompt.assert_called_once()
        self.assertNotIn("로컬", output.getvalue() + prompt.call_args.args[0])

    def test_inactive_provider_blocked_before_key_read_and_at_transport(self):
        with patch.object(providers, "_credential", side_effect=AssertionError("no key read")):
            for name, value in (("local_model", "fixture"), ("local_port", 11434)):
                opts = args(PAID)
                setattr(opts, name, value)
                with self.assertRaises(PermissionError):
                    providers.provider(opts)
        with self.assertRaises(PermissionError):
            providers.WikiGuard(0, "fixture", 11434)
        with patch.object(providers, "LOCAL_LLM_ENABLED", True):
            prior = providers.WikiGuard(0, "fixture", 11434)
        with self.assertRaises(PermissionError):
            prior.check(None)

    @patch.object(providers, "LOCAL_LLM_ENABLED", True)
    def test_no_approval_or_mixed_providers(self):
        with patch.object(providers, "_credential", side_effect=AssertionError("unexpected API key read")):
            self.assertIsNone(providers.provider(args()))
            partial = args(PAID)
            partial.public_search = False
            mixed = args(*LOCAL)
            mixed.approve_research_usd_5 = True
            for options in [partial, mixed, args(*LOCAL, "--key-file", "example"), args("--key-file", "example")]:
                with self.assertRaises(PermissionError):
                    providers.provider(options)
            for name in ("https://remote.example", "model:cloud", "sk-example", "user@localhost:9000/path?key=x"):
                with self.assertRaises(ValueError):
                    providers.provider(args("--local-model", name))
            with self.assertRaises(ValueError):
                providers.provider(args(*LOCAL, "--local-port", "65536"))

    def test_interactive_explicit_selection_and_hidden_input(self):
        self.enterContext(patch.object(providers, "_cumulative", return_value=0))
        for button, limit in [("검색", 0), ("승인", 5), ("승인10", 10), ("무효", None)]:
            opts = args(PAID)
            with patch("builtins.input", return_value=button), redirect_stdout(StringIO()):
                self.assertEqual(providers.interactive_provider(opts), limit is not None)
            if limit is not None:
                self.assertEqual(opts.approve_research_usd_10, limit == 10)
                self.assertEqual(opts.approve_research_usd_5, limit == 5)
        with patch.dict(os.environ, {"OPENAI_API_KEY": ""}), \
             patch("getpass.getpass", return_value=DUMMY) as prompt:
            self.assertEqual(providers._credential(None), DUMMY)
            prompt.assert_called_once()
        with patch.dict(os.environ, {"OPENAI_API_KEY": DUMMY}), \
             patch("getpass.getpass", side_effect=AssertionError("no prompt")) as prompt:
            self.assertEqual(providers._credential(None), DUMMY)
            prompt.assert_not_called()


class Launcher(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.object(launcher, "ROOT", root))
        self.enterContext(patch.object(launcher, "OWN", root / ".local" / "wiki-venv"))
        self.enterContext(patch.dict(os.environ, {"OPENAI_API_KEY": DUMMY, "LANGSMITH_TRACING": "true"}))
        (root / "requirements.txt").write_text("deepagents==0.7.46\n", encoding="utf8")
        self.enterContext(redirect_stdout(StringIO()))

    def test_installs_only_after_consent_without_credentials_or_tracing(self):
        with patch.object(launcher, "_ready", return_value=False), patch("builtins.input", return_value=""), \
                patch("subprocess.run", side_effect=AssertionError("should not install")):
            self.assertIsNone(launcher.prepare())
            self.assertFalse(launcher.OWN.exists())
        with patch.object(launcher, "_ready", side_effect=[False, False, False, True]), \
                patch("builtins.input", return_value="설치"), patch("subprocess.run") as run:
            python, env = launcher.prepare()
            self.assertEqual(python, launcher.OWN / launcher.VENV_PY)
            self.assertEqual(run.call_count, 2)
            self.assertIn("venv", run.call_args_list[0].args[0])
            self.assertIn("deepagents==0.7.46", run.call_args_list[1].args[0])
            for step in run.call_args_list:
                self.assertNotIn("OPENAI_API_KEY", step.kwargs["env"])
                self.assertNotIn("LANGSMITH_TRACING", step.kwargs["env"])
            self.assertEqual(env["OPENAI_API_KEY"], DUMMY)
            self.assertNotIn("LANGSMITH_TRACING", env)

    def test_existing_environment_skips_install(self):
        with patch.object(launcher, "_ready", return_value=True), \
                patch("builtins.input", side_effect=AssertionError("no consent needed")):
            python, env = launcher.prepare()
            self.assertEqual(python, launcher.OWN / launcher.VENV_PY)
            self.assertNotIn("PYTHONPATH", env)


@unittest.skipUnless(find_spec("langchain_openai") and find_spec("httpx"), "SDK needed")
class Transport(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.object(agent, "ROOT", self.root))
        self.enterContext(patch.dict(os.environ, {
            "OPENAI_API_KEY": DUMMY, "OPENAI_PROJECT_ID": DUMMY, "OPENAI_ORG_ID": DUMMY,
            "OPENAI_BASE_URL": "http://remote.invalid", "OPENAI_API_BASE": "http://remote.invalid",
            "OPENAI_PROXY": "http://remote.invalid", "HTTP_PROXY": "http://remote.invalid",
        }))

    def model(self, *options):
        model = providers.provider(args(*options))
        self.addCleanup(model.http_client.close)
        return model

    @staticmethod
    def ask(model):
        return providers.structured(model, "reader", "Extract evidence.", dict(article="test"), SCHEMA,
                                    max_tokens=1400)

    def test_astra_uses_guarded_responses_with_cache_and_tools(self):
        import httpx
        model = providers.provider(args(),api_key=DUMMY,approved_web_usd=10,approved_model=providers.ASTRA)
        self.addCleanup(model.http_client.close)
        def reply(_, request):
            self.assertEqual(str(request.url),providers.CLOUD+"/responses")
            body=json.loads(request.content)
            self.assertEqual(body["reasoning"],{"effort":"low"})
            self.assertFalse(body["store"])
            self.assertEqual(body["model"],providers.ASTRA)
            self.assertEqual(body["text"]["format"]["type"],"json_schema")
            msg=dict(id="msg_fixture",type="message",role="assistant",status="completed",
                     content=[dict(type="output_text",text='{"ok":true}',annotations=[])])
            return httpx.Response(200,request=request,json=dict(id="resp_fixture",model=providers.ASTRA,
                object="response",created_at=120,status="completed",output=[msg],
                usage=dict(input_tokens=1200,output_tokens=30,total_tokens=1230,
                           input_tokens_details=dict(cached_tokens=500,cache_write_tokens=400),
                           output_tokens_details=dict(reasoning_tokens=12))))
        with patch.object(httpx.HTTPTransport,"handle_request",new=reply):
            answer,ctx=self.ask(model)
        self.assertTrue(answer["ok"])
        self.assertEqual(ctx["model"],"openai:gpt-6.3-astra")
        self.assertEqual(providers.usage(model)["estimated_micro_usd"],7800)
        self.assertEqual(providers._price(272001,1,providers.ASTRA,writes=272001),5440080)
        guard=providers.checked_guard(model)
        payload=dict(model=providers.ASTRA,store=False,reasoning={"effort":"low"},max_output_tokens=50,
                     input=[dict(type="function_call_output",call_id="x",output="text")])
        for bad in [dict(store=True),dict(tools=[dict(type="web_search")]),dict(service_tier="fast"),
                    dict(input=[dict(type="message",role="user",content=[dict(type="input_image")])]),
                    dict(prompt_cache_retention="12h"),dict(model=agent.MODEL)]:
            with self.assertRaises(PermissionError):
                guard.check(httpx.Request("POST",providers.CLOUD+"/responses",json={**payload,**bad}))
        self.assertEqual(providers._cumulative(),7800)

    def test_parallel_settlement_and_cap(self):
        import httpx
        with patch.object(httpx.HTTPTransport, "handle_request", new=lambda _, req:
                          httpx.Response(200, request=req, json=response(json.loads(req.content)))):
            model = self.model(PAID)
            self.assertTrue(agent.check_provider(model, investigation=True, research=True))
            with self.assertRaises(PermissionError):
                agent.check_provider(model, investigation=True)
            with ThreadPoolExecutor(max_workers=6) as pool:
                results = list(pool.map(self.ask, [model]*18))
            totals = providers.usage(model)
            self.assertEqual(totals["requests"], 18)
            self.assertEqual(totals["responses"], 18)
            self.assertEqual(totals["estimated_micro_usd"], 18*120)
            self.assertEqual(totals["estimated_micro_usd"], totals["cumulative_micro_usd"])
            self.assertEqual(len({r["response_id"] for _, r in results}), 18)
            for answer, receipt in results:
                self.assertEqual(receipt["model"], agent.MODEL_ID)
                self.assertEqual(receipt["answer_sha256"], digest(answer))
                self.assertEqual(receipt["input_tokens"], 100)
            guard = providers.checked_guard(model)
            with closing(sqlite3.connect(guard.path)) as db, db:
                db.execute("INSERT INTO reservations VALUES (?)", (5_000_000,))
            old = self.model("--approve-research-usd-5")
            with self.assertRaises(PermissionError):
                providers.checked_guard(old)._hold(1)
            guard._hold(1)
            # At most one of two racing transactions may obtain the remaining allowance.
            charge = 10_000_000 - providers.usage(model)["cumulative_micro_usd"]
            def hold(_):
                try:
                    guard._hold(charge)
                    return True
                except PermissionError:
                    return False
            with ThreadPoolExecutor(max_workers=2) as pool:
                self.assertEqual(sum(pool.map(hold, range(2))), 1)
            self.assertEqual(providers.usage(model)["cumulative_micro_usd"], 10_000_000)

    def test_failed_attempts_keep_reservation(self):
        import httpx
        def fail(transport, req):
            raise httpx.ConnectError("unreachable")
        from openai import APIConnectionError
        with patch.object(httpx.HTTPTransport, "handle_request", new=fail):
            model = self.model(PAID)
            with self.assertRaises(APIConnectionError):
                self.ask(model)
            usage = providers.usage(model)
            self.assertEqual(usage["requests"], 1)
            self.assertEqual(usage["responses"], 0)
            self.assertGreater(usage["reserved_micro_usd"], 1400*4.5)
            self.assertEqual(usage["reserved_micro_usd"], usage["cumulative_micro_usd"])

    def test_only_single_text_calls_and_approved_urls(self):
        import httpx
        model = self.model(PAID)
        guard = providers.checked_guard(model)
        target = "https://api.openai.com/v1/chat/completions"
        default = dict(model=agent.MODEL, messages=[dict(role="user", content="hello")], max_completion_tokens=200)
        for url, params in [("https://remote.invalid", {}), (target, {"model": "alternate"}),
                            (target, dict(max_completion_tokens=4001)), (target, dict(stream=True)),
                            (target, {"messages": [{"content": [{"type": "image_url"}]}]}),
                            (target, {"tools": [{"type": "web_search"}]}),
                            (target, {"n": 2}), (target, {"store": True}), (target, {"audio": {}})]:
            with self.assertRaises(PermissionError):
                guard.check(httpx.Request("POST", url, json=dict(default, **params)))
        self.assertEqual(providers.usage(model)["requests"], 0)
        model.http_client.event_hooks["response"].clear()
        with self.assertRaises(PermissionError):
            agent.check_provider(model, investigation=True, research=True)

    @patch.object(providers, "LOCAL_LLM_ENABLED", True)
    def test_loopback_server_no_cloud_headers_or_redirects(self):
        seen = []
        class Stub(BaseHTTPRequestHandler):
            def do_POST(self):
                data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                seen.append((self.path, self.headers, data))
                if len(seen) > 1:
                    self.send_response(307 if len(seen) == 2 else 400)
                    self.send_header("Location", "/other")
                    self.end_headers()
                    return
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(response(data)).encode())

            def log_message(self, *args):
                pass

        from openai import APIStatusError
        with ThreadingHTTPServer(("127.0.0.1", 0), Stub) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                with patch.object(providers, "_credential", side_effect=AssertionError("cloud credential")):
                    model = self.model(*LOCAL, "--local-port", str(server.server_port))
                    ans, receipt = self.ask(model)
                    self.assertEqual(ans, {"ok": True})
                    self.assertEqual(receipt["model"], "local:fixture:8b")
                    self.assertEqual(providers.usage(model)["estimated_micro_usd"], 0)
                    with self.assertRaises(APIStatusError):
                        self.ask(model)
            finally:
                server.shutdown()
                thread.join(timeout=5)
        self.assertEqual(len(seen), 2)
        for path, headers, data in seen:
            self.assertEqual(path, "/v1/chat/completions")
            self.assertNotIn("Authorization", headers)
            self.assertNotIn(DUMMY, str(headers) + str(data))
            self.assertEqual(data["max_tokens"], 1400)
        self.assertFalse(providers._ledger().exists())

    @unittest.skipUnless(find_spec("deepagents"), "Deep Agents SDK needed")
    @patch.object(providers, "LOCAL_LLM_ENABLED", True)
    def test_tool_loop_uses_same_guard_and_records_true_model(self):
        import httpx
        from nexus_resume.research_agent import graph
        def pick() -> dict:
            """Select the next work."""
            state["results"] = {"kind": "book"}
            return state["results"]

        def permissions(state, role):
            return [{"write_todos"}, {"pick"}, {"write_todos"}, set()][len(state["calls"])]

        def emulate(transport, req):
            body = json.loads(req.content)
            if "tools" in body:
                name, = (t["function"]["name"] for t in body["tools"])
                self.assertEqual(body["tool_choice"], "required")
                params = dict(todos=[dict(status="completed" if state["results"] else "in_progress",
                                          content="원문 검토")]) if name == "write_todos" else {}
                result = response(body, call=(name, params))
            else:
                result = response(body, answer=dict(finding="서지", limitation="판본", next_test="원문"))
            return httpx.Response(200, request=req, json=result)

        with patch.object(httpx.HTTPTransport, "handle_request", new=emulate), redirect_stdout(StringIO()):
            for flags, label in [([PAID], agent.MODEL_ID), (LOCAL, "local:fixture:8b")]:
                state = dict(plans=[], calls=[], contexts=[], results={}, blocker=None)
                model = self.model(*flags)
                graph(model, state, "master", dict(topic="연구"), [pick], permissions=permissions)
                self.assertEqual(state["contexts"][0]["model"], label)
                self.assertEqual(providers.usage(model)["responses"], 4)
