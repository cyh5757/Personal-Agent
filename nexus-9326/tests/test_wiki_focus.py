"""A small, agent-planned first reading and explicit, frozen-index extensions."""
from collections import Counter
from copy import deepcopy
from importlib.util import find_spec
import unittest
from unittest.mock import patch

from nexus_resume import wiki, wiki_harness
from nexus_resume.research_protocol import inventory
import test_wiki_harness as fixtures


@unittest.skipUnless(all(find_spec(s) for s in ("deepagents", "langchain_openai", "langgraph")),
                     "Deep Agents SDK required")
class Focus(unittest.TestCase):
    def setUp(self):
        self.h = fixtures.Harness()
        self.addCleanup(self.h.doCleanups)
        self.h.setUp()
        self.h.lookup.side_effect = fixtures.many_works
        self.events = []

    def start(self, **params):
        return self.h.start(focus="auto", max_expansions=0, on_event=self.events.append, **params)

    def freeze(self):
        self.h.events.clear()
        self.h.acquire.reset_mock()
        self.h.lookup.side_effect = AssertionError("frozen citation index")
        self.events.clear()

    def test_directly_related_first_step_manual_one_and_two_more_never_reread(self):
        first = self.start()
        self.assertEqual(Counter(self.h.events)["master"], 8)  # Separate director and selector contexts.
        self.assertEqual(Counter(self.h.events)["reader"], 3)
        self.assertEqual(first["focus"]["selected"], ["W1", "W2", "W3"])
        self.assertEqual(len(first["focus"]["choices"]["read"]), 18)
        self.assertEqual(next(e["selected"] for e in self.events if "selected" in e), first["focus"]["selected"])
        self.assertEqual(next(e["reading"]["linked_work"] for e in self.events if "reading" in e), "W1")
        self.assertTrue(all(c["status"] == "pending" and c["edition"] for c in first["coverage"][3:]))
        self.assertEqual(wiki.verify(self.h.first, originals=True), first["status"])
        previous = inventory(self.h.first)
        self.freeze()
        manual = self.h.resume("one", focus="W18", on_event=self.events.append)
        self.assertEqual(manual["focus"]["selected"], ["W18"])
        self.assertEqual(manual["focus"]["mode"], "manual")
        self.assertEqual(manual["focus"]["retained"], ["W1", "W2", "W3"])
        self.assertEqual(manual["readings"][:3], first["readings"])
        self.assertEqual(manual["readers"][:3], first["readers"])
        self.assertEqual(self.h.events.count("master"), 0)
        self.assertEqual(self.h.events.count("reader"), 1)
        self.assertFalse(any(call.kwargs["online"] for call in self.h.acquire.call_args_list))
        self.assertEqual(inventory(self.h.first), previous)
        # Original v4 incremental editions predate the serialized cohort sizes.
        legacy = deepcopy(manual)
        legacy["focus"].pop("stages")
        self.assertEqual(wiki_harness.verify_harness(legacy), manual["status"])
        self.freeze()
        more = self.h.resume("two", resume=self.h.root / "one", focus="auto", neighbors=0)
        self.assertEqual(len(more["readings"]), 6)
        self.assertEqual(more["readings"][:4], manual["readings"])
        self.assertEqual(more["readers"][:4], manual["readers"])
        self.assertEqual(more["relations"][:len(manual["relations"])], manual["relations"])
        self.assertEqual(self.h.events.count("organizer"), len(more["relations"])-len(manual["relations"]))
        self.assertEqual(len(more["focus"]["selected"]), 2)
        self.assertEqual(self.h.events.count("master"), 4)
        self.assertEqual(self.h.events.count("reader"), 2)
        self.assertTrue(set(more["focus"]["retained"]).isdisjoint(more["focus"]["choices"]["read"]))
        self.assertFalse(any(call.kwargs["online"] for call in self.h.acquire.call_args_list))
        self.assertEqual(wiki.verify(self.h.root / "two", originals=True), more["status"])
        damaged = deepcopy(more)
        damaged["focus"]["stages"][0]["count"] += 1
        with self.assertRaisesRegex(ValueError, "Invalid reading stages"):
            wiki_harness.verify_harness(damaged)

    def test_missing_edition_excluded_and_existing_note_cannot_disappear(self):
        def missing(node, *, online):
            if node["id"] == "W2":
                raise OSError("not found")
            return fixtures.publication(int(node["id"][1:]))
        self.h.acquire.side_effect = missing
        first = self.start()
        self.assertNotIn("W2", first["focus"]["choices"]["read"])
        self.assertEqual(first["coverage"][1]["status"], "failed")
        self.assertFalse(first["coverage"][1]["edition"])
        self.freeze()
        for invalid in ["W1", "W2", "W123456", "file:///test", ["W4"]]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.h.resume("invalid", focus=invalid)
        self.h.acquire.assert_not_called()
        self.h.acquire.side_effect = OSError("original removed")
        with self.assertRaisesRegex(ValueError, "previously verified"):
            self.h.resume("missing", focus="auto")
        self.assertEqual(self.h.events, [])

    def test_approved_new_entry_citations_and_next_edition(self):
        from nexus_resume import wiki_pdf, wiki_read
        from nexus_resume.research_protocol import digest
        first = self.start()
        old = inventory(self.h.first)
        cache = self.h.root / "cache"
        for mod in (wiki_read, wiki_harness):
            self.enterContext(patch.object(mod,"CACHE",cache))
        sample = fixtures.sample(19,refs=[20],citing=[21])
        for n in sample["nodes"]:
            d = fixtures.publication(int(n["id"][1:]))
            n.update(title=d["title"],authors=[d["author"]],year=d["year"],doi=d["doi"])
        node = sample["nodes"][0]
        doc = wiki_pdf._metadata("a"*64,node["doi"],node)
        wiki_pdf.store_pdf(dict(doc, first_page=1, sha256="a"*64,
            paragraphs=[node["doi"]+" Group averages in a sample.", "We compare the mean and variance."]),cache)
        report = dict(title=node["title"],topic=first["topic"],linked_work="W19",pdf_sha256="a"*64,
            study_sha256=digest(first),receipts=["b"*64,"c"*64],verdict="partial",uses=["표본 비교"],
            sources=[dict(id="W19"),dict(id="W1")],reason="평균을 비교합니다.",challenge="표본 범위가 다릅니다.")
        item = dict(document=doc,report=report,approved=True,report_sha256=digest(report))
        self.h.lookup.side_effect = None
        self.h.lookup.return_value = sample
        def add(name, data):
            return self.h.resume(name,focus="auto",admission=data,cached_only=False,neighbors=0)
        with self.assertRaises(ValueError):
            add("denied",dict(item,approved=False))
        with self.assertRaises(ValueError):
            add("changed",dict(item,report=dict(report,verdict="direct")))
        merged=add("merged",item)
        self.assertEqual(merged["focus"]["selected"],["W19","W20","W21"])
        pairs={(r["source"],r["target"]) for r in merged["relations"]}
        self.assertTrue({("W19","W20"),("W21","W19"),("W19","W1"),("W19","W2"),("W19","W3")}<=pairs)
        self.assertNotIn(("W19","W1"),[(e["source"],e["target"]) for e in merged["graph"]["edges"]])
        self.assertEqual(inventory(self.h.first),old)
        self.assertIn("topics/admissions.md",merged["wiki"])
        self.assertEqual(wiki.verify(self.h.root/"merged",originals=True),merged["status"])
        self.freeze()
        later=self.h.resume("later",resume=self.h.root/"merged",focus="W4")
        self.assertEqual(wiki.verify(self.h.root/"later",originals=True),later["status"])
        merged["admissions"][0]["report"]["verdict"]="unrelated"
        with self.assertRaises(ValueError):
            wiki_harness.verify_harness(merged)

    def test_exhausted_and_limited_steps(self):
        self.h.lookup.side_effect = fixtures.discover
        first = self.start(max_reads=1)
        self.assertEqual(first["focus"]["selected"], ["W1"])
        self.assertEqual(first["coverage"][1]["status"], "pending")
        second = self.h.resume("second", focus="auto")
        self.assertEqual(second["focus"]["selected"], ["W2"])
        self.freeze()
        done = self.h.resume("full", resume=self.h.root / "second", focus="auto")
        self.assertEqual(done["focus"]["selected"], [])
        self.assertEqual(done["readings"], second["readings"])
        self.assertEqual(self.h.events, [])

    def test_selection_receipts_and_scope_are_checked(self):
        first = self.start()
        for change in (lambda f: f["selected"].append("W4"),
                       lambda f: f["choices"]["read"].pop(),
                       lambda f: f.update(why="다른 선택 이유입니다."),
                       lambda f: f["agent"]["contexts"][0].update(handoff_sha256="bad"),
                       lambda f: f["retained"].append("W1")):
            damaged = deepcopy(first)
            change(damaged["focus"])
            with self.assertRaises(ValueError):
                wiki_harness.verify_harness(damaged)

    def test_verified_edition_waiting_for_retry_is_not_an_unavailable_paper(self):
        real_reader = wiki_harness.process
        def rejected(model, topic, ontology, node, doc):
            if node["id"] == "W2":
                raise ValueError("synthetic validation failure")
            return real_reader(model, topic, ontology, node, doc)
        with patch.object(wiki_harness, "process", side_effect=rejected):
            first = self.start()
        row = next(r for r in first["coverage"] if r["id"] == "W2")
        self.assertTrue(row["edition"])
        self.assertEqual(row["status"], "failed")
        self.assertIn("검증 실패", row["reason"])
        self.freeze()
        recovered = self.h.resume("retry", focus="W2")
        self.assertEqual(recovered["readings"][-1]["linked_work"], "W2")
        self.assertEqual(self.h.events.count("reader"), 1)

    def test_read_all_remains_the_default_and_never_runs_the_selector(self):
        self.h.lookup.side_effect = fixtures.discover
        with patch.object(wiki_harness, "choose", side_effect=AssertionError("no selector")):
            state = self.h.start(max_expansions=0)
        self.assertNotIn("focus", state)
        self.assertEqual(len(state["readings"]), 2)
