"""Offline acceptance of live snapshots, evidence updates and cooperative cancellation."""
from contextlib import redirect_stdout
from importlib.util import find_spec
from io import StringIO
import json
from threading import Event
import unittest

from nexus_resume import wiki_harness, wiki_queue
import test_wiki_harness as fixtures


@unittest.skipUnless(all(find_spec(s) for s in ("deepagents", "langchain_openai", "langgraph")),
                     "Deep Agents SDK required")
class LiveEvents(unittest.TestCase):
    def setUp(self):
        self.run_fixture = fixtures.Harness()
        self.addCleanup(self.run_fixture.doCleanups)
        self.run_fixture.setUp()
        self.events = []

    def test_growth_and_verified_upserts_reconstruct_the_finished_wiki(self):
        with redirect_stdout(StringIO()) as log:
            state = self.run_fixture.start(on_event=self.events.append)
        self.assertEqual(log.getvalue(), "")
        self.assertEqual(state["trace"][-1]["node"], "publish")
        self.assertEqual([e["phase"] for e in self.events if e["label"] == "마스터 에이전트"],
                         ["discover"] * 3 + ["classify"] * 3)
        self.assertEqual(list(dict.fromkeys(e["phase"] for e in self.events)), [
            "resolve", "discover", "classify", "harvest", "read", "compare", "recheck", "verify", "publish"])
        snapshots = [e for e in self.events if "nodes" in e]
        self.assertEqual([len(e["nodes"]) for e in snapshots], [2, 3])
        self.assertEqual(len(snapshots[-1]["edges"]), len(state["graph"]["edges"]))
        self.assertEqual([e["ontology"] for e in self.events if "ontology" in e], [state["ontology"]])
        self.assertEqual([e["done"] for e in self.events if e["phase"] == "harvest"], [0, 1, 2, 3])
        notes = [e["reading"] for e in self.events if "reading" in e]
        self.assertCountEqual([n["linked_work"] for n in notes], [n["linked_work"] for n in state["readings"]])
        self.assertEqual(set(notes[0]["points"][0]), {"label", "claim", "url","quote","position","clipped"})
        links = [e["relation"] for e in self.events if "relation" in e]
        def key(row):
            return row["source"], row["target"], row["kind"], row["accepted"]
        self.assertCountEqual(list(map(key, links)), list(map(key, state["relations"])))
        self.assertEqual(set(links[0]["expanded_points"]["source"]), {"label", "claim", "url","quote","position","clipped"})
        serialized = json.dumps(self.events)
        for private in ("paragraphs", "contexts", "sha256", "abstract", "prompt", "receipt"):
            self.assertNotIn('"'+private+'"', serialized)
        notes[0]["concepts"].clear()
        snapshots[-1]["nodes"][0]["authors"].clear()
        self.assertTrue(all(n["concepts"] for n in state["readings"]))
        self.assertTrue(state["graph"]["nodes"][0]["authors"])

    def test_live_revisions_replace_the_same_pair_after_independent_review(self):
        model = fixtures.offline_model([], reject_initial=True)
        state = self.run_fixture.start(on_event=self.events.append, model=model, max_expansions=0, max_rechecks=1)
        links = [e["relation"] for e in self.events if "relation" in e]
        self.assertGreaterEqual(len(links), 3)
        self.assertEqual(len({(r["source"], r["target"]) for r in links}), 1)
        self.assertFalse(links[0]["accepted"])
        self.assertTrue(links[-1]["accepted"])
        self.assertEqual(links[-1]["review"], state["relations"][0]["review"])

    def test_missing_original_is_reported_without_private_exception_and_resume_restores_notes(self):
        def acquire(node, *, online):
            if node["id"] == "W2":
                raise OSError("private connection details")
            return fixtures.publication(int(node["id"][1:]))
        h = self.run_fixture
        h.acquire.side_effect = acquire
        state = h.start(on_event=self.events.append)
        self.assertNotIn("private connection details", json.dumps(self.events))
        self.assertEqual(sum("reading" in e for e in self.events), len(state["readings"]))
        h.acquire.side_effect = h.get_doc
        self.events.clear()
        h.resume("recovered", on_event=self.events.append)
        self.assertEqual([e["done"] for e in self.events if "reading" in e], [1, 2, 3])

    def test_results_arrive_before_the_slowest_worker_finishes(self):
        first = Event()
        def work(i):
            if i == 0:
                self.assertTrue(first.wait(3))
            return i
        def receive(i, value, error, done):
            self.events.append((i, value, error, done))
            if i == 1:
                first.set()
        wiki_queue.pool(self.run_fixture.model, [0, 1], work, "독해", threads=2, on_result=receive)
        self.assertEqual(self.events, [(1, 1, "", 1), (0, 0, "", 2)])

    def test_cancel_before_lookup_or_during_read_stops_comparison_and_publication(self):
        h = self.run_fixture
        stop = Event()
        stop.set()
        with self.assertRaises(wiki_harness.Cancelled):
            h.start(stop_event=stop)
        self.assertFalse(h.first.exists())
        h.lookup.assert_not_called()
        stop.clear()
        def receive(event):
            self.events.append(event)
            if "reading" in event:
                stop.set()
        with self.assertRaises(wiki_harness.Cancelled):
            h.start(stop_event=stop, on_event=receive)
        self.assertIn("reading", self.events[-1])
        self.assertNotIn("organizer", h.events)
        self.assertFalse((h.first / "study.json").exists())

    def test_cancellation_prevents_queued_workers_and_retry(self):
        stop = Event()
        def work(i):
            self.events.append(i)
            stop.set()
            raise ValueError("do not retry")
        with self.assertRaises(wiki_harness.Cancelled):
            wiki_queue.pool(self.run_fixture.model, range(5), work, "독해", threads=1, stop_event=stop)
        self.assertEqual(self.events, [0])
