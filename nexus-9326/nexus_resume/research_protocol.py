"""Public research contract. Rebuilding a study never requires a provider."""
import ast
import csv
from datetime import datetime, timezone
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import re


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def compact(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":"))


def digest(obj):
    return sha256(compact(obj).encode()).hexdigest()


def file_sha(path):
    return sha256(path.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False, allow_nan=False)
        stream.write("\n")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(value, message):
    if not value:
        raise ValueError(message)


def public_text(text, *, limit=1200):
    """Reject common accidental disclosures. The caller must still opt into public search."""
    require(isinstance(text, str) and text.strip() and len(text) <= limit
            and not re.search(r"(?i)sk-[a-z0-9_-]{12}|(?:https?|file|ftp)://|[\w.+-]+@[\w.-]+\.\w+|"
                              r"(?:api[_-]?key|token|password|passwd|secret|authorization)['\"]?\s*[:=]|"
                              r"\bbearer\s+\S{8}|[a-z]:[\\/]|\\\\|~/|/(?:home|users|root|mnt|media|"
                              r"private|tmp|var|etc|volumes)/|[\x00-\x08\x0b-\x1f\x7f]", text),
            "Only public topic text or keywords are permitted")
    return text


def describe(folder, record):
    """Report schema and eligibility. Never pass examples or test labels to the planner."""
    name = record["file"]
    require(re.fullmatch(r"[A-Za-z0-9_-]+\.csv", name), "Invalid data filename")
    path = folder / name
    require(not path.is_symlink() and file_sha(path) == record["sha256"], "Dataset changed")
    targets = record["targets"]
    predictors = set(record["features"]) - set(targets)
    numeric = predictors | set(targets)
    # Cap cardinality tracking. Neither labels nor per-class counts leave this function.
    labels = {name: set() for name in targets}
    count = 0
    with path.open(encoding="utf-8-sig", newline="") as src:
        reader = csv.DictReader(src, strict=True)
        require(reader.fieldnames == record["columns"] and set(targets) <= set(reader.fieldnames),
                "Column metadata mismatch")
        for count, row in enumerate(reader, 1):
            require(count <= 20000 and None not in row and None not in row.values(), "Invalid CSV dimensions")
            for target in list(labels):
                label = row[target].strip()
                if not label or len(label) > 128 or label.casefold() in {"?", "nan", "none", "null", "na", "n/a"}:
                    del labels[target]
                elif len(labels[target]) <= 50:
                    labels[target].add(label)
            for k in numeric.copy():
                try:
                    value = float(row[k])
                    if isfinite(value) and abs(value) <= 1e12:
                        continue
                except (TypeError, ValueError):
                    pass
                numeric.remove(k)
    require(count == record["rows"], "Row count mismatch")
    tasks = {}
    for key, levels in labels.items():
        choices = []
        if key in numeric and len(levels) >= 2:
            choices.append("regression")
        if 2 <= len(levels) <= 50:
            choices.append("classification")
        if choices:
            tasks[key] = choices
    complete = [f for f in record["columns"] if f in predictors and f in numeric]
    return dict(file=name, rows=count, targets=list(tasks), target_tasks=tasks,
                numeric=complete, sha256=record["sha256"])


def compile_study(program, schemas):
    """Interpret a small language of Python calls. Never eval, import or run model source."""
    require(isinstance(program, str) and 0 < len(program) <= 4000, "Expected short program")
    try:
        calls = ast.parse(program).body
    except (SyntaxError, RecursionError, ValueError) as exc:
        raise ValueError("Invalid program syntax") from exc
    require(1 <= len(calls) <= 4, "Specify one to four independent trials")
    specs, seen = [], set()
    by_name = {s["file"]: s for s in schemas}
    for stmt in calls:
        require(isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call), "Calls only")
        call = stmt.value
        require(isinstance(call.func, ast.Name) and call.func.id in {"regress", "classify"}
                and not call.keywords and len(call.args) == 4, "Expected regress or classify with four arguments")
        try:
            name, target, method, columns = map(ast.literal_eval, call.args)
        except (TypeError, ValueError, RecursionError) as exc:
            raise ValueError("Arguments must be literals") from exc
        require(isinstance(name, str) and name in by_name, "Choose an observed CSV file")
        source = by_name[name]
        require(isinstance(target, str) and target in source["targets"], "Choose a registered target")
        require(method in ("knn", "ridge"), "Unknown method")
        features = list(source["numeric"]) if columns == "*" else columns
        require(isinstance(features, list) and 1 <= len(features) <= 32
                and all(isinstance(f, str) and f in source["numeric"] for f in features)
                and len(features) == len(set(features)) and target not in features,
                "Use 1 to 32 unique complete numeric predictors")
        require(30 <= source["rows"] <= 20000, "Row limit exceeded")
        require(method != "knn" or source["rows"] <= 5000, "Use ridge above 5000 rows")
        task = "regression" if call.func.id == "regress" else "classification"
        require(task in source["target_tasks"][target], "Choose a compatible task for this target")
        # Canonical CSV order prevents reordering from consuming another trial.
        features = [f for f in source["numeric"] if f in features]
        plan = dict(target=target, features=features, task=task, model=method, seed=20261218)
        uid = digest([name, plan])
        require(uid not in seen, "Duplicate trial")
        seen.add(uid)
        specs.append(dict(file=name, sha256=source["sha256"], plan=plan, trial=f"trial-{len(specs)+1}"))
    return specs


def preregister(study, folder, program, hypothesis, rationale):
    for text in (hypothesis, rationale):
        require(isinstance(text, str) and 5 <= len(text.strip()) <= 1200, "Specify hypothesis and methodology")
    selection = study["selection"]
    schemas = [describe(folder / selection["directory"], r) for r in selection["files"]]
    specs = compile_study(program, schemas)
    # Validate the entire batch before locking the protocol or running the first
    # experiment. Use only structural checks here, never train or score a model.
    for spec in specs:
        plan = spec["plan"]
        classification = plan["task"] == "classification"
        x, y, first = [], [], {}
        with (folder / selection["directory"] / spec["file"]).open(encoding="utf-8-sig", newline="") as src:
            for i, row in enumerate(csv.DictReader(src)):
                vector = tuple(float(row[k]) for k in plan["features"])
                first.setdefault(vector, i)
                x.append(vector)
                label = row[plan["target"]].strip()
                y.append(label if classification else float(label))
        require(len(first) >= 20, "Need at least 20 unique predictor vectors")
        for column in zip(*x):
            if classification:
                require(not (len(set(column)) == len(set(y)) == len(set(zip(column, y)))),
                        "Exclude the one-to-one encoding of the target")
            else:
                require(list(column) != y, "Exclude the predictor that copies the target")
        ranked = sorted(first, key=lambda v: sha256(f"{plan['seed']}:{first[v]}".encode()).digest())
        held = set(ranked[:len(first) // 5])
        train = [label for vector, label in zip(x, y) if vector not in held]
        require(len(set(train)) >= 2, "Training target has no variation")
        require(not classification or set(train) == set(y), "A class is absent from training")
        if plan["model"] == "knn":
            work = len(train) * (len(y) - len(train)) * len(plan["features"])
            require(work <= 60_000_000, "5-NN work limit exceeded. Use fewer predictors or ridge")
    return dict(intent_sha256=digest(study["intent"]), selection_sha256=digest(selection),
                hypothesis=hypothesis, rationale=rationale, program=program, trials=specs,
                rule="Positive improvement over the training median (MAE) or majority (accuracy). "
                     "Report every holdout and its paired group bootstrap interval.")


def inventory(folder):
    files = {}
    for path in sorted(folder.rglob("*")):
        require(not path.is_symlink() and path.resolve().is_relative_to(folder.resolve()), "External link")
        if path.is_file() and path != folder / "checksums.json":
            files[path.relative_to(folder).as_posix()] = file_sha(path)
    return files


def check_replay(folder, study):
    from .public_data import verify_dataset
    from .experiment import verify_experiment

    selection = study["selection"]
    require(re.fullmatch(r"source-[12]", selection["directory"]), "Invalid evidence path")
    source = folder / selection["directory"]
    for record in selection["files"]:
        require(record["id"] == selection["id"] and verify_dataset(record, source), "Source mismatch")
    protocol = read(folder / "protocol.json")
    require(study["protocol_sha256"] == digest(protocol), "Changed protocol")
    args = {key: protocol[key] for key in ("program", "hypothesis", "rationale")}
    require(preregister(study, folder, **args) == protocol, "Plan mismatch")
    results = []
    for spec in protocol["trials"]:
        metrics = verify_experiment(source / spec["file"], folder / spec["trial"], spec["plan"])
        results.append(dict(trial=spec["trial"], metrics=metrics))
    require(digest(results) == digest(study["results"]), "Independent metrics mismatch")
    return results


def verify(folder: Path):
    """Replay raw data, generated code, split, metrics and primary evidence bindings."""
    from .research_report import render
    from .research_agent import short_papers, SINGLE
    from .research_audit import audit
    from .research import _review_tools

    require(read(folder / "checksums.json") == inventory(folder), "File inventory mismatch")
    s = read(folder / "study.json")
    require(s["intent"] == read(folder / "intent.json") and s["intent"]["state"] == "active"
            and s["human_review"] == "pending" and s["mode"] in {"live", "test"}, "Invalid intent")
    require(s["version"] in {1, 2} and s["status"] in {"checked", "contested", "blocked"}, "Incomplete study")
    calls, contexts = s["calls"], s["contexts"]
    require(calls and len({c["id"] for c in calls}) == len(calls), "Missing tool receipts")
    require([c["role"] for c in contexts] == ["master", "reviewer"]
            and contexts[0]["id"] != contexts[1]["id"], "Missing independent context")
    for context in contexts:
        handoff = dict(topic=s["intent"]["original"])
        if context["role"] == "reviewer" and s["blocker"]:
            handoff["blocked_draft"] = s["master"]
        require(context["handoff_sha256"] == digest(handoff), "Reviewer or master inputs changed")
        require(context["answer_sha256"] == digest(s[context["role"]]), "Changed answer")
        if s["mode"] == "live":
            require(context["turns"] == len(context["responses"]) and all(context["responses"]),
                    "Missing response records")
    for query in s["searches"]:
        require(any(c["tool"] == "find_" + query["kind"] and c["arguments"]["query"] == query["query"]
                    and c["receipt"] == digest(query) for c in calls), "Missing search receipt")
    master = [c["tool"] for c in calls if c["role"] == "master" and c["ok"]]
    reviewer = [c["tool"] for c in calls if c["role"] == "reviewer" and c["ok"]]
    plans = [c["arguments"]["todos"] for c in calls if c["tool"] == "write_todos" and c["ok"]]
    require(plans == s["plans"] and len(plans) == 2
            and any(t["status"] != "completed" for t in plans[0])
            and all(t["status"] == "completed" for t in plans[1]), "Invalid task history")
    require([c["role"] for c in calls] == sorted(c["role"] for c in calls), "Interleaved roles")
    require(master[0] == "write_todos" and {"find_papers", "find_datasets"} <= set(master)
            and reviewer == ["read_sources"] + (["recalculate"] if s["results"] else []),
            "Incomplete independent review")
    if s.get("selection"):
        choice = s["selection"]
        require(re.fullmatch(r"source-[12]", choice["directory"]), "Invalid evidence path")
        used = [c for c in calls if c["tool"] == "inspect_dataset" and c["ok"]]
        require(len(used) == 1 and used[0]["arguments"] ==
                dict(dataset_id=choice["id"], paper_ids=[p["id"] for p in choice["papers"]],
                     relevance=choice["relevance"]), "Selection mismatch")
        if s["compare"]:
            single = read(folder / "single-answer.json")
            require(single == s["one_shot"] and single["prompt"] == SINGLE
                    and single["model"] == contexts[0]["model"] and single["id"]
                    and single["input"] == dict(topic=s["intent"]["original"], papers=short_papers(choice["papers"]))
                    and single["at"] <= used[0]["at"], "Comparison mismatch")
    require(bool(s.get("one_shot")) == bool(s["compare"] and s.get("selection")), "Missing comparison")
    if s["status"] == "blocked":
        require(not s["results"] and s["blocker"] and "record_blocker" in master, "Invalid blocker")
    else:
        selection = s["selection"]
        for kind, rows in [("papers", selection["papers"]), ("datasets", [selection["dataset"]])]:
            found = [r for q in s["searches"] if q["kind"] == kind for r in q["records"]]
            require(rows and all(r in found for r in rows), "Evidence outside search")
        require(selection["dataset"]["id"] == selection["id"], "Invalid dataset reference")
        require("inspect_dataset" in master and master[-2:] == ["run_study", "write_todos"]
                and len([n for n in master if n == "run_study"]) == 1, "Protocol was not locked")
        run = next(c for c in calls if c["tool"] == "run_study" and c["ok"])
        require((s["status"] == "checked") == (s["reviewer"]["accepted"] is True), "Review mismatch")
        check_replay(folder, s)
        if s.get("stability"):
            from .research_stability import stress_test
            stress_test(folder, s, replay=True)
        else:
            require(not (folder / "stability").exists(), "Unbound additional trials")
        measurements = s["results"]
        challenge = dict(checked=s["results"], draft=s["master"])
        if s["version"] >= 2:
            checks = audit(folder, s)
            require(checks == read(folder / "audit.json"), "Changed model comparison")
            measurements = dict(measurements=s["results"], checks=checks)
            challenge["checks"] = checks
        protocol = read(folder / "protocol.json")
        require(run["arguments"] == {k: protocol[k] for k in ("program", "hypothesis", "rationale")}
                and run["receipt"] == digest(measurements)
                and calls[-1]["receipt"] == digest(challenge), "Trial receipt mismatch")
    source_read = next(c for c in calls if c["tool"] == "read_sources" and c["ok"])
    require(source_read["receipt"] == digest(_review_tools(s, folder)[0]()), "Reviewer source mismatch")
    if s["version"] >= 2:
        require((folder / "index.html").read_text("utf-8") == render(folder, s), "Report mismatch")
    return True
