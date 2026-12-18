"""Bounded OpenAlex expansion with offline replay of the discovery order.

An edge is counted once, in the category in which it was first observed.
Distances use all three kinds of discovery, without changing citation direction.
"""
from collections import defaultdict, deque
from copy import deepcopy
import re

from . import citations
from .research_protocol import digest, now, require

MAX_NODES = 150
_ROOT = ("seed", "source", "metadata_url", "indexed", "limit_per_relation", "retrieved_at")


def _valid_id(uid):
    return isinstance(uid, str) and citations._work(uid) == uid


def _keys(node):
    """Conservative edition matching. A title alone is never an identifier."""
    doi = (node.get("doi") or "").casefold().removeprefix("https://doi.org/")
    arxiv = (node.get("arxiv_id") or "").casefold()
    if doi.startswith("10.48550/arxiv."):
        arxiv = doi.removeprefix("10.48550/arxiv.")
    keys = set()
    if doi:
        keys.add(("doi", doi))
    if arxiv:
        keys.add(("arxiv", re.sub(r"v[1-9][0-9]*$", "", arxiv)))
    authors = node.get("authors") or []
    title = citations._title(node["title"])
    name = citations._title(authors[0]) if authors else ""
    preprint = bool(arxiv or node.get("type") in ("preprint", "posted-content"))
    return keys, (title, name) if title and name else None, preprint


class _Editions:
    def __init__(self):
        self.keys = set()
        self.titles = set()
        self.preprints = set()

    def add(self, node):
        keys, title, preprint = _keys(node)
        if keys & self.keys or title in (self.titles if preprint else self.preprints):
            return False
        self.keys.update(keys)
        if title:
            self.titles.add(title)
            if preprint:
                self.preprints.add(title)
        return True


def _edge(edge, center):
    src, dst, kind = edge["source"], edge["target"], edge["kind"]
    field = {"cites": "referenced_works", "related": "related_works"}.get(kind)
    api = citations._API + src
    require(field and src != dst and (kind != "related" or src == center)
            and edge["metadata_url"] == api and edge["proof"] == f"{api}#{field} contains {dst}",
            "Wrong edge provenance")
    return (src, dst, kind), ("related" if kind == "related" else "citing" if dst == center else "references")


def _distances(seed, edges, anchors=()):
    neighbors = defaultdict(set)
    for e in edges:
        neighbors[e["source"]].add(e["target"])
        neighbors[e["target"]].add(e["source"])
    # User-approved entry points count as one discovery step, never as citations.
    depth, queue = {seed: 0, **dict.fromkeys(anchors, 1)}, deque([seed,*anchors])
    while queue:
        uid = queue.popleft()
        for other in neighbors[uid]:
            if other not in depth:
                depth[other] = depth[uid] + 1
                queue.append(other)
    return depth


def _indexed(node):
    # Depth can decrease after a shortcut. The publisher can also correct a year.
    data = {k: v for k, v in node.items() if k not in ("depth", "index_year")}
    if "index_year" in node:
        data["year"] = node["index_year"]
    return data


def _receipt(graph, step, previous, nodes, edges):
    return digest(dict(previous=previous, root={k: graph[k] for k in _ROOT if k in graph},
                       step={k: v for k, v in step.items() if k != "sha256"},
                       nodes=[_indexed(n) for n in nodes], edges=edges))


def _sample(graph, center, sample):
    """Prepare a complete delta before changing the graph. Keep original proof IDs."""
    require(sample["seed"] == center and _valid_id(center), "Unexpected OpenAlex result")
    warnings = sample.get("warnings", [])
    require(isinstance(warnings, list) and all(isinstance(w, str) for w in warnings),
            "Invalid OpenAlex warnings")
    ids = {n["id"] for n in graph["nodes"]}
    editions = _Editions()
    for node in graph["nodes"]:
        editions.add(node)
    rows = {n["id"]: n for n in sample["nodes"]}
    require(center in rows and len(rows) == len(sample["nodes"]) and all(map(_valid_id, rows)),
            "Invalid OpenAlex nodes")
    nodes, edges, skipped = [], [], 0
    for uid in dict.fromkeys([center, *rows]):
        if uid in ids:
            continue
        node = rows[uid]
        if len(ids) >= MAX_NODES or not editions.add(node):
            skipped += 1
            continue
        ids.add(uid)
        nodes.append(deepcopy(node))
    seen = {(e["source"], e["target"], e["kind"]) for e in graph["edges"]}
    reached = {center}
    for e in sample["edges"]:
        key, _ = _edge(e, center)
        src, dst, _ = key
        require(src in rows and dst in rows, "Missing relation endpoint")
        if src in ids and dst in ids and key not in seen:
            edges.append(deepcopy(e))
            seen.add(key)
            if center in (src, dst):
                reached.update((src, dst))
    require(all(n["id"] in reached for n in nodes), "Disconnected discovery")
    return nodes, edges, skipped


def _record(graph, uid, nodes, edges, skipped, *, error="", warnings=(), admission=None):
    history = graph["history"]
    depth = next((n["depth"] for n in graph["nodes"] if n["id"] == uid), 0)
    step = dict(id=uid, ok=not error, depth=depth, added_nodes=len(nodes), added_edges=len(edges),
                skipped=skipped, error=error, at=now())
    if admission:
        step.update(admission=admission, depth=depth or 1)
    step["sha256"] = _receipt(graph, step, history[-1]["sha256"] if history else "", nodes, edges)
    graph["nodes"].extend(nodes)
    graph["edges"].extend(edges)
    for edge in edges:
        _, category = _edge(edge, uid)
        graph["counts"][category] += 1
    anchors = [x["id"] for x in [*history,step] if "admission" in x]
    depths = _distances(graph["seed"], graph["edges"], anchors)
    for node in graph["nodes"]:
        node["depth"] = depths[node["id"]]
    graph["warnings"].extend(f"{uid} · {w}" if history else w for w in warnings)
    if skipped:
        graph["warnings"].append(f"{uid} · 중복 판본 또는 탐색 상한으로 문헌 {skipped}편을 생략했습니다.")
    if error:
        graph["warnings"].append(f"{uid} · 조회에 실패하여 이 문헌의 후속 탐색을 건너뛰었습니다.")
    graph["failed" if error else "expanded"].append(uid)
    history.append(step)
    return step.copy()


def start(seed, *, online):
    """Resolve the seed once. A missing seed cannot yield a connected graph."""
    if online is not True:
        raise PermissionError("Explicit OpenAlex approval required")
    sample = citations.discover(seed, online=online, include_overlap=True)
    graph = {k: deepcopy(sample[k]) for k in _ROOT if k in sample}
    graph.update(nodes=[], edges=[], warnings=[], expanded=[], failed=[], history=[],
                 counts=dict(references=0, citing=0, related=0))
    uid = graph["seed"]
    _record(graph, uid, *_sample(graph, uid, sample), warnings=sample.get("warnings", []))
    verify_network(graph)
    return graph


def frontier(graph, max_depth):
    """Prioritize the nearest untried works; break ties in discovery order."""
    require(type(max_depth) is int and max_depth >= 0, "Invalid maximum depth")
    if len(graph["nodes"]) >= MAX_NODES:
        return []
    tried = set(graph["expanded"] + graph["failed"])
    return [n["id"] for n in sorted(graph["nodes"], key=lambda n: n["depth"])
            if n["depth"] < max_depth and n["id"] not in tried]


def expand(graph, work_id, *, online):
    """Try a known work at most once. Return its receipt or None for a no-op."""
    if online is not True:
        raise PermissionError("Explicit OpenAlex approval required")
    verify_network(graph)
    require(_valid_id(work_id) and work_id in {n["id"] for n in graph["nodes"]}, "Unknown expansion candidate")
    if work_id not in frontier(graph, MAX_NODES):
        return None
    try:
        sample = citations.discover(work_id, online=online, include_overlap=True)
        delta = _sample(graph, work_id, sample)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        # Never persist provider error strings, which can contain private diagnostics.
        return _record(graph, work_id, [], [], 0, error="lookup" if isinstance(exc, OSError) else "metadata")
    return _record(graph, work_id, *delta, warnings=sample.get("warnings", []))


def admit(graph, uid, report_hash, *, online, cites=None):
    """Expand an approved work without inventing a bibliographic edge to the seed."""
    if online is not True:
        raise PermissionError("Explicit OpenAlex approval required")
    verify_network(graph)
    require(_valid_id(uid) and uid != graph["seed"] and uid not in graph["failed"]
            and re.fullmatch("[a-f0-9]{64}", report_hash), "Invalid admission")
    if uid in graph["expanded"]:
        return
    require(len(graph["nodes"]) < MAX_NODES, "Graph limit reached")
    sample = citations.discover(uid, online=True, include_overlap=True)
    if cites and not any(e["source"]==uid and e["target"]==cites and e["kind"]=="cites" for e in sample["edges"]):
        # Reconfirm the citation even if it fell outside the six-paper reference sample.
        target=next((n for n in graph["nodes"] if n["id"]==cites),None)
        require(target and cites in citations._links(citations._resolve(uid,[],online=True),"referenced_works"),
                "Missing requested citation")
        if not any(n["id"]==cites for n in sample["nodes"]):
            sample["nodes"].append(target)
        api=citations._API+uid
        sample["edges"].append(dict(source=uid,target=cites,kind="cites",metadata_url=api,
                                    proof=f"{api}#referenced_works contains {cites}"))
    delta = _sample(graph, uid, sample)
    require(any(n["id"] == uid for n in [*graph["nodes"], *delta[0]]), "Duplicate edition")
    _record(graph, uid, *delta, admission=report_hash, warnings=sample.get("warnings", []))
    verify_network(graph)


def verify_network(graph):
    """Replay append-only slices, independently checking proofs, counts and paths."""
    try:
        _verify(graph)
    except (KeyError, IndexError, TypeError, AttributeError, OverflowError) as exc:
        raise ValueError("Invalid OpenAlex graph structure") from exc


def _verify(graph):
    seed, nodes, edges, history = (graph[k] for k in ("seed", "nodes", "edges", "history"))
    require(1 <= len(history) <= len(nodes) <= MAX_NODES and nodes[0]["id"] == seed, "Invalid graph size or seed")
    ids, seen, editions = set(), set(), _Editions()
    expanded, failed, depths, anchors = [], [], {}, []
    counts = dict(references=0, citing=0, related=0)
    previous = ""
    for step in history:
        uid, nn, ne = step["id"], step["added_nodes"], step["added_edges"]
        require(all(type(i) is int and i >= 0 for i in (nn, ne, step["skipped"], step["depth"]))
                and type(step["ok"]) is bool and uid not in expanded + failed and len(ids) < MAX_NODES,
                "Invalid expansion history")
        batch = nodes[len(ids):len(ids)+nn]
        if "admission" in step:
            require(previous and step["ok"] and re.fullmatch("[a-f0-9]{64}", step["admission"])
                    and step["depth"] == depths.get(uid, 1)
                    and (uid in ids or batch and batch[0]["id"] == uid), "Invalid admission step")
            anchors.append(uid)
        else:
            require((uid in ids and step["depth"] == depths[uid]) if previous else
                    (uid == seed and step["depth"] == 0 and step["ok"]), "Unknown or premature expansion")
        links = edges[len(seen):len(seen)+ne]
        require(len(batch) == nn and len(links) == ne, "Incomplete discovery delta")
        if step["ok"]:
            require(step["error"] == "", "Invalid success record")
            expanded.append(uid)
        else:
            require(step["error"] in ("lookup", "metadata") and nn == ne == step["skipped"] == 0,
                    "Invalid failure record")
            failed.append(uid)
        for node in batch:
            key = node["id"]
            require(_valid_id(key) and key not in ids and editions.add(node), "Duplicate work or edition")
            if "index_year" in node:
                correction = f"{key}의 OpenAlex 연도 {node['index_year']}와 발행처 연도 {node['year']}가 달라 발행처를 따릅니다."
                require(node["year"] != node["index_year"] and correction in graph["warnings"],
                        "Unexplained publication year override")
            ids.add(key)
        reached = {uid}
        for edge in links:
            key, category = _edge(edge, uid)
            require(key not in seen and {key[0], key[1]} <= ids, "Duplicate or dangling edge")
            seen.add(key)
            if uid in key[:2]:
                reached.update(key[:2])
            counts[category] += 1
        require(all(node["id"] in reached for node in batch), "Missing discovery path")
        depths = _distances(seed, edges[:len(seen)], anchors)
        require(ids == depths.keys(), "Disconnected discovery")
        previous = _receipt(graph, step, previous, batch, links)
        require(previous == step["sha256"], "Changed discovery evidence or history")
    require(len(ids) == len(nodes) and len(seen) == len(edges)
            and expanded == graph["expanded"] and failed == graph["failed"], "Incomplete expansion history")
    require(all(type(n["depth"]) is int and n["depth"] == depths[n["id"]] for n in nodes),
            "Incorrect minimum hop depth")
    require(digest(counts) == digest(graph["counts"]), "Relation count mismatch")
