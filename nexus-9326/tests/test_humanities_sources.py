"""Offline fixtures exercise public journal selection and the local reading cache."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from nexus_resume import humanities_sources as hs


PARAGRAPHS = [f"Section {i}. " + "The letter invites a second reading. " * 18 for i in range(7)]
PARAGRAPHS = [s.strip() for s in PARAGRAPHS]
BODY = "".join(f"<p>{p}<sup>5</sup></p>" for p in PARAGRAPHS)
DOC = f"""
<div><p>Other stories</p></div>
<h2 class="publication-article-title">Corresponding Fictions: Elizabeth Bennet’s <i>Letters</i></h2>
<span class="author-name">Mia Barzilay Freund</span>
<p>Author bio and address user@example.org</p>
<div class="typography publication-article-text sixty-bottom">
  <script>disallowed()</script><div>{BODY}</div>
  <h5>Works Cited</h5><p>Unused material</p>
</div>
<p>Contact the journal</p>"""


def checksum(paragraphs):
    return sha256("\n\n".join(paragraphs).encode()).hexdigest()


class JournalSources(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def test_topic_ranking_and_nonmatches(self):
        for text in ["Elizabeth reading Darcy's letter", "오만과 편견에서 엘리자베스가 다아시의 편지를 읽다"]:
            papers = hs.search_humanities(text)
            self.assertEqual([p["id"] for p in papers[:2]], ["freund", "makin"])
            self.assertTrue(all(p["url"].startswith("https://www.jasna.org/") for p in papers))
        self.assertEqual(hs.search_humanities("free indirect discourse")[0]["id"], "white-smith")
        self.assertEqual(hs.search_humanities("marriage law")[0]["id"], "hall")
        self.assertEqual(hs.search_humanities("american reception")[0]["id"], "wells")
        self.assertEqual(hs.search_humanities("chemistry and physics"), [])

    @patch.object(hs, "HTTPSConnection")
    def test_unknown_ids_and_missing_authorization_cannot_start_http(self, client):
        for key in ("../../secret", "https://example.org", "bad/id", 9):
            with self.assertRaises(ValueError):
                hs.fetch_humanities(key, self.folder, online=True)
        for permission in [False, 1, "true", None]:
            with self.assertRaises(PermissionError):
                hs.fetch_humanities("freund", self.folder, online=permission)
        client.assert_not_called()

    @patch.object(hs, "HTTPSConnection")
    def test_body_is_sanitized_and_cached_without_fetching_again(self, client):
        response = client.return_value.getresponse.return_value.__enter__.return_value
        response.status, response.length = 200, 0
        response.headers.get_content_type.return_value = "text/html"
        response.read.return_value = DOC.encode()
        with patch.dict(hs._BODY_HASH, freund=checksum(PARAGRAPHS)):
            record = hs.fetch_humanities("freund", self.folder, online=True)
            self.assertEqual(record["paragraphs"], PARAGRAPHS)
            self.assertEqual(record, hs.fetch_humanities("freund", self.folder, online=False))
            self.assertNotIn("@", (self.folder / "freund.json").read_text("utf-8"))
            client.assert_called_once_with("www.jasna.org", timeout=15)
            record["paragraphs"][0] += " invented"
            record["sha256"] = checksum(record["paragraphs"])
            (self.folder / "freund.json").write_text(json.dumps(record), encoding="utf-8")
            with self.assertRaises(ValueError):
                hs.fetch_humanities("freund", self.folder, online=False)

    @patch.object(hs, "HTTPSConnection")
    def test_rejects_redirects_partial_responses_and_identity_changes(self, client):
        response = client.return_value.getresponse.return_value.__enter__.return_value
        response.headers.get_content_type.return_value = "text/html"
        for status, length, body in [(301, 0, DOC), (200, 4, DOC), (200, 0, DOC.replace("Mia", "Other"))]:
            response.status, response.length = status, length
            response.read.return_value = body.encode()
            with self.assertRaises((ValueError, OSError)):
                hs.fetch_humanities("freund", self.folder, online=True)
        self.assertFalse(any(self.folder.iterdir()))

    def test_no_email_addresses_in_paragraphs(self):
        with self.assertRaisesRegex(ValueError, "unsuitable"):
            hs._record("freund", PARAGRAPHS + ["user@example.org"])
