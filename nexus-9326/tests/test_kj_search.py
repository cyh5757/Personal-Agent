"""Simulate OpenAlex and AccessON. No external requests."""
from pathlib import Path
import json
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from nexus_resume import kj_search as kj


DOI = "10.25024/kj.2022.62.1.158"
QUERY = json.dumps(dict(results=[dict(doi="https://doi.org/" + DOI, is_retracted=False)])).encode()
ISSUE = f"""
<a href="/kj/assets/pdf/28083/journal-62-1-158.pdf">PDF</a>
<a href="/kj/v.62/1/158/28083" class="ia_title">Test article</a>
<span>Example Author pp.158-160</span>
<a href="https://doi.org/{DOI}">DOI</a>""".encode()


class Journal(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        table = patch.dict(kj._SELECTED, clear=True)
        table.start()
        self.addCleanup(table.stop)

    @patch.object(kj, "_download")
    def test_unapproved_or_unbound(self, request):
        with self.assertRaises(PermissionError):
            kj.search_journal("poetry", online=False)
        with self.assertRaises(PermissionError):
            kj.fetch_journal("open-kj-28083", self.folder, online=True)
        with self.assertRaises(ValueError):
            kj.fetch_journal("open-kj-../11", self.folder, online=True)
        request.assert_not_called()

    @patch.object(kj, "_download")
    def test_invalid_publisher_link_or_doi(self, request):
        for source in (ISSUE.replace(b"/kj/assets/pdf", b"https://other.test/kj/assets/pdf"),
                       ISSUE.replace(DOI.encode(), b"10.1/no"), ISSUE.replace(b"/158/28083", b"/158/28084")):
            request.side_effect = [QUERY, source]
            self.assertEqual(kj.search_journal("poetry", online=True), [])

    @patch.object(kj, "_pages", return_value=["doi: " + DOI, "analysis", "references"])
    @patch.object(kj, "_download")
    def test_publisher_binding_and_offline_replay(self, request, _):
        request.side_effect = [QUERY, ISSUE, b"PDF bytes"]
        record, = kj.search_journal("Confucianism", online=True)
        self.assertEqual(record["id"], "open-kj-28083")
        record["pdf_url"] = "https://other.test"
        doc = kj.fetch_journal(record["id"], self.folder, online=True)
        request.assert_called_with("www.accesson.kr", "/kj/assets/pdf/28083/journal-62-1-158.pdf",
                                   kj._MAX_PDF, online=True)
        kj._SELECTED.clear()
        request.reset_mock()
        self.assertEqual(kj.fetch_journal(record["id"], self.folder, online=False), doc)
        (self.folder / "open-kj-28083.pdf").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "Changed PDF"):
            kj.fetch_journal(record["id"], self.folder, online=False)
        request.assert_not_called()

    @patch.object(kj, "_pages", return_value=["doi: " + DOI + "9", "analysis", "references"])
    @patch.object(kj, "_download")
    def test_pdf_doi_must_match(self, request, _):
        request.side_effect = [QUERY, ISSUE, b"PDF bytes"]
        record, = kj.search_journal("Confucianism", online=True)
        with self.assertRaisesRegex(ValueError, "identity"):
            kj.fetch_journal(record["id"], self.folder, online=True)
        self.assertFalse(list(self.folder.iterdir()))
