"""Export reproducible decision records and Deep Agents tool traces for all demo domains."""

import argparse
import json
import os
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

from research_engineer.nexus.competition import replay_competition
from research_engineer.nexus.inbox import ResearchInbox
from research_engineer.nexus.notebook_agent import openai_model


ROOT = Path(__file__).resolve().parents[1]
CASES = (
    ("parcel", "택배 라벨 검사", "parcel-label-replay.json"),
    ("captions", "온라인 강의 실시간 자막", "lecture-captions-replay.json"),
    ("search", "사내 도움말 문서 검색", "knowledge-search-replay.json"),
)


def test_model(entry: dict):
    from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
    from langchain_core.messages import AIMessage

    class EvidenceTestModel(FakeMessagesListChatModel):
        def bind_tools(self, tools, **kwargs):
            return self

    requirement, observation = entry["evidence_ids"]
    citations = [f"Requirement-{requirement}", f"Measurement-{observation}"]
    target = entry["profile"]["target_ms"]
    latency = entry["event"]["latency_ms"]
    responses = [
        AIMessage(content="", tool_calls=[{
            "name": "read_note", "id": f"read-{index}", "args": {"note_id": note_id},
        }])
        for index, note_id in enumerate(citations, start=1)
    ]
    responses.append(AIMessage(content="", tool_calls=[{
        "name": "NotebookAnswer", "id": "report",
        "args": {
            "answer": (
                f"목표 {target}ms, 관측 {latency}ms, 초과 {latency - target}ms입니다. "
                "측정 조건을 유지한 채 대기 구간을 분리해 p95를 다시 확인합니다."
            ),
            "citations": citations, "insufficient_evidence": False,
        },
    }]))
    return EvidenceTestModel(responses=responses)


def export(output: Path, *, api_key: str | None = None) -> None:
    cases = []
    for key, label, filename in CASES:
        records, _ = replay_competition(ROOT / "fixtures" / filename)
        with TemporaryDirectory() as directory:
            inbox = ResearchInbox(Path(directory) / "inbox.sqlite3")
            project, events = inbox.bootstrap(ROOT / "fixtures" / filename)
            model_input = dict(records[-1], evidence_ids=[str(event.event_id) for event in events[1:3]])
            model = openai_model(api_key) if api_key else test_model(model_input)
            incoming = inbox.receive(events[2], focus_mode=(key == "captions"), model=model)
            _, investigation = inbox.current(project)
            if not investigation or investigation["brief"]["kind"] != "deepagents":
                raise RuntimeError(f"Unable to produce a grounded Deep Agents report for {key}")
            workspace_brief = investigation["brief"]
            inbox.receive(events[3])
            inbox.review(project, incoming["event_id"], approve=(key != "captions"))
            inbox.receive(events[4])
            workspace_activity = list(reversed(inbox.activity(project)))
        cases.append({
            "key": key, "label": label, "fixture": f"fixtures/{filename}", "records": records,
            "workspace_activity": workspace_activity, "workspace_brief": workspace_brief,
        })
    evidence = {
        "input_kind": "synthetic_fixture",
        "runtime": f"Deep Agents {version('deepagents')}",
        "report_model_kind": "live_openai" if api_key else "deterministic_test_model",
        "cases": cases,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--live", action="store_true", help="Use OpenAI instead of the test model")
    args = parser.parse_args()
    api_key = os.getenv("OPENAI_API_KEY") if args.live else None
    if args.live and not api_key:
        parser.error("--live requires OPENAI_API_KEY")
    export(args.output, api_key=api_key)


if __name__ == "__main__":
    main()
