"""Offline acceptance tests for public paper search and its network boundary."""
import json
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from nexus_resume import public_papers as papers


def crossref(suffix="one", title="Rain prediction", **extra):
    return dict({"DOI": "10.1234/" + suffix, "title": [title], "type": "journal-article",
                 "published": {"date-parts": [[2020]]},
                 "author": [{"given": "A", "family": "Smith"}]}, **extra)


def openalex(suffix="one", title="Rain prediction", **extra):
    return dict(doi="https://doi.org/10.1234/" + suffix, display_name=title,
                publication_year=2020, type="article",
                authorships=[{"author": {"display_name": "A Smith"}}], **extra)


class PublicPapers(unittest.TestCase):
    def test_only_public_keywords_and_explicit_opt_in(self):
        with patch.object(papers, "HTTPSConnection") as network:
            for flag in [False, None, 1, "yes"]:
                with self.assertRaises(PermissionError):
                    papers.search_papers("rain", online=flag)
            for query in ("", " \t", "m@x", "sk-abcdefghijklmnopqr", "https://test", "x" * 241):
                with self.assertRaises(ValueError):
                    papers.search_papers(query, online=True)
            network.assert_not_called()

    def test_fixed_https_hosts_encoded_query_and_no_redirects(self):
        with patch.object(papers, "HTTPSConnection") as network:
            conn = network.return_value
            response = conn.getresponse.return_value
            response.status = 302
            with self.assertRaises(OSError):
                papers.search_papers("rain&rows=9", online=True)
            self.assertEqual([c.args[0] for c in network.call_args_list],
                             ["api.crossref.org", "api.openalex.org"])
            self.assertEqual(conn.close.call_count, 2)
            response.read.assert_not_called()
            for call in conn.request.call_args_list:
                method, path = call.args
                self.assertEqual((method, urlsplit(path).path), ("GET", "/works"))
                params = parse_qs(urlsplit(path).query)
                self.assertIn(["rain&rows=9"], params.values())
                self.assertNotIn("Authorization", call.kwargs["headers"])

    def test_size_limit_and_provider_outage_are_distinct_from_empty_search(self):
        with patch.object(papers, "HTTPSConnection") as network:
            response = network.return_value.getresponse.return_value
            response.status = 200
            response.read.side_effect = [b" " * (papers._BYTES + 1), b"not json"]
            with self.assertRaises(OSError):
                papers.search_papers("rain", online=True)
            response.read.assert_called_with(papers._BYTES + 1)
            response.read.side_effect = [b'{"message":{"items":[]}}', b'{"results":[]}']
            self.assertEqual(papers.search_papers("rain", online=True), [])

    def test_crossref_only_escapes_metadata_and_records_unavailable_provider(self):
        paper = crossref("EXAMPLE(1)", "<i>Rain</i> prediction",
                         abstract="<jats:p>" + "cloud " * 50 + "</jats:p>",
                         URL="https://untrusted.invalid/")
        with patch.object(papers, "HTTPSConnection") as network:
            response = network.return_value.getresponse.return_value
            response.status = 200
            response.read.side_effect = [json.dumps({"message": {"items": [paper]}}).encode(),
                                         TimeoutError()]
            result, = papers.search_papers("rain prediction", online=True)
        self.assertEqual(result["id"], "10.1234/example(1)")
        self.assertEqual(result["url"], "https://doi.org/10.1234/example%281%29")
        self.assertEqual(result["title"], "Rain prediction")
        self.assertEqual(result["authors"], ["A Smith"])
        self.assertEqual(result["year"], 2020)
        self.assertEqual(result["source"], "Crossref")
        self.assertEqual(result["unavailable_sources"], ["OpenAlex"])
        self.assertEqual(result["evidence"], "abstract_excerpt")
        self.assertEqual(result["abstract"].split(), ["cloud"] * 24)

    def test_openalex_preserves_only_contiguous_abstract_words(self):
        paper = openalex(abstract_inverted_index={"study": [1], "A": [0], "ignored": [3, 10**9]})
        with patch.object(papers, "_fetch", side_effect=[OSError(), [paper]]):
            result, = papers.search_papers("rain prediction", online=True)
        self.assertEqual(result["abstract"], "A study")
        self.assertEqual(result["source"], "OpenAlex")
        self.assertEqual(result["unavailable_sources"], ["Crossref"])

    def test_doi_deduplication_known_retraction_and_off_topic_filter(self):
        rows = [crossref("ONE"), crossref("two", "European Rain Prediction"),
                crossref("bad", "Unrelated Topic"), crossref("invalid?"), None, {},
                crossref("warn", "Retracted: Rain prediction"), crossref("three", type="book")]
        others = [openalex(), openalex("two", is_retracted=True), openalex("copy")]
        with patch.object(papers, "_fetch", side_effect=[rows, others]):
            result, = papers.search_papers("rain prediction", online=True)
        self.assertEqual(result["id"], "10.1234/one")
        self.assertEqual((result["abstract"], result["evidence"]), ("", "metadata"))

    def test_topical_candidates_and_widely_cited_anchor_fit_budget(self):
        rows = [crossref(str(i), f"Rain prediction temperature {i}") for i in range(20)]
        extra = [openalex("classic", "Rain and Temperature", cited_by_count=100)]
        with patch.object(papers, "_fetch", side_effect=[rows, extra]):
            results = papers.search_papers("rain prediction temperature", online=True)
        self.assertEqual(len(results), 8)
        self.assertIn("10.1234/classic", [row["id"] for row in results[:3]])
