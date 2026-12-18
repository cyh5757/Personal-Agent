"""Offline OpenAlex exploration, alias handling and replay."""
from copy import deepcopy
import json
import unittest
from unittest.mock import patch

from nexus_resume import citations, wiki_network as net


def sample(center, refs=(), citing=(), related=()):
    def work(i):
        return citations._node(dict(id=f"W{i}", title=f"Paper {i}", publication_year=2020))

    edges = []
    for src, dst, kind in ([(center, i, "cites") for i in refs]
                           + [(i, center, "cites") for i in citing]
                           + [(center, i, "related") for i in related]):
        api = f"https://api.openalex.org/works/W{src}"
        field = "related_works" if kind == "related" else "referenced_works"
        edges.append(dict(source=f"W{src}", target=f"W{dst}", kind=kind, metadata_url=api,
                          proof=f"{api}#{field} contains W{dst}"))
    return dict(seed=f"W{center}", nodes=[work(i) for i in dict.fromkeys([center, *refs, *citing, *related])],
                edges=edges, warnings=[], indexed=dict(references=len(refs), citing=len(citing), related=len(related)))


class WikiNetwork(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(citations, "HTTPSConnection", side_effect=AssertionError("offline only")))

    def test_multi_hop_cycles_direction_and_shorter_path(self):
        with patch.object(citations, "discover", side_effect=[
                sample(1, [2], [3], [4]), sample(2, [1, 5], [1, 6]), sample(5, [7]), sample(3, [7])
        ]) as lookup:
            graph = net.start("W1", online=True)
            self.assertEqual(net.frontier(graph, 1), [])
            self.assertEqual(net.frontier(graph, 2), ["W2", "W3", "W4"])
            step = net.expand(graph, "W2", online=True)
            self.assertEqual((step["added_nodes"], step["added_edges"]), (2, 3))
            self.assertEqual(net.frontier(graph, 3), ["W3", "W4", "W5", "W6"])
            net.expand(graph, "W5", online=True)
            self.assertEqual(graph["nodes"][-1]["depth"], 3)
            before = deepcopy(graph["history"])
            net.expand(graph, "W3", online=True)
            self.assertEqual(graph["nodes"][-1]["depth"], 2)
            self.assertEqual(before, graph["history"][:-1])
            self.assertEqual(graph["expanded"], ["W1", "W2", "W5", "W3"])
            self.assertEqual(graph["counts"], dict(references=5, citing=2, related=1))
            self.assertIsNone(net.expand(graph, "W1", online=True))
            self.assertIsNone(net.expand(graph, "W2", online=True))
            with self.assertRaises(ValueError):
                net.expand(graph, "W99", online=True)
            self.assertEqual(lookup.call_count, 4)
            lookup.assert_called_with("W3", online=True, include_overlap=True)
        net.verify_network(json.loads(json.dumps(graph)))

    def test_deduplicate_editions_without_transferring_citations(self):
        first, second = sample(1, [2, 3, 4]), sample(2, [5, 6, 7, 8])
        first["nodes"][1]["doi"] = "10.1000/abc"
        first["nodes"][2]["arxiv_id"] = "1512.03385"
        first["nodes"][3].update(title="A study", authors=["Kim J."])
        second["nodes"][1]["doi"] = "10.1000/ABC"
        second["nodes"][2]["doi"] = "10.48550/arXiv.1512.03385v2"
        second["nodes"][3].update(type="preprint", title="A Study!", authors=["Kim J"])
        second["nodes"][4].update(type="preprint", title="A Study", authors=["Other"])
        with patch.object(citations, "discover", side_effect=[first, second]):
            graph = net.start("W1", online=True)
            step = net.expand(graph, "W2", online=True)
        self.assertEqual(step["skipped"], 3)
        self.assertEqual(net.frontier(graph, 3), ["W3", "W4", "W8"])
        self.assertEqual([e["target"] for e in graph["edges"] if e["source"] == "W2"], ["W8"])
        net.verify_network(graph)

    def test_failed_lookup_cannot_loop_or_leak_errors(self):
        with patch.object(citations, "discover", side_effect=[
                sample(1, [2, 3]), OSError("sensitive error"), sample(8, [4])
        ]) as lookup:
            for denied in (False, 1, None):
                with self.assertRaises(PermissionError):
                    net.start("W1", online=denied)
            graph = net.start("W1", online=True)
            with self.assertRaises(PermissionError):
                net.expand(graph, "W2", online=False)
            self.assertFalse(net.expand(graph, "W2", online=True)["ok"])
            self.assertIsNone(net.expand(graph, "W2", online=True))
            self.assertFalse(net.expand(graph, "W3", online=True)["ok"])
            self.assertEqual(graph["failed"], ["W2", "W3"])
            self.assertEqual(net.frontier(graph, 3), [])
            self.assertNotIn("sensitive", json.dumps(graph))
            self.assertEqual(lookup.call_count, 3)
        net.verify_network(graph)

    def test_bounded_at_150_and_no_more_calls(self):
        def fetch(work_id, **options):
            start = (int(work_id[1:]) - 1) * 18 + 2
            return sample(int(work_id[1:]), range(start, start+6), range(start+6, start+12),
                          range(start+12, start+18))
        with patch.object(citations, "discover", side_effect=fetch) as lookup:
            graph = net.start("W1", online=True)
            for i in range(2, 10):
                net.expand(graph, f"W{i}", online=True)
            self.assertEqual(len(graph["nodes"]), 150)
            self.assertEqual(net.frontier(graph, 3), [])
            self.assertIsNone(net.expand(graph, "W10", online=True))
            self.assertEqual(lookup.call_count, 9)
        net.verify_network(graph)

    def test_history_and_evidence_tampering(self):
        with patch.object(citations, "discover", side_effect=[sample(1, [2]), sample(2, [3])]):
            graph = net.start("W1", online=True)
            net.expand(graph, "W2", online=True)
        for edit in [
            lambda g: g["history"].reverse(), lambda g: g["history"][1].update(skipped=1),
            lambda g: g["history"][0].update(sha256="00"), lambda g: g["nodes"][2].update(depth=1),
            lambda g: g["expanded"].reverse(), lambda g: g["failed"].append("W1"),
            lambda g: g["edges"][0].update(proof="not proof"), lambda g: g["edges"].pop(),
            lambda g: g["edges"][1].update(source="W1"), lambda g: g["nodes"][0].update(title="new title"),
            lambda g: g["nodes"][0].update(year=2019, index_year=2020),
            lambda g: g["counts"].update(references=1), lambda g: g["indexed"].update(references=0),
        ]:
            altered = deepcopy(graph)
            edit(altered)
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                net.verify_network(altered)
        from nexus_resume.wiki import _align
        graph["nodes"][0]["doi"] = "10.1000/abc"
        with patch.object(citations, "discover", return_value=dict(sample(1), nodes=graph["nodes"][:1])):
            corrected = net.start("W1", online=True)
        _align(dict(graph=corrected, readings=[dict(doi="10.1000/abc", year=2019)]))
        self.assertEqual(corrected["nodes"][0]["index_year"], 2020)
        net.verify_network(corrected)

    def test_overlap_adds_seed_and_peer_proof_without_new_requests(self):
        # Reproduce the seventh-reference case with synthetic OpenAlex responses.
        uid, related = "W2968210605", "W2934842096"
        six = [f"W{i}" for i in range(1, 7)]
        response = [
            dict(id=uid, title="D19-1002", referenced_works=[*six, related], related_works=[related]),
            dict(results=[dict(id=k, title=k) for k in six] + [
                dict(id=related, title="N19-1357", referenced_works=[uid, "W1", "W30"])]),
            dict(results=[dict(id="W20", title="Later paper", referenced_works=[uid, related])]),
        ]
        with patch.object(citations, "_get", side_effect=response):
            ordinary = citations.discover(uid, online=True)
        self.assertEqual(ordinary["counts"], dict(references=6, citing=1, related=1))
        with patch.object(citations, "_get", side_effect=response) as fetch:
            graph = net.start(uid, online=True)
            self.assertEqual(fetch.call_count, 3)
        self.assertEqual(len(graph["nodes"]), len(ordinary["nodes"]))
        links = {(e["source"], e["target"], e["kind"]) for e in graph["edges"]}
        self.assertTrue({(uid, related, "related"), (uid, related, "cites"), (related, uid, "cites"),
                         (related, "W1", "cites"), ("W20", related, "cites")} <= links)
        self.assertEqual(graph["counts"], dict(references=9, citing=2, related=1))
        net.verify_network(graph)
