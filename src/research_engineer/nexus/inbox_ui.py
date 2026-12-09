import json
from dataclasses import asdict
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from uuid import NAMESPACE_URL, uuid4, uuid5

import streamlit as st

from ..events import AgentEvent, EventType
from .inbox import ResearchInbox
from .notebook import Notebook, ResearchProfile
from .notebook_agent import openai_model
from .schema import BenchmarkConditions


LABELS = {
    "notify": "목표 초과 감지", "prepare": "집중 시간 · 알림 보류",
    "silent": "중복 이벤트 · 침묵", "record": "측정 기록", "observe": "비교 조건이 다름",
    "approved": "조사 계획 확정", "rejected": "조사 거절",
    "deepagents_briefing": "Deep Agents 브리핑 작성", "briefing_failed": "모델 응답 확인 필요",
}


def _activity_title(event: dict) -> str:
    closed = event.get("assessment", {}).get("closed_gap")
    if closed:
        return "측정 회복 · 조사 종료" if closed["status"] == "resolved" else "근거 변경 · 이전 조사 무효화"
    return LABELS[event["action"]]


def _setup_project(inbox, notebook, project_id, case_id):
    st.subheader("프로젝트 시작")
    st.write("목표와 기준 조건을 등록하면 이후의 관측을 같은 기준으로 비교합니다.")
    with st.form("personal-project-setup"):
        name = st.text_input("프로젝트 이름", max_chars=100)
        aim = st.text_input("연구 목표", max_chars=200)
        target = st.number_input("p95 목표 (ms)", min_value=1, value=100)
        left, right = st.columns(2)
        model = left.text_input("모델 또는 파이프라인 버전")
        dataset = right.text_input("데이터셋 버전")
        hardware = left.text_input("측정 장비")
        input_size = right.text_input("입력 크기 또는 단위")
        batch = left.number_input("배치 크기", min_value=1, value=1)
        precision = right.text_input("정밀도", value="FP16")
        protocol = st.text_input("측정 프로토콜", value="워밍업 후 100회 p95, 대기시간 제외")
        if st.form_submit_button("프로젝트 만들기", type="primary"):
            try:
                conditions = BenchmarkConditions(model, dataset, hardware, batch, input_size, precision, protocol)
                if not inbox.current(project_id)[0]:
                    inbox.repository.apply(AgentEvent(
                        EventType.PROJECT_REGISTERED, "사용자가 만든 프로젝트", project_id,
                        payload={"project_name": name, "goal": aim},
                    ))
                inbox.repository.apply(AgentEvent(
                    EventType.LATENCY_TARGET_SET, "사용자가 정한 목표", project_id,
                    payload={"latency_ms": target, "conditions": asdict(conditions)},
                ))
                notebook.save_profile(ResearchProfile(target), case_id)
            except ValueError as error:
                st.error(str(error))
            else:
                st.rerun()


def render_inbox(
    notebook: Notebook, fixture: Path | None, case_id: str, api_key: str | None, *, local: bool,
) -> None:
    demo_versions = st.session_state.setdefault("inbox_demo_versions", {})
    suffix = f"-{demo_versions[case_id]}" if case_id in demo_versions else ""
    inbox = ResearchInbox(notebook.database.with_name(f"workspace-{case_id}{suffix}.sqlite3"))
    if fixture:
        project_id, events = inbox.bootstrap(fixture)
    else:
        project_id = uuid5(NAMESPACE_URL, "rnd-nexus-personal-workspace")
        events = []
    snapshot, investigation = inbox.current(project_id)
    if not snapshot.get("target"):
        _setup_project(inbox, notebook, project_id, case_id)
        return
    profile = notebook.profile(case_id, default_target=int(snapshot["target"]["latency_ms"]))
    if not snapshot["measurement"] and snapshot["target"]["latency_ms"] != profile.target_ms:
        inbox.apply_profile(project_id, profile)
        snapshot, investigation = inbox.current(project_id)
    target = snapshot["target"]
    observation = snapshot["measurement"]
    title = escape(snapshot["project"]["project_name"].split(" · ")[0])
    state = {"violated": "목표 초과", "met": "목표 충족", "incomparable": "비교 보류"}.get(
        snapshot["status"], "측정 대기",
    )
    observed = f"{observation['latency_ms']:g} <small>ms</small>" if observation else "—"
    focus = "집중 시간" if profile.focus_mode else "일반 시간"
    st.markdown(f"""
        <section class="nexus-project">
          <div><p class="nexus-project-mode">{focus}</p><h2>{title}</h2>
          <p class="nexus-project-goal">{escape(snapshot['project']['goal'])}</p></div>
          <div class="nexus-metrics">
            <div><span>p95 목표</span><strong>{target['latency_ms']:g} <small>ms</small></strong></div>
            <div><span>최근 관측</span><strong>{observed}</strong></div>
            <div><span>상태</span><strong class="nexus-state">{state}</strong></div>
          </div>
        </section>
        """, unsafe_allow_html=True)

    def receive(event: AgentEvent) -> None:
        try:
            model = openai_model(api_key) if api_key else None
            inbox.receive(event, focus_mode=profile.focus_mode, model=model)
        except ValueError as error:
            st.error(str(error))
        else:
            st.rerun()

    controls, history = st.columns([1.65, 1], gap="large")
    with controls:
        st.subheader("측정 접수")
        first_sample = events[2] if events else None
        sample_active = bool(first_sample and observation and observation["id"] == str(first_sample.event_id))
        if first_sample and observation is None:
            st.write("예제 벤치마크를 접수하면 현재 목표로 판단하고 다음 작업을 준비합니다.")
            if st.button(f"샘플 측정 접수 · {first_sample.payload['latency_ms']:g}ms", type="primary"):
                receive(first_sample)
        elif sample_active:
            duplicate, correction = st.columns(2)
            if duplicate.button("같은 이벤트 다시 보내기", width="stretch"):
                receive(first_sample)
            correction_value = events[4].payload["latency_ms"]
            if correction.button(f"정정본 접수 · {correction_value:g}ms", width="stretch"):
                receive(events[4])
        elif first_sample and observation.get("supersedes_id") == str(first_sample.event_id):
            st.caption("샘플 정정까지 처리했습니다. 다른 프로젝트로 전환해 다시 시연할 수 있습니다.")
        if local:
            with st.expander("내 벤치마크 입력", expanded=not events and observation is None):
                st.caption("프로젝트 기준과 동일한 조건으로 측정한 p95를 입력합니다.")
                with st.form(f"inbox-measurement-{case_id}", clear_on_submit=True):
                    latency = st.number_input("측정 p95 (ms)", min_value=0.1, value=160.0)
                    experiment = st.text_input("실험 이름")
                    commit = st.text_input("커밋 또는 빌드 식별자")
                    if st.form_submit_button("새 측정 접수"):
                        receive(AgentEvent(
                            EventType.LATENCY_MEASURED, "직접 등록한 벤치마크", project_id,
                            payload={
                                "latency_ms": latency, "conditions": target["conditions"],
                                "experiment_id": experiment, "commit_hash": commit,
                                "observed_at": datetime.now(timezone.utc).isoformat(),
                            },
                        ))
            if observation and not sample_active:
                with st.expander("최근 관측 정정"):
                    with st.form(f"inbox-correction-{case_id}-{observation['id']}"):
                        corrected = st.number_input(
                            "정정 p95 (ms)", min_value=0.1, value=float(observation["latency_ms"]),
                        )
                        if st.form_submit_button("정정 접수"):
                            payload = {key: observation[key] for key in (
                                "conditions", "experiment_id", "commit_hash", "observed_at",
                            )}
                            receive(AgentEvent(
                                EventType.LATENCY_MEASURED, "사용자가 등록한 정정", project_id,
                                payload=dict(payload, latency_ms=corrected, supersedes_id=observation["id"]),
                            ))
        with st.container(key="next-action", border=True):
            _render_next_action(inbox, project_id, snapshot, investigation, api_key)

    with history:
        st.subheader("판단 기록")
        with st.expander("목표 및 집중 시간"):
            with st.form(f"inbox-profile-{case_id}"):
                goal = st.number_input("지연시간 목표 (ms)", min_value=1, value=profile.target_ms)
                focus_on = st.checkbox("비긴급 알림 보류", value=profile.focus_mode)
                if st.form_submit_button("설정 저장"):
                    setting = ResearchProfile(goal, focus_on)
                    inbox.apply_profile(project_id, setting, openai_model(api_key) if api_key else None)
                    notebook.save_profile(setting, case_id)
                    st.rerun()
        activity = inbox.activity(project_id)
        if not activity:
            st.caption("첫 측정이 도착하면 입력과 판단을 여기에 기록합니다.")
        for entry in activity[:8]:
            with st.expander(_activity_title(entry)):
                if "input" in entry:
                    st.caption(entry["source"])
                    if "latency_ms" in entry["input"]:
                        st.write(f"입력값 · {entry['input']['latency_ms']:g}ms")
                st.json(entry, expanded=False)
        if activity:
            export = {"project": snapshot["project"], "activity": activity, "investigation": investigation}
            st.download_button("판단 기록 저장", json.dumps(export, ensure_ascii=False, indent=2),
                               f"nexus-{case_id}-activity.json", mime="application/json")
            if not local and st.button("새 시연 시작", type="tertiary"):
                demo_versions[case_id] = str(uuid4())
                st.rerun()


def _render_next_action(inbox, project_id, snapshot, investigation, api_key):
    st.subheader("다음 작업")
    if not investigation:
        if snapshot["status"] == "incomparable":
            st.write("측정 조건을 확인할 때까지 조사를 보류합니다.")
        elif snapshot["measurement"] is None:
            st.write("측정이 들어오면 판단과 조사 초안이 여기에 표시됩니다.")
        else:
            st.write("현재 목표를 충족합니다. 활성 조사가 없습니다.")
        return
    status, brief = investigation["status"], investigation["brief"]
    if status == "rejected":
        st.write("이 조사는 거절했습니다. 동일 이벤트를 다시 받아도 새 조사를 만들지 않습니다.")
        return
    if brief["action"] == "prepare":
        st.caption("집중 시간이어서 알림은 보류했습니다.")
    st.write(f"**{brief['excess_ms']:g}ms 초과 원인 확인**")
    if brief["kind"] == "deepagents":
        st.caption("Deep Agents · 목표 및 관측 노트 조회")
        st.text(brief["report"]["answer"])
        next_step = brief["report"]["answer"]
    else:
        st.caption("규칙 기반 초안")
        st.write(brief["next_step"])
        next_step = brief["next_step"]
    evidence = f"목표 {brief['target_ms']:g}ms · 관측 {brief['observed_ms']:g}ms · {brief['experiment_id']}"
    st.caption(evidence)
    with st.expander("근거와 읽기 기록"):
        st.json({"근거 ID": brief["evidence_ids"], "읽기 도구": brief.get("trace", {}).get("tool_calls", [])})
    if status == "approved":
        st.success("조사 계획을 이 작업 공간에 확정했습니다.")
        sources = "\n".join(f"- `{item}`" for item in brief["evidence_ids"])
        st.download_button("확정된 조사 계획 저장",
                           f"# 지연시간 조사 계획\n\n{evidence}\n\n{next_step}\n\n## 근거\n{sources}\n",
                           "nexus-investigation.md", mime="text/markdown")
        return
    confirm, reject = st.columns(2)
    approve_clicked = confirm.button("조사 계획 확정", type="primary", width="stretch")
    reject_clicked = reject.button("조사 거절", width="stretch")
    if approve_clicked or reject_clicked:
        try:
            inbox.review(project_id, snapshot["gap"]["id"], approve=approve_clicked)
        except ValueError as error:
            st.error(str(error))
        else:
            st.rerun()
    if api_key and brief["kind"] == "rule" and st.button("Deep Agents 브리핑 다시 요청"):
        if inbox.enrich(project_id, snapshot["gap"]["id"], openai_model(api_key)):
            st.rerun()
        else:
            st.error("브리핑을 생성하지 못했습니다. 연결과 API 사용 한도를 확인하세요.")
