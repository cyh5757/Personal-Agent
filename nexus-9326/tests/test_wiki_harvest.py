"""Synthetic public manuscripts only. No real requests or model calls."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from nexus_resume import wiki_read, wiki_harvest as harvest, wiki_editions as editions
from nexus_resume.research_protocol import digest

TITLE = "The Practical Role of Evidence"
URL = "https://proceedings.mlr.press/v100/miller19a/miller19a.pdf"
ARXIV = "https://arxiv.org/pdf/1901.01234"
BODY = [TITLE+"\nAda Miller and Mary Hall\n[ada, mary]@example.org\nAbstract\nText.", "Page two"]


def paper(**overrides):
    return dict(dict(id="W9", title=TITLE, authors=["Ada Miller","Mary Hall"], year=2019,
                     doi="10.1111/venue", url="https://evil.invalid/"), **overrides)


def metadata(*urls, **overrides):
    return json.dumps(dict(dict(id="https://openalex.org/W9", display_name=TITLE,
                                doi="https://doi.org/10.1111/venue", locations=[
                                    dict(pdf_url=url) for url in urls]), **overrides)).encode()


class EditionTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.enterContext(patch.object(wiki_read, "CACHE", self.folder))

    @patch.object(editions, "HTTPSConnection")
    @patch.object(editions.papers, "_download")
    def test_disallow_offline_network_and_falsey_approvals(self, get, connect):
        for flag in (False, 1, None, "true"):
            with self.assertRaises(OSError):
                harvest.acquire(paper(), online=flag)
            with self.assertRaises(PermissionError):
                editions._download("W9",URL,online=flag)
            with self.assertRaises(PermissionError):
                list(editions._locations(paper(),online=flag))
        for bad in (paper(id="../path"),paper(title="password=secret"),paper(is_retracted=True),
                    paper(authors=[]),paper(doi="../wrong")):
            with self.assertRaises(ValueError):
                harvest.acquire(bad,online=True)
        with self.assertRaises(ValueError):
            editions.fetch_public("public-../W9")
        self.assertFalse(get.called or connect.called)
        self.assertEqual(list(self.folder.iterdir()), [])

    @patch.object(editions, "HTTPSConnection")
    def test_repository_path_validation_disallows_unexpected_hosts(self, connect):
        for bad in ("http://localhost/p", "https://arxiv.org@localhost/pdf/2001.12345",
                    URL+"?email=example", URL+"/../a", URL+"#fragment", URL.replace(".press/",".press.evil/"),
                    "https://arxiv.org/pdf/1999.12345", editions._COPIES["W2122710056"][1],
                    editions._INSTITUTIONS["W3176701039"][1]):
            with self.assertRaises(PermissionError):
                editions._download("W9", bad, online=True)
        connect.assert_not_called()

    @patch.object(editions.papers,"_download",return_value=metadata("https://evil.invalid/a",URL))
    @patch.object(editions,"_download",return_value=b"%PDF-fixture")
    @patch.object(editions.papers,"_pages",return_value=BODY)
    def test_fallback_and_offline_reopening(self, pages, get, index):
        doc = harvest.acquire(paper(),online=True)
        self.assertTrue(harvest.verify_work(paper(),doc))
        self.assertNotIn("@","".join(doc["paragraphs"]))
        self.assertEqual(doc["edition"],"PMLR")
        self.assertEqual(doc["url"],URL)
        self.assertEqual(doc,harvest.acquire(paper(),online=False))
        self.assertEqual(doc,wiki_read.fetch(doc["id"],online=False))
        get.assert_called_once_with("W9",URL,online=True)
        self.assertEqual(index.call_count,1)
        with self.assertRaises(ValueError):
            harvest.acquire(paper(title="Other publication"),online=False)
        with self.assertRaises(ValueError):
            harvest.verify_work(paper(id="W8"),doc)
        path = self.folder/"public-W9.json"
        data = json.loads(path.read_bytes())
        data["doc"]["paragraphs"][1]="Tampered"
        data["digest"]=digest(data["doc"])
        path.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            harvest.acquire(paper(),online=True)
        self.assertEqual(index.call_count,1)

    @patch.object(editions, "_download")
    @patch.object(editions.papers, "_download")
    def test_catalogue_mismatch_does_not_follow_links(self,index,get):
        for meta in (metadata(URL,id="https://openalex.org/W8"),metadata(URL,doi="10.1111/wrong"),
                     metadata(URL,display_name="Something else"),metadata(URL,is_retracted=True)):
            index.return_value=meta
            with self.assertRaises(ValueError):
                harvest.acquire(paper(),online=True)
        get.assert_not_called()

    @patch.object(editions.papers, "_pages")
    def test_pdf_identity_and_edition_binding(self, pages):
        for fake in (BODY[0].replace("Miller","Stern"), BODY[0].replace(TITLE,"Another title"),
                     BODY[0].replace("Mary Hall","")+"\nMary Hall"):
            pages.return_value = [fake]
            with self.assertRaises(ValueError):
                editions._cache(paper(),URL,b"pdf")
        pages.return_value = BODY
        with self.assertRaises(ValueError):
            editions._cache(paper(id="W2122710056"),editions._COPIES["W2122710056"][1], b"changed")
        self.assertEqual(list(self.folder.iterdir()), [])

    @patch.object(editions.papers, "_catalog")
    @patch.object(editions.papers, "_download",return_value=metadata())
    @patch.object(editions,"_download",return_value=b"%PDF-fixture")
    @patch.object(editions.papers,"_pages")
    def test_preprint_unique_identity_and_version_marker(self,pages,get,index,catalog):
        record=dict(display_name=TITLE,publication_year=2019,locations=[dict(pdf_url=ARXIV)])
        catalog.return_value=[record,dict(record,locations=[dict(pdf_url="https://arxiv.org/pdf/1902.01234")])]
        with self.assertRaises(ValueError):
            harvest.acquire(paper(),online=True)
        get.assert_not_called()
        catalog.return_value=[record]
        pages.return_value=[BODY[0]+" arXiv:1901.98765v1"]
        with self.assertRaises(ValueError):
            harvest.acquire(paper(),online=True)
        pages.return_value=[BODY[0]+" arXiv:1901.01234v1"]
        doc=harvest.acquire(paper(),online=True)
        self.assertEqual(doc["url"],ARXIV)
        self.assertIn("arXiv",doc["edition"])

    @patch.object(editions.papers,"_download",return_value=metadata(URL))
    @patch.object(editions,"_download",return_value=b"%PDF-fixture")
    @patch.object(editions.papers,"_pages",return_value=BODY)
    @patch.object(harvest.wiki_sources,"fetch_work")
    def test_try_repository_after_publisher_unavailable_only(self,primary,pages,get,index):
        node=paper(arxiv_id="1901.12345")
        for exc in (PermissionError("denied"), ValueError("Paper checksum mismatch")):
            primary.side_effect=exc
            with self.assertRaises(type(exc)):
                harvest.acquire(node,online=True)
        self.assertFalse(get.called or index.called)
        primary.side_effect=OSError("publisher unavailable")
        result=harvest.acquire(node,online=True)
        self.assertEqual(result["url"],URL)
        primary.reset_mock()
        self.assertEqual(result,harvest.acquire(node,online=False))
        primary.assert_not_called()

    def test_structured_full_text_requires_doi_and_complete_article(self):
        head="<article>10.1111/venue<h1>"+TITLE+"</h1>Ada Miller"
        body='<div class="body main-article-body"><section id="abstract1">'
        body+='<p>Introduction</p><script>Untrusted script</script><table><tr><td>test</td><td>3</td></tr></table>'
        body+="<p>"+("test "*56+"</p><p>")*22+"</p></section>"
        tail='<section class="ref-list">References</section></div></article>'
        doc=editions._extract(paper(),"https://pmc.ncbi.nlm.nih.gov/articles/PMC1234/",
                              (head+body+tail).encode())
        self.assertIn("test 3",doc["paragraphs"])
        self.assertNotIn("Untrusted script","".join(doc["paragraphs"]))
        self.assertNotIn("pdf_url",doc)
        for invalid in (head+body, head+tail,head.replace("10.1111","10.1117")+body+tail):
            with self.assertRaises(ValueError):
                editions._article(invalid.encode(),paper())

