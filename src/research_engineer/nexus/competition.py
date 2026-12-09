import json
from dataclasses import asdict, replace
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4, uuid5

from .notebook import Note, ResearchProfile, notes_from_history
from .notebook_agent import NotebookAnswer, ask_notebook
from .repository import NexusRepository
from .schema import load_event


def replay_competition(
    fixture: Path, profile: ResearchProfile | None = None,
) -> tuple[list[dict], dict[str, Note]]:
    """Run the same non-urgent latency event under three profiles and the user's setting."""
    events = [load_event(item) for item in json.loads(fixture.read_text(encoding="utf-8"))]
    project, target, measurement, duplicate, correction = events[:5]
    default_target = target.payload["latency_ms"]
    relaxed_target = events[-1].payload["latency_ms"]
    results = []
    with TemporaryDirectory(prefix="nexus-replay-") as directory:
        for name, settings in (
            ("standard", ResearchProfile(default_target)),
            ("focus", ResearchProfile(default_target, focus_mode=True)),
            ("relaxed", ResearchProfile(relaxed_target)),
            ("personal", profile or ResearchProfile(default_target)),
        ):
            repository = NexusRepository(Path(directory) / f"{name}.sqlite3")
            repository.apply(project)
            requirement = replace(
                target, event_id=uuid5(target.event_id, str(settings.target_ms)),
                payload=dict(target.payload, latency_ms=settings.target_ms),
            )
            repository.apply(requirement)
            sequence = [measurement, duplicate, correction] if name == "standard" else [measurement]
            for event in sequence:
                assessment = repository.apply(event)
                ledger = repository.history(project.project_id)
                results.append(_entry(name, settings, event, assessment, ledger[-1]))
    return results, notes_from_history(ledger)


def _entry(name, profile, event, assessment, current: dict) -> dict:
    action = assessment["decision"]
    if action == "notify" and profile.focus_mode:
        action = "prepare"
        reason = "focus_mode"
    elif assessment.get("closed_gap"):
        action = "invalidate"
        reason = "corrected_observation"
    else:
        reason = assessment.get("reason", assessment.get("status"))
    decision = current["decision"]
    return {
        "run_id": str(uuid4()),
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "scenario": name,
        "profile": asdict(profile),
        "event": {
            "id": str(event.event_id), "latency_ms": event.payload["latency_ms"],
            "project_id": str(event.project_id),
            "source": event.source, "supersedes_id": event.payload.get("supersedes_id"),
        },
        "assessment": assessment,
        "evidence_snapshot_version": current["snapshot"]["version"],
        "action": action,
        "reason": reason,
        "evidence_ids": decision["evidence_ids"],
        "report_status": "ready" if action in {"notify", "prepare"} else "not_required",
    }


def prepare_report(model, entry: dict, notes: dict[str, Note]) -> tuple[NotebookAnswer, dict]:
    if entry["action"] not in {"notify", "prepare"}:
        raise ValueError("이 판단에는 조사 브리핑이 필요하지 않습니다.")
    requirement_id, observation_id = entry["evidence_ids"]
    target, measurement = f"Requirement-{requirement_id}", f"Measurement-{observation_id}"
    trace = {"model": getattr(model, "model_name", type(model).__name__)}
    answer = ask_notebook(
        model, notes,
        f"사용자 목표와 관측을 비교해 한국어 조사 브리핑을 작성해. "
        f"read_note로 목표 {target}와 관측 {measurement}을 반드시 읽고 둘 다 인용해. "
        f"목표·관측·차이, 확인된 사실과 가설, 측정 조건을 유지한 다음 확인 작업 한 가지를 "
        f"짧게 적어. 이미 승인되거나 실험이 실행됐다고 표현하지 마.",
        measurement,
        trace=trace,
    )
    if answer.insufficient_evidence or not {target, measurement}.issubset(answer.citations):
        raise ValueError("브리핑에 목표와 관측의 근거가 모두 필요합니다.")
    return answer, trace
