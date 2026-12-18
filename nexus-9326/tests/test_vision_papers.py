"""No network or model calls. Check retrieval and replay using synthetic inputs."""
from hashlib import sha256
from importlib.util import find_spec
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from nexus_resume import vision_papers as vp


def row(uid="2210.02423", **extra):
    return dict(display_name="CNN test paper", publication_year=2022,
                locations=[dict(landing_page_url=f"http://arxiv.org/abs/{uid}")], **extra)


def sample_pdf(text):
    """Produce an ordinary single-page PDF with no extra parser dependencies."""
    contents = b"BT /F1 10 Tf 12 80 Td (" + text.encode("ascii") + b") Tj ET"
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 512 100] /Contents 5 0 R "
        b"/Resources << /Font << /F1 4 0 R >> >> >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length %d >>\nstream\n" % len(contents) + contents + b"\nendstream",
    ]
    pdf = b"%PDF-1.5\n"
    table = b"xref\n0 6\n0000000000 65535 f \n"
    for i, obj in enumerate(objects, 1):
        table += b"%010d 00000 n \n" % len(pdf)
        pdf += b"%d 0 obj\n" % i + obj + b"\nendobj\n"
    return pdf + table + b"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF" % len(pdf)


class VisionPapers(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        stub = patch.dict(vp._candidates, clear=True)
        stub.start()
        self.addCleanup(stub.stop)

    @patch.object(vp, "_download")
    def test_all_ineligible_requests_fail_before_io(self, download):
        for permit in (False, 1, "yes", None):
            with self.assertRaises(PermissionError):
                vp.search_fulltext("ResNet", online=permit)
            with self.assertRaises(PermissionError):
                vp.fetch_paper("1512.03385", self.folder, online=permit)
        for q in ("https://other.test/research", "email@example.org", "C:/Users/demo", "token=xxx"):
            with self.assertRaises(ValueError):
                vp.search_fulltext(q, online=True)
        for pid in ("../../22", "2100.01235", "2201.01235?redirect", "2211.1111.pdf", "2211.1111\n", None):
            with self.assertRaises(ValueError):
                vp.fetch_paper(pid, self.folder, online=True)
        with self.assertRaises(PermissionError):
            vp.fetch_paper("2210.02423", self.folder, online=True)
        download.assert_not_called()

    @patch.object(vp, "_catalog")
    def test_no_external_redirects_retracted_or_duplicate_papers(self, catalog):
        evil = row("2212.12345")
        evil["locations"][0]["landing_page_url"] = "https://arxiv.org.evil.test/abs/2212.12345"
        catalog.return_value = [evil, row(), row(), row("2211.11333"), row("2211.11333", is_retracted=True)]
        records = vp.search_fulltext("image classification", online=True)
        self.assertEqual([r["id"] for r in records], ["2210.02423"])
        self.assertEqual(records[0]["pdf_url"], "https://arxiv.org/pdf/2210.02423")
        with self.assertRaises(PermissionError):
            vp.fetch_paper("2211.11333", self.folder, online=True)

    @patch.object(vp, "_catalog", side_effect=OSError)
    def test_discloses_unavailable_index_and_does_not_invent_matches(self, _):
        records = vp.search_fulltext("ResNet-20", online=True)
        self.assertEqual(records[0]["unavailable_sources"], ["OpenAlex"])
        self.assertEqual(records[0]["id"], "1512.03385")
        with self.assertRaises(OSError):
            vp.search_fulltext("unrelated", online=True)

    @patch.object(vp, "_download")
    def test_exact_identifier_query_does_not_switch_to_a_related_work(self, get):
        get.return_value = json.dumps({"results": [row(), row("2302.10001")]}).encode()
        hits = vp.search_fulltext("arXiv:2210.02423", online=True)
        self.assertEqual([r["id"] for r in hits], ["2210.02423"])
        self.assertIn("doi%3A10.48550%2Farxiv.2210.02423", get.call_args.args[1])

    @patch.object(vp, "_pages")
    def test_pin_is_rechecked_before_pdf_parsing(self, parser):
        (self.folder / "1512.03385.pdf").write_bytes(b"replaced")
        with self.assertRaisesRegex(ValueError, "checksum"):
            vp.fetch_paper("1512.03385", self.folder, online=False)
        parser.assert_not_called()

    @patch.object(vp, "_catalog", return_value=[row()])
    @patch.object(vp, "_download", return_value=b"%PDF-1.5 ...")
    def test_bad_identity_does_not_populate_cache(self, download, _):
        vp.search_fulltext("test", online=True)
        with patch.object(vp, "_pages", return_value=["arXiv:1512.03385v1"]):
            with self.assertRaisesRegex(ValueError, "identify"):
                vp.fetch_paper("2210.02423", self.folder, online=True)
        self.assertFalse(list(self.folder.iterdir()))

    @unittest.skipUnless(find_spec("pypdf"), "pypdf required for the PDF parser")
    @patch.object(vp, "_catalog", return_value=[row()])
    @patch.object(vp, "_download")
    def test_real_pdf_parsing_offline_replay_and_tampering(self, download, _):
        raw = sample_pdf("Study contact: test@example.org and arXiv:2210.02423v2")
        download.return_value = raw
        hit = vp.search_fulltext("test", online=True)[0]
        hit["pdf_url"] = "https://invalid.test/code"
        first = vp.fetch_paper(hit["id"], self.folder, online=True)
        download.assert_called_once_with("arxiv.org", "/pdf/2210.02423", vp._MAX_PDF, online=True)
        self.assertEqual(first["version"], 2)
        self.assertEqual(first["sha256"], sha256(raw).hexdigest())
        self.assertNotIn("@", first["pages"][0])
        self.assertIn("Study", first["pages"][0])
        vp._candidates.clear()
        download.reset_mock()
        self.assertEqual(vp.fetch_paper(hit["id"], self.folder, online=False), first)
        (self.folder / "2210.02423.pdf").write_bytes(raw + b"changed")
        with self.assertRaisesRegex(ValueError, "checksum"):
            vp.fetch_paper(hit["id"], self.folder, online=False)
        download.assert_not_called()
