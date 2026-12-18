import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from nexus_resume.wiki_pdf import fetch_pdf, identify_pdf, ingest_pdf


class TestWikiPDF(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "my-private-file.pdf"
        self.raw = b"%PDF-1.4\n"
        self.path.write_bytes(self.raw)
        self.folder = Path(tmp.name) / "cache"
        self.node = dict(id="W42", title="Demo", authors=["K. Lee"], year=2023,
                         doi="10.1234/abc", url="https://invalid.example/")
        self.graph = dict(seed="W42", nodes=[self.node])
        parser = patch("nexus_resume.wiki_pdf._pages", return_value=[
            "https://doi.org/10.1234/ABC. Lee (2023) contact@example.org", "Second page"
        ])
        self.pages = parser.start()
        self.addCleanup(parser.stop)

    def ingest(self, approved=True):
        return ingest_pdf(self.path, self.graph, self.folder, approved=approved)

    def test_opt_in_before_parse(self):
        for value in (False, 1, "yes"):
            with self.assertRaises(PermissionError):
                self.ingest(value)
        self.pages.assert_not_called()
        self.assertFalse(self.folder.exists())

    def test_sanitized_offline_replay(self):
        self.assertEqual(identify_pdf(self.path), "10.1234/abc")
        meta = self.ingest()
        self.assertEqual(self.ingest(), meta)
        self.assertEqual(meta["id"], "upload-" + sha256(self.raw).hexdigest())
        self.assertEqual(meta["linked_work"], "W42")
        self.assertEqual(meta["url"], "https://doi.org/10.1234/abc")
        self.path.unlink()
        doc = fetch_pdf(meta["id"], self.folder)
        self.assertEqual(doc["first_page"], 1)
        self.assertEqual(doc["paragraphs"][1], "Second page")
        self.assertNotIn("@", json.dumps(doc))
        self.assertNotIn(self.path.name, json.dumps(doc))
        self.assertEqual(len(list(self.folder.iterdir())), 1)
        path = self.folder / (meta["id"] + ".json")
        path.write_bytes(path.read_bytes().replace(b"Second", b"Forged"))
        with self.assertRaises(ValueError):
            fetch_pdf(meta["id"], self.folder)

    def test_no_cache_for_mismatch_or_leak(self):
        for pages in (["10.1234/other"], ["No identifier", "10.1234/abc"],
                      ["10.1234/abc", "password=12345"], ["10.1234/abc", r"C:\Users\secret"]):
            self.pages.return_value = pages
            with self.assertRaises(ValueError):
                self.ingest()
        self.assertFalse(self.folder.exists())

    def test_wrapped_scheme_preserves_path_and_secret_checks(self):
        from nexus_resume.wiki_pdf import UnsafePDF
        from nexus_resume.wiki_web import describe
        self.pages.return_value = ["10.1234/abc", "URL http\ns://openreview.net/forum?id=Yr"]
        self.assertIn("https://openreview.net",fetch_pdf(self.ingest()["id"], self.folder)["paragraphs"][1])
        for suspect in ("s:/private", "http\ns:/private", r"C:\Users\private", "http\ns://example.org/?token=private"):
            self.pages.return_value = ["10.1234/abc", suspect]
            with self.assertRaises(UnsafePDF) as caught:
                identify_pdf(self.path)
            msg = describe(caught.exception, "upload")
            self.assertIn("2쪽", msg)
            self.assertNotIn("private", msg)

    def test_arxiv_version_and_identity_binding(self):
        self.pages.return_value = ["arXiv:1512.03385v1 [cs.CV]"]
        with self.assertRaises(ValueError):
            self.ingest()
        self.node["doi"] = "10.48550/arxiv.1512.03385"
        uid = self.ingest()["id"]
        self.assertEqual(fetch_pdf(uid, self.folder)["url"], "https://arxiv.org/abs/1512.03385")

    def test_ambiguous_identifiers_or_private_link(self):
        for front in ("10.1234/abc 10.1234/xyz", "arXiv:1512.03385 and arXiv:1512.03386",
                      "10.1234/abc https://example.org/?token=abc"):
            self.pages.return_value = [front]
            with self.assertRaises(ValueError):
                identify_pdf(self.path)
        self.assertFalse(self.folder.exists())

    def test_reject_paths_and_invalid_pdf(self):
        with self.assertRaises(ValueError):
            fetch_pdf("../upload-" + "f" * 64, self.folder)
        for path in ("../paper.pdf", "file.txt", "//server/share.pdf"):
            with self.assertRaises(ValueError):
                identify_pdf(Path(path))
        self.path.write_bytes(b"not PDF")
        with self.assertRaises(ValueError):
            self.ingest()
        self.pages.assert_not_called()
