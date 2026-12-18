"""Korea Journal curated source integrity and bounded, contact-free page reads."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

from nexus_resume import korean_papers as kp


class KoreanPapers(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def test_topic_relevance_and_citations(self):
        self.assertEqual(kp.search_korean("이미지 특성 연구"), [])
        self.assertEqual(kp.search_korean("윤동주의 서시"), kp.search_korean("Yun Dong-ju"))
        self.assertEqual(kp.search_korean("윤동주 후설 현상학")[0]["id"], "kj-2022-183")
        self.assertEqual(kp.search_korean("김진희 시인의 윤리")[0]["id"], "kj-2020-242")
        self.assertEqual(len(kp.search_korean("윤동주")), 2)
        for record in kp.search_korean("윤동주"):
            self.assertEqual(record["license_at_publication"], "CC BY-NC-ND")
            self.assertEqual(record["policy_url"], "https://www.accesson.kr/kj/menu/396/401/")

    @patch.object(kp, "_download")
    def test_no_network_without_permission_or_outside_catalog(self, get):
        with self.assertRaises(ValueError):
            kp.fetch_korean("https://invalid.test/fetch", self.folder, online=True)
        for permit in (False, 1, None):
            with self.assertRaises(PermissionError):
                kp.fetch_korean("kj-2020-242", self.folder, online=permit)
        get.assert_not_called()

    @patch.object(kp, "_pages")
    @patch.object(kp, "_download", return_value=b"changed")
    def test_changed_source_rejected_before_parsing_or_caching(self, get, parse):
        with self.assertRaisesRegex(ValueError, "checksum"):
            kp.fetch_korean("kj-2022-183", self.folder, online=True)
        parse.assert_not_called()
        self.assertFalse(list(self.folder.iterdir()))

    @patch.object(kp, "_pages")
    @patch.object(kp, "_download", return_value=b"example")
    def test_doi_page_count_and_contact_protection(self, get, parse):
        uid = "kj-2020-242"
        example = kp._PAPERS[uid]
        first = example["doi"] + " " + example["author"]
        with patch.dict(example, digest=kp.sha256(b"example").hexdigest()):
            for pages in ([first], ["wrong.123"] * 30, [first + "test@example.org"] * 30):
                parse.return_value = pages
                with self.assertRaisesRegex(ValueError, "Incomplete"):
                    kp.fetch_korean(uid, self.folder, online=True)
            parse.return_value = [first] + ["analysis"] * 29
            pages = kp.fetch_korean(uid, self.folder, online=True)
            self.assertEqual(len(pages["page_sha256"]), 30)
            self.assertEqual(pages["paragraphs"][0], first)
            get.reset_mock()
            self.assertEqual(kp.fetch_korean(uid, self.folder, online=False), pages)
            get.assert_not_called()
