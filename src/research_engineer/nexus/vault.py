from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID, uuid5


def _text(value: str) -> str:
    return escape(" ".join(value.split())).replace("[", "&#91;").replace("]", "&#93;")


def project_notes(history: list[dict]) -> dict[str, list[str]]:
    if not history:
        raise ValueError("No events found for this project")
    snapshot = history[-1]["snapshot"]
    project = snapshot["project"]
    notes = {
        "Project": [
            f"# {_text(project['project_name'])}", "", "- 목표 [[Goal]]",
            f"- 현재 상태 `{snapshot['status']}`",
            f"- 현재 스냅샷 {snapshot['version']}",
        ],
        "Goal": [f"# {_text(project['goal'])}", "", "- 관련 프로젝트 [[Project]]"],
    }
    evidence_notes = {}
    for record in history:
        event, decision = record["event"], record["decision"]
        event_id = event["event_id"]
        payload = event["payload"]
        decision_note = f"Decision-{event_id}"
        notes["Project"].append(f"- 판단 [[{decision_note}]]")
        lines = [
            f"# 판단 {record['snapshot']['version']}", "", "- 프로젝트 [[Project]]",
            f"- 결과 `{decision['decision']}` · `{decision['status']}`",
            f"- 기록 시각 {record['recorded_at']}",
        ]
        if event["event_type"] == "latency_target_set":
            name = f"Requirement-{event_id}"
            evidence_notes[event_id] = name
            notes[name] = [
                f"# 지연시간 목표 {payload['latency_ms']} ms", "", "- 관련 목표 [[Goal]]",
                f"- 출처 {_text(event['source'])}", f"- 변경 기록 [[{decision_note}]]",
            ]
            lines.append(f"- 목표 [[{name}]]")
        elif event["event_type"] == "latency_measured":
            name = f"Measurement-{event_id}"
            evidence_notes[event_id] = name
            experiment_id = uuid5(UUID(project["id"]), payload["experiment_id"])
            experiment = f"Experiment-{experiment_id}"
            notes.setdefault(experiment, [
                f"# 실험 {_text(payload['experiment_id'])}", "", "- 프로젝트 [[Project]]",
            ]).append(f"- 관측 [[{name}]]")
            notes[name] = [
                f"# 지연시간 관측 {payload['latency_ms']} ms", "", f"- 실험 [[{experiment}]]",
                f"- 출처 {_text(event['source'])}", f"- 커밋 {_text(payload['commit_hash'])}",
                f"- 관측 시각 {payload['observed_at']}", f"- 판단 [[{decision_note}]]",
            ]
            if payload["supersedes_id"]:
                notes[name].append(f"- 정정 대상 [[{evidence_notes[payload['supersedes_id']]}]]")
        if "conditions" in payload:
            notes[evidence_notes[event_id]].extend(
                ["", "## 측정 조건", ""]
                + [f"- {key} · {_text(str(value))}" for key, value in payload["conditions"].items()],
            )
        lines.extend(f"- 근거 [[{evidence_notes[item]}]]" for item in decision["evidence_ids"])
        for condition in decision.get("different_conditions", []):
            lines.append(f"- 비교 불가 조건 `{condition}`")
        if decision.get("gap_id") == event_id:
            gap = f"Gap-{event_id}"
            notes[gap] = [
                f"# 지연시간 목표 초과 {decision['excess_ms']} ms", "",
                "- 관련 목표 [[Goal]]", f"- 발견 [[{decision_note}]]",
                *[f"- 근거 [[{evidence_notes[item]}]]" for item in decision["evidence_ids"]],
            ]
            lines.append(f"- 발견한 Gap [[{gap}]]")
        if closed := decision.get("closed_gap"):
            gap = f"Gap-{closed['id']}"
            notes[gap].append(f"- 종료 [[{decision_note}]] · `{closed['status']}`")
            lines.append(f"- 종료한 Gap [[{gap}]] · `{closed['status']}`")
        notes[decision_note] = lines
    return notes


def export_vault(history: list[dict], destination: Path) -> int:
    notes = project_notes(history)
    if destination.exists():
        raise FileExistsError(f"Vault destination already exists: {destination}")
    with TemporaryDirectory(dir=destination.parent) as temporary:
        staged = Path(temporary) / "vault"
        staged.mkdir()
        for name, lines in notes.items():
            (staged / f"{name}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        staged.rename(destination)
    return len(notes)
