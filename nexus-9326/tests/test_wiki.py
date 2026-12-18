"""Offline end-to-end tests. Index records are synthetic, no inference or HTTP."""
from contextlib import redirect_stdout
from importlib.util import find_spec
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from nexus_resume import wiki, wiki_store
from nexus_resume.research_protocol import inventory, read
from nexus_resume.wiki_read import _bind, bind_note
from nexus_resume.wiki_library import collect, library


TOPIC = "윤동주 「서시」의 윤리를 어떻게 해석하는가?"


def index_fixture():
    api = "https://api.openalex.org/works/"
    nodes = [dict(id=uid, title=title, year=2000+i, authors=["Example"], doi="",
                  metadata_url=api+uid, url="https://openalex.org/"+uid)
             for i, (uid, title) in enumerate([
                 ("W101", "윤동주와 시인의 윤리"), ("W102", "선행 연구"),
                 ("W103", "시와 현상학"), ("W104", "관련 후보 </script><script>unsafe()</script>")])]
    edges = []
    for src, dst, kind in [("W101", "W102", "cites"), ("W103", "W101", "cites"),
                           ("W101", "W104", "related")]:
        field = "referenced_works" if kind == "cites" else "related_works"
        edges.append(dict(source=src, target=dst, kind=kind, metadata_url=api+src,
                          proof=f"{api}{src}#{field} contains {dst}"))
    return dict(seed="W101", nodes=nodes, edges=edges, warnings=[],
                counts=dict(references=1, citing=1, related=1))


@unittest.skipUnless(find_spec("langgraph"), "LangGraph is needed to run discovery")
class MetadataWiki(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "study"
        self.discover = self.enterContext(patch.object(wiki, "discover", return_value=index_fixture()))

    def build(self):
        with redirect_stdout(StringIO()):
            return wiki.build_pair("W101", TOPIC, self.folder, online=True)

    def rehash(self):
        (self.folder / "checksums.json").write_text(json.dumps(inventory(self.folder)), "utf8")

    def test_graph_only_branch_preserves_intent_and_escapes_external_metadata(self):
        s = self.build()
        self.discover.assert_called_once_with("W101", online=True)
        self.assertEqual((s["mode"], s["status"], s["human_review"]), ("local", "metadata", "pending"))
        self.assertEqual(read(self.folder / "intent.json")["topic"], TOPIC)
        self.assertEqual([t["node"] for t in s["trace"]], ["resolve", "citations", "publish"])
        self.assertFalse(s["calls"] or s["readings"] or s["review"] or s["synthesis"])
        page = (self.folder / "index.html").read_text("utf8")
        self.assertNotIn("__ARCHIVE__", page)
        self.assertNotIn("<script>unsafe()", page)
        self.discover.side_effect = AssertionError("Offline verification attempted another lookup")
        output = StringIO()
        with redirect_stdout(output):
            wiki.main(["--verify", str(self.folder)])
        self.assertIn("OK metadata", output.getvalue())

    def test_wiki_links_separate_incoming_outgoing_and_recommended_papers(self):
        s = self.build()
        body = s["wiki"]["entities/work-w101.md"]
        self.assertIn("참고문헌 [[work-w102]]", body)
        self.assertIn("이 글을 인용 [[work-w103]]", body)
        self.assertIn("관련 후보 [[work-w104]]", body)
        self.assertNotIn("참고문헌 [[work-w104]]", body)
        self.assertIn("참고문헌 [[work-w101]]", s["wiki"]["entities/work-w103.md"])
        self.assertIn("[[work-w101]]", s["wiki"]["_index.md"])
        self.assertFalse(any(wiki_store.wiki_lint(s["wiki"]).values()))
        before = inventory(self.folder)
        self.discover.side_effect = AssertionError("Question attempted remote lookup")
        output = StringIO()
        with redirect_stdout(output):
            wiki.main(["--ask", str(self.folder), "--topic", "현상학"])
        hits = json.loads(output.getvalue())
        self.assertEqual(Path(hits[0][1]).name, "work-w103.md")
        self.assertIn("현상학", " ".join(hits[0][2]))
        self.assertEqual(wiki_store.search(self.folder, "존재하지않는질문"), [])
        self.assertEqual(before, inventory(self.folder))

    def test_verify_rejects_changed_markdown_even_when_rehashed(self):
        self.build()
        (self.folder / "wiki" / "entities" / "work-w101.md").write_text("위조한 문서", "utf8")
        with self.assertRaisesRegex(ValueError, "Changed wiki files"):
            wiki.main(["--verify", str(self.folder)])
        self.rehash()
        with self.assertRaisesRegex(ValueError, "Changed wiki document"):
            wiki.verify(self.folder)

    def test_rehashed_false_citation_proof_is_rejected(self):
        s = self.build()
        edge = s["graph"]["edges"][-1]
        edge["proof"] = edge["proof"].replace("related_works", "referenced_works")
        (self.folder / "study.json").write_text(json.dumps(s), "utf8")
        self.rehash()
        with self.assertRaisesRegex(ValueError, "Wrong edge provenance"):
            wiki.verify(self.folder)

    def test_approval_fails_closed_and_source_outage_keeps_local_intent(self):
        for flag in [False, None, 1, "yes"]:
            with self.assertRaises(PermissionError):
                wiki.build("W101", TOPIC, self.folder, online=flag)
        self.discover.assert_not_called()
        self.assertFalse(self.folder.exists())
        self.discover.side_effect = OSError("untrusted provider message")
        with self.assertRaises(OSError):
            self.build()
        self.assertEqual(read(self.folder / "intent.json")["topic"], TOPIC)
        self.assertNotIn("untrusted provider message", (self.folder / "incomplete.json").read_text("utf8"))
        self.assertFalse((self.folder / "index.html").exists())

    def test_no_private_url_in_history_and_no_implicit_approval(self):
        with self.assertRaises(ValueError):
            wiki.build("https://doi.org/10.1000/example?token=redacted",TOPIC,self.folder,online=True)
        with patch("builtins.input",side_effect=["","","아니오"]), redirect_stdout(StringIO()):
            wiki.main(["--interactive"])
        self.assertFalse(self.folder.exists())
        self.discover.assert_not_called()

    def test_library_merges_work_ids_and_preserves_study_editions(self):
        self.build()
        root = self.folder.parent
        with redirect_stdout(StringIO()):
            wiki.build_pair("W101","또 다른 독법과 원문 해석",root/"second",online=True)
        runs, works = collect(root)
        self.assertEqual((len(runs),len(works),len(works["W101"]["studies"])),(2,4,2))
        first = library(root)
        self.assertEqual(library(root),first)
        body = first.read_text("utf8")
        self.assertIn("second/index.html#paper:W101",body)
        self.assertNotIn("<script>unsafe()",body)
        (self.folder/"index.html").write_text("changed","utf8")
        with redirect_stdout(StringIO()):
            self.assertEqual(len(collect(root)[0]),1)


class PassageBinding(unittest.TestCase):
    def test_printed_page_to_pdf_and_only_unambiguous_locator_repairs(self):
        doc = dict(id="fixture", title="Example", year=2020, author="Author", source="fixture",
                   url="https://example.org", pdf_url="https://example.org/paper.pdf",
                   first_page=242, sha256="0"*64,
                   paragraphs=["Opening text and a shared phrase", "Final section and a shared phrase"])
        answer = dict(method="독해", thesis="주장", limit="해석의 범위", unit1=242, unit2=242,
                      anchor1="Opening text", anchor2="Final section", claim1="첫째", claim2="둘째")
        note = bind_note(doc, answer)
        self.assertEqual(note["points"][1]["url"], "https://example.org/paper.pdf#page=2")
        self.assertEqual(note["points"][1]["proposed_unit"], 242)
        self.assertEqual(note["points"][1]["unit"], 243)
        with self.assertRaises(ValueError):
            _bind(doc, 242, "Final section", "불일치")
        with self.assertRaises(ValueError):
            bind_note(doc, dict(answer, unit2=99, anchor2="a shared phrase"))
