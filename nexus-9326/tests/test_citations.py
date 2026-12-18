"""Offline checks for the evidence-backed OpenAlex graph."""
import unittest
from unittest.mock import patch

from nexus_resume import citations as c


def row(i, **more):
    return dict(id=f"https://openalex.org/W{i}", title=f"Work {i}", **more)


class Citations(unittest.TestCase):
    def test_identifier_forms_and_privacy_gate(self):
        for value, expected in [
            ("10.1109/CVPR.2016.90", ("doi", "10.1109/cvpr.2016.90")),
            ("https://doi.org/10.1000/Example?tracking=1", ("doi", "10.1000/example")),
            ("arXiv:1512.03385v1", ("arxiv", "1512.03385")),
            ("https://arxiv.org/pdf/1512.03385.pdf", ("arxiv", "1512.03385")),
            ("https://api.openalex.org/works/W3037737301", ("work", "W3037737301")),
            ("https://www.accesson.kr/kj/v.60/2/242/8526", ("doi", "10.25024/kj.2020.60.2.242")),
            ("Attention Is All You Need", ("title", "Attention Is All You Need")),
        ]:
            self.assertEqual(c._seed(value), expected)
        with patch.object(c, "HTTPSConnection", side_effect=AssertionError):
            for denied in (False, 1, "yes", None):
                with self.assertRaises(PermissionError):
                    c.discover("W1", online=denied)
            for bad in (None, "", "https://localhost/file", "http://doi.org@evil.com/10.1000/example",
                        "https://doi.org/../../data", "token=example", r"C:\private\file", "W1/../"):
                with self.assertRaises(ValueError):
                    c.discover(bad, online=True)

    def test_direction_retraction_unverified_incoming_and_recommendations(self):
        center = row(1, referenced_works=["W2", "W2", "W3"], related_works=["W4"], cited_by_count=2)
        responses = [center, {"results": [row(2), row(3, is_retracted=True), row(4), row(8)]},
                     {"results": [row(5, referenced_works=["W1"]), row(6)]}]
        with patch.object(c, "_get", side_effect=responses):
            graph = c.discover("W1", online=True)
        self.assertEqual(graph["seed"], "W1")
        self.assertEqual([n["id"] for n in graph["nodes"]], ["W1", "W2", "W5", "W4"])
        self.assertEqual([(e["source"], e["target"], e["kind"]) for e in graph["edges"]],
                         [("W1", "W2", "cites"), ("W5", "W1", "cites"), ("W1", "W4", "related")])
        self.assertTrue(all(e["source"] in e["proof"] and e["target"] in e["proof"] for e in graph["edges"]))
        self.assertEqual(graph["counts"], dict(references=1, citing=1, related=1))
        self.assertTrue(graph["warnings"])

    def test_exact_title_match_required_and_duplicate_title_flagged(self):
        with patch.object(c, "_get", return_value={"results": [row(3)]}):
            with self.assertRaises(ValueError):
                c.discover("Work 4", online=True)
        with patch.object(c, "_get", side_effect=[{"results": [row(3), dict(row(5), title="Work 3")]},
                                                  {"results": []}]):
            graph = c.discover("WORK 3", online=True)
            self.assertTrue(any("동일한 제목" in s for s in graph["warnings"]))

    def test_seed_mismatch_or_retraction_never_returns_graph(self):
        for bad in ("W2", "10.1234/abc", "arxiv:1706.03762"):
            with patch.object(c, "_get", return_value=row(1)), self.assertRaises(ValueError):
                c.discover(bad, online=True)
        with patch.object(c, "_get", return_value=row(1, is_retracted=True)), self.assertRaises(ValueError):
            c.discover("W1", online=True)

    def test_bounded_expansion_and_index_outage(self):
        refs = [f"W{i}" for i in range(2, 22)]
        with patch.object(c, "_get", side_effect=[row(1, referenced_works=refs),
                                                  {"results": [row(i) for i in range(2, 22)]},
                                                  OSError()]):
            graph = c.discover("W1", online=True)
        self.assertEqual(len(graph["edges"]), 6)
        self.assertEqual(graph["indexed"]["references"], 20)
        self.assertTrue(any("조회에 실패" in s for s in graph["warnings"]))

    def test_fixed_origin_no_redirect_or_oversize(self):
        for status, length in [(302, 0), (200, c._BYTES+1)]:
            with patch.object(c, "HTTPSConnection") as http:
                r = http.return_value.getresponse.return_value.__enter__.return_value
                r.status, r.length = status, length
                with self.assertRaises(OSError):
                    c.discover("W1", online=True)
                http.assert_called_once_with("api.openalex.org", timeout=15)
                r.read.assert_not_called()
