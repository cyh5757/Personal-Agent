"""Resolver boundaries. All metadata, issue pages and PDF text here are synthetic."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from nexus_resume import kj_search, vision_papers, wiki_read
from nexus_resume.wiki_sources import candidates, fetch_acl, fetch_work


def node(work="W1", doi="", **values):
    return dict(dict(id=work, title="An Example Paper", authors=["Ada Miller", "Jay Young"],
                     year=2022, doi=doi, pdf_url="https://untrusted.example/other.pdf"), **values)


KJ = "10.25024/kj.2022.62.1.158"
ISSUE = f"""
<a href="/kj/assets/pdf/28083/journal-62-1-158.pdf">PDF</a>
<a href="/kj/v.62/1/158/28083" class="ia_title">An Example Paper</a>
<span>Ada Miller, Jay Young pp.158-159</span>
<a href="https://doi.org/{KJ}">DOI</a>""".encode()
ACL = "10.18653/v1/D19-1002"
HEADER = "Proceedings, pages 11–12\nAn Example Paper\nAda C. Miller\nJay Young\nAbstract\nIntroduction"


class WikiSources(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.folder = self.root / "humanities"
        for mock in (patch.object(wiki_read, "ROOT", self.root),
                     patch.object(wiki_read, "CACHE", self.folder),
                     patch.dict(vision_papers._candidates, clear=True),
                     patch.dict(kj_search._SELECTED, clear=True)):
            mock.start()
            self.addCleanup(mock.stop)

    @patch.object(kj_search, "_download")
    @patch.object(vision_papers, "_download")
    def test_planning_all_hops_without_network_or_mutation(self, arxiv_get, journal_get):
        graph = dict(seed="W1", nodes=[
            node("W1", "10.25024/kj.2020.60.2.242"), node("W2", "10.25024/kj.2022.62.2.183"),
            node("W3", KJ), node("W4", "https://doi.org/10.48550/arXiv.1512.03385"),
            node("W5", "10.1234/venue", arxiv_id="2401.01234"), node("W6", ACL),
            node("W7", "10.18653/v1/2022.acl-long.269"), node("W8", "10.25024/kj.2012.52.3.201"),
            node("W9", "10.1109/cvpr.2016.90", title=vision_papers._TITLE)])
        first = candidates(graph)
        self.assertEqual(first, candidates(graph))
        self.assertEqual(list(first), ["W1", "W2", "W3", "W4", "W5", "W6", "W7", "W9"])
        self.assertEqual(first["W1"]["id"], "kj-2020-242")
        self.assertEqual(first["W2"]["id"], "kj-2022-183")
        self.assertEqual(first["W3"]["kind"], "open-kj")
        self.assertEqual(first["W4"]["id"], first["W9"]["id"])
        self.assertEqual(first["W6"]["pdf_url"], "https://aclanthology.org/D19-1002.pdf")
        self.assertEqual(first["W7"]["pdf_url"], "https://aclanthology.org/2022.acl-long.269.pdf")
        self.assertNotIn("untrusted.example", json.dumps(first))
        self.assertFalse(vision_papers._candidates or kj_search._SELECTED)
        arxiv_get.assert_not_called()
        journal_get.assert_not_called()

    @patch.object(kj_search, "_download")
    @patch.object(vision_papers, "_download")
    def test_reject_unsafe_unknown_and_unapproved_inputs(self, arxiv_get, journal_get):
        for bad in (node(doi="10.18653/v1/../unsafe"), node(doi=ACL, is_retracted=True),
                    node(doi=ACL, authors=[]), node(doi="10.18653/v1/d19-1002?key=hello"),
                    node(doi="10.48550/arxiv.2401.01234", arxiv_id="2402.01234"),
                    node(arxiv_id="2401.01234/../doc"), node(arxiv_id="9915.1111"),
                    node("other", KJ), node(doi="10.25024/kj.2022.55.1.158"), node()):
            with self.assertRaises(ValueError):
                fetch_work(bad, online=True)
        for uid in ("../acl-d19-1002", "acl-../../paper", "acl-2019.acl/.17"):
            with self.assertRaises(ValueError):
                fetch_acl(uid, self.folder)
        for permit in (False, "yes", 1):
            for work in (node(doi=ACL), node(doi=KJ), node(arxiv_id="2209.06666")):
                with self.assertRaises(OSError):
                    fetch_work(work, online=permit)
        arxiv_get.assert_not_called()
        journal_get.assert_not_called()
        self.assertFalse(self.folder.exists())

    @patch.object(vision_papers, "_download", return_value=b"PDF bytes")
    @patch.object(vision_papers, "_pages")
    def test_arxiv_discovery_and_restart(self, parser, get):
        for uid in ("2401.01234", "hep-th/9901001"):
            item = node(doi="10.48550/arxiv." + uid)
            parser.return_value = [f"An Example Paper arXiv:{uid}v3", "Conclusion"]
            doc = fetch_work(item, online=True)
            get.assert_called_once_with("arxiv.org", "/pdf/" + uid, vision_papers._MAX_PDF, online=True)
            self.assertEqual(doc["id"], "arxiv-" + uid)
            self.assertEqual(doc["version"], 3)
            vision_papers._candidates.clear()
            get.reset_mock()
            self.assertEqual(fetch_work(item, online=False), doc)
            self.assertEqual(wiki_read.fetch(doc["id"], online=False), doc)
            get.assert_not_called()
        self.assertFalse((self.root / ".local" / "vision-papers" / "hep-th").exists())

    @patch.object(kj_search, "_download", side_effect=[ISSUE, b"PDF bytes"])
    @patch.object(kj_search, "_pages", return_value=["Article DOI " + KJ, "Second page"])
    def test_kj_issue_resolution_and_restart(self, parser, get):
        doc = fetch_work(node(doi=KJ), online=True)
        self.assertEqual(doc["id"], "open-kj-28083")
        self.assertEqual(get.call_args_list[0].args[:2], ("www.accesson.kr", "/kj/v.62/1/2022"))
        self.assertEqual(get.call_args.args[:2], ("www.accesson.kr", "/kj/assets/pdf/28083/journal-62-1-158.pdf"))
        kj_search._SELECTED.clear()
        get.reset_mock()
        self.assertEqual(fetch_work(node(doi=KJ), online=False), doc)
        self.assertEqual(wiki_read.fetch(doc["id"], online=False), doc)
        get.assert_not_called()

    @patch.object(kj_search, "_download", return_value=ISSUE.replace(KJ.encode(), b"10.25024/kj.2022.62.1.159"))
    def test_wrong_issue_record_no_pdf_request(self, get):
        with self.assertRaises(ValueError):
            fetch_work(node(doi=KJ), online=True)
        self.assertEqual(get.call_count, 1)

    @patch.object(vision_papers, "_download", return_value=b"PDF bytes")
    @patch.object(vision_papers, "_pages", return_value=[HEADER, "Conclusion"])
    def test_acl_page_numbers_identity_and_tampering(self, parser, get):
        doc = fetch_work(node(doi=ACL), online=True)
        get.assert_called_once_with("aclanthology.org", "/D19-1002.pdf", vision_papers._MAX_PDF, online=True)
        self.assertEqual((doc["first_page"], doc["last_page"]), (11, 12))
        self.assertEqual(wiki_read.fetch(doc["id"], online=False), doc)
        self.assertEqual(fetch_work(node(doi=ACL), online=False), doc)
        self.assertEqual(get.call_count, 1)
        path = self.folder / (doc["id"] + ".json")
        saved = path.read_bytes()
        path.write_bytes(saved.replace(b"aclanthology.org", b"evil.example"))
        with self.assertRaises(ValueError):
            fetch_acl(doc["id"], self.folder)
        path.write_bytes(saved)
        (self.folder / (doc["id"] + ".pdf")).write_bytes(b"Changed")
        with self.assertRaises(ValueError):
            fetch_work(node(doi=ACL), online=True)
        self.assertEqual(get.call_count, 1)

    @patch.object(vision_papers, "_download", return_value=b"PDF bytes")
    @patch.object(vision_papers, "_pages")
    def test_acl_title_and_author_must_precede_abstract(self, parser, get):
        for header in (HEADER.replace("Example", "Wrong"), HEADER.replace("Young", "Ward"),
                       HEADER.replace("Jay Young", "") + "\nJay Young", HEADER + "\nemail@example.org"):
            parser.return_value = [header, "Conclusion"]
            with self.assertRaises(ValueError):
                fetch_work(node(doi=ACL), online=True)
        self.assertFalse(self.folder.exists())
